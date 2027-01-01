// 共享账本的 Firebase 读写（打包成 dist/sync.js，只有打开共享账本时才加载）。
// 数据位置：users/{uid}/books/{模式}            → 账本头（打包到第几条操作、历史分段数、校验值）
//          users/{uid}/books/{模式}/chunks/{i}  → 打包的历史（每段2500口）；meta → 设置、虚拟追加等
//          users/{uid}/books/{模式}/ops/{id}    → 还没打包的操作（每记一口一条）
//          users/{uid}/devices/{设备号}         → 设备名（最多30台，675起）
import { initializeApp } from 'firebase/app';
import { getAuth, connectAuthEmulator, onAuthStateChanged, signInWithEmailAndPassword, createUserWithEmailAndPassword, signOut, setPersistence, browserLocalPersistence, sendPasswordResetEmail } from 'firebase/auth';
import { initializeFirestore, connectFirestoreEmulator, persistentLocalCache, persistentMultipleTabManager, doc, collection, setDoc, getDoc, getDocs, onSnapshot, query, orderBy, serverTimestamp, runTransaction, writeBatch, deleteDoc, deleteField } from 'firebase/firestore';

let app, auth, db;
export function init(config, emulator = false) {
  app = initializeApp(config);
  auth = getAuth(app);
  db = initializeFirestore(app, { localCache: persistentLocalCache({ tabManager: persistentMultipleTabManager() }) });   // 断网先存本机，联网自动补传
  if (emulator) { connectAuthEmulator(auth, 'http://127.0.0.1:9099', { disableWarnings: true }); connectFirestoreEmulator(db, '127.0.0.1', 8080); }
  return setPersistence(auth, browserLocalPersistence).catch(() => {});
}
export const onUser = (cb) => onAuthStateChanged(auth, cb);
export const login = (email, pw) => signInWithEmailAndPassword(auth, email, pw);
export const register = (email, pw) => createUserWithEmailAndPassword(auth, email, pw);
export const logout = () => signOut(auth);
export function resetPassword(email) { auth.languageCode = 'zh-CN'; return sendPasswordResetEmail(auth, email); }   // 忘记密码：发重设密码邮件

const bookRef = (uid, mode) => doc(db, 'users', uid, 'books', mode);
const opsCol = (uid, mode) => collection(db, 'users', uid, 'books', mode, 'ops');
const chunkRef = (uid, mode, i) => doc(db, 'users', uid, 'books', mode, 'chunks', typeof i === 'number' ? 'c' + String(i).padStart(5, '0') : i);
const tsMs = (t) => (t && typeof t.toMillis === 'function' ? t.toMillis() : null);

// 新的一条操作：离线时先放在本机队列，联网后自动上传
export function writeOp(uid, mode, op) { return setDoc(doc(opsCol(uid, mode), op.id), { ...op, at: serverTimestamp() }); }

// 监听操作：返回按服务器时间排好的操作（本机还没上传的排在最后）
export function watchOps(uid, mode, cb, onError) {
  return onSnapshot(query(opsCol(uid, mode), orderBy('at')), { includeMetadataChanges: true }, (snap) => {
    const ops = snap.docs.map((d) => { const v = d.data({ serverTimestamps: 'estimate' }); return { ...v, id: d.id, atMs: tsMs(v.at) ?? Date.now(), pending: d.metadata.hasPendingWrites }; });
    cb(ops, { fromCache: snap.metadata.fromCache, pending: snap.metadata.hasPendingWrites });
  }, onError);
}
export function watchHead(uid, mode, cb, onError) {
  return onSnapshot(bookRef(uid, mode), (d) => cb(d.exists() ? { ...d.data(), upToMs: tsMs(d.data().upToAt) } : null), onError);
}
export async function getHead(uid, mode) { const d = await getDoc(bookRef(uid, mode)); return d.exists() ? { ...d.data(), upToMs: tsMs(d.data().upToAt) } : null; }

// 读打包的历史；校验值不对（有人正好在打包）就重读
export async function loadSnapshot(uid, mode, head, hash) {
  for (let attempt = 0; attempt < 5; attempt++) {
    const [meta, ...chunks] = await Promise.all([getDoc(chunkRef(uid, mode, 'meta')), ...Array.from({ length: head.chunks }, (_, i) => getDoc(chunkRef(uid, mode, i)))]);
    const texts = chunks.map((c) => (c.exists() ? c.data().t : ''));
    const ok = meta.exists() && meta.data().gen === head.gen && texts.every((t, i) => hash(t) === head.hashes[i]);
    if (ok) return { meta: meta.data().m, chunks: texts, head };   // 719：把真正读到的那一版账本头一起交回去
    head = await getHead(uid, mode); if (!head) return null;
  }
  throw Error('共享账本的历史正在更新，请稍后再试');
}

// 打包：把已确认的操作并进历史分段（只写有变化的分段），再删掉这些操作。几台设备同时打包时只有一台成功。
export async function compact(uid, mode, expectedGen, { meta, chunks, hashes, changed, upToAt, upToId, ver = 0 }) {
  const ok = await runTransaction(db, async (tx) => {
    const cur = await tx.get(bookRef(uid, mode)); const gen = cur.exists() ? cur.data().gen : 0;
    if (gen !== expectedGen) return false;
    for (const i of changed) tx.set(chunkRef(uid, mode, i), { t: chunks[i], gen: gen + 1 });
    tx.set(chunkRef(uid, mode, 'meta'), { m: meta, gen: gen + 1 });
    tx.set(bookRef(uid, mode), { gen: gen + 1, chunks: chunks.length, hashes, upToAt, upToId, ver, at: serverTimestamp() });   // 250：账本头记下打包的版本号
    return true;
  });
  return ok;
}
// 导入：用新账本替换整本共享账本（先写分段，再一次性切换账本头，最后删掉旧操作）
export async function replaceAll(uid, mode, expectedGen, { meta, chunks, hashes, ver = 0 }) {
  for (let i = 0; i < chunks.length; i += 400) { const b = writeBatch(db); for (let k = i; k < Math.min(chunks.length, i + 400); k++) b.set(chunkRef(uid, mode, k), { t: chunks[k], gen: expectedGen + 1 }); await b.commit(); }
  const ok = await runTransaction(db, async (tx) => {
    const cur = await tx.get(bookRef(uid, mode)); const gen = cur.exists() ? cur.data().gen : 0; if (gen !== expectedGen) return false;
    tx.set(chunkRef(uid, mode, 'meta'), { m: meta, gen: gen + 1 });
    tx.set(bookRef(uid, mode), { gen: gen + 1, chunks: chunks.length, hashes, upToAt: serverTimestamp(), upToId: '~', ver, at: serverTimestamp() });
    return true;
  });
  if (!ok) throw Error('共享账本刚被别的设备改动，请再导入一次');
  const old = await getDocs(opsCol(uid, mode)); await deleteOps(uid, mode, old.docs.map((d) => d.id));
}
export async function deleteOps(uid, mode, ids) {
  for (let i = 0; i < ids.length; i += 400) { const b = writeBatch(db); for (const id of ids.slice(i, i + 400)) b.delete(doc(opsCol(uid, mode), id)); await b.commit(); }
}

// 设备：最多30台（675起，页面传上限）
// 271：设备权限。status：'ok' 已批准（旧设备没有这个字段也算已批准）、'pending' 等待管理员批准、'locked' 被锁住；admin：管理员
export async function registerDevice(uid, devId, name, limit = 10, open = false) {   // 673：open＝不用管理员批准，密码对就能用（锁住、只给我的账本照旧；删掉的设备记在 removed673，不会自己回来）
  const col = collection(db, 'users', uid, 'devices'), all = await getDocs(col), list = all.docs.map((d) => ({ id: d.id, ...d.data() }));
  const old = list.find((d) => d.id === devId);
  if (open && !old) { let m = {}; try { const r = await getDoc(doc(db, 'users', uid, 'meta', 'removed673')); if (r.exists()) m = r.data().ids || {}; } catch {} if (m[devId]) return { ok: true, me: { id: devId, name, status: 'removed' }, list }; }
  if (!old && list.length >= limit) return { ok: false, list };
  let status = old ? old.status || 'ok' : open ? 'ok' : list.some((d) => d.admin) ? 'pending' : 'ok';   // 已经有管理员：新设备要等批准；还没有管理员：照旧直接用
  const up = open && status === 'pending'; if (up) status = 'ok';   // 673：原来等批准的，直接放行
  await setDoc(doc(col, devId), { name, lastSeen: serverTimestamp(), ...(old ? (up ? { status } : {}) : { status, asked: serverTimestamp() }) }, { merge: true });
  return { ok: true, me: { ...(old || {}), id: devId, name, status }, list: list.filter((d) => d.id !== devId).concat([{ id: devId, name, status }]) };
}
export async function listDevices(uid) { const all = await getDocs(collection(db, 'users', uid, 'devices')); return all.docs.map((d) => ({ id: d.id, ...d.data(), seen: tsMs(d.data().lastSeen) })); }
export function watchDevice(uid, devId, cb) { return onSnapshot(doc(db, 'users', uid, 'devices', devId), { includeMetadataChanges: true }, (d) => cb(d.exists() ? d.data() : null, d.metadata.fromCache || d.metadata.hasPendingWrites), () => cb(null, true)); }
export function watchDevices(uid, cb) { return onSnapshot(collection(db, 'users', uid, 'devices'), (s) => cb(s.docs.map((d) => ({ id: d.id, ...d.data() }))), () => {}); }
export const setDevice = (uid, devId, patch) => setDoc(doc(db, 'users', uid, 'devices', devId), patch, { merge: true });
export const removeDevice = (uid, devId) => deleteDoc(doc(db, 'users', uid, 'devices', devId));
export const markRemoved673 = (uid, devId, name, on = true) => setDoc(doc(db, 'users', uid, 'meta', 'removed673'), { ids: { [devId]: on ? (name || devId) : deleteField() } }, { merge: true });   // 673：删掉的设备记一笔，不用批准以后它也进不来；放回＝去掉这一笔
export async function listRemoved673(uid) { try { const r = await getDoc(doc(db, 'users', uid, 'meta', 'removed673')); return r.exists() ? Object.entries(r.data().ids || {}).map(([id, name]) => ({ id, name })) : []; } catch { return []; } }
