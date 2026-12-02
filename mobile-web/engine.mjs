// 只打庄/只打闲 81858 手机网页版 —— 核心计算（移植自电脑版 215）。
// 金额一律用 BigInt「分」或精确分数计算，不用浮点数。
// 账本是唯一来源：所有数字都从第一口开始重放得到。

// ---------- 精确分数 ----------
const big = (v) => (typeof v === 'bigint' ? v : BigInt(v));
function gcd(a, b) { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) { [a, b] = [b, a % b]; } return a || 1n; }
export class Q {
  constructor(n, d = 1n) { n = big(n); d = big(d); if (d < 0n) { n = -n; d = -d; } const g = gcd(n, d); this.n = n / g; this.d = d / g; }
  static of(v) { return v instanceof Q ? v : new Q(big(v)); }
  static cents(c) { return new Q(big(c), 100n); }
  add(o) { o = Q.of(o); return new Q(this.n * o.d + o.n * this.d, this.d * o.d); }
  sub(o) { o = Q.of(o); return new Q(this.n * o.d - o.n * this.d, this.d * o.d); }
  mul(o) { o = Q.of(o); return new Q(this.n * o.n, this.d * o.d); }
  div(o) { o = Q.of(o); if (o.n === 0n) throw Error('除数为0'); return new Q(this.n * o.d, this.d * o.n); }
  neg() { return new Q(-this.n, this.d); }
  cmp(o) { o = Q.of(o); const l = this.n * o.d, r = o.n * this.d; return l < r ? -1 : l > r ? 1 : 0; }
  gt(o) { return this.cmp(o) > 0; } lt(o) { return this.cmp(o) < 0; } ge(o) { return this.cmp(o) >= 0; } le(o) { return this.cmp(o) <= 0; }
  eq(o) { return this.cmp(o) === 0; } isZero() { return this.n === 0n; } sign() { return this.n < 0n ? -1 : this.n > 0n ? 1 : 0; }
  abs() { return this.n < 0n ? this.neg() : this; }
  // 四舍五入（远离0），places 位小数，返回该精度下的整数（例如 places=2 返回「分」）
  roundTo(places = 0) { const scale = 10n ** big(places); const n = this.n * scale, d = this.d; const s = n < 0n ? -1n : 1n; const a = n < 0n ? -n : n; return s * ((2n * a + d) / (2n * d)); }
  ceilTo(places = 0) { const scale = 10n ** big(places); const n = this.n * scale, d = this.d; if (n >= 0n) return (n + d - 1n) / d; return -((-n) / d); }
  toString() { return decimalText(this); }
}
// 精确小数文字（有限小数照写，无限小数保留 28 位有效，近似 Python Decimal）
export function decimalText(q) {
  q = Q.of(q); let d = q.d, two = 0n, five = 0n;
  while (d % 2n === 0n) { d /= 2n; two++; } while (d % 5n === 0n) { d /= 5n; five++; }
  if (d === 1n) { const p = two > five ? two : five; return fixed(q.n * (10n ** p) / q.d, Number(p)); }
  return fixed(q.roundTo(20), 20).replace(/0+$/, '').replace(/\.$/, '');
}
function fixed(intScaled, places) { const neg = intScaled < 0n; let s = (neg ? -intScaled : intScaled).toString(); if (places > 0) { s = s.padStart(places + 1, '0'); s = s.slice(0, -places) + '.' + s.slice(-places); } return (neg ? '-' : '') + s; }


// 电脑版 Python Decimal 默认精度：每步运算保留 28 位有效数字、四舍六入五成双。
// 用它复现电脑版在 .5 边界上的取整结果（例如 13 档动态注码）。
export function dec28(q) {
  q = Q.of(q); if (q.n === 0n) return q;
  const neg = q.n < 0n; const n = neg ? -q.n : q.n, d = q.d;
  // 求 k 使 10^(k-1) <= n/d < 10^k
  const geP = (k) => (k >= 0 ? n >= d * 10n ** BigInt(k) : n * 10n ** BigInt(-k) >= d);   // n/d >= 10^k
  let k = n.toString().length - d.toString().length; while (geP(k)) k++; while (!geP(k - 1)) k--;
  const shift = 28 - k;   // 缩放后保留 28 位整数
  const num = shift >= 0 ? n * pow10(shift) : n, den = shift >= 0 ? d : d * pow10(-shift);
  let qi = num / den; const r = num - qi * den;
  if (2n * r > den || (2n * r === den && qi % 2n === 1n)) qi += 1n;
  const out = shift >= 0 ? new Q(qi, pow10(shift)) : new Q(qi * pow10(-shift));
  return neg ? out.neg() : out;
}
function pow10(k) { return 10n ** BigInt(k < 0 ? 0 : k); }

// ---------- 金额 ----------
export function cents(value) {
  const s = String(value ?? 0).trim();
  if (!/^-?\d+(\.\d{1,2})?$/.test(s)) throw Error('金额须为有效数字，最多两位小数');
  const neg = s.startsWith('-'); const [a, b = ''] = s.replace('-', '').split('.');
  const c = BigInt(a) * 100n + BigInt(b.padEnd(2, '0')); return neg ? -c : c;
}
export function money(c) { return fixed(big(c), 2); }
export function whole(c) { const q = Q.cents(c).roundTo(0); return q.toString(); }   // 主界面整数显示（四舍五入）
const ZERO_STAKE_FINANCE = 20n;   // 0.2 = 20 分

// ---------- 账本一步（ledger_engine.step）----------
export const FIELDS = 'D E F G H I J K L M N R S T V W X Y Z AA AB AC AD AE'.split(' ');
const MONEY = new Set('D I L T V X AC AD'.split(' '));
const EMPTY = new Set('D E W X Y Z AB AC AD'.split(' '));
export function zero() { return Object.fromEntries(FIELDS.map((k) => [k, EMPTY.has(k) ? '' : MONEY.has(k) ? 0n : 0])); }

export function step(prev, ev, row, initialCents) {
  const q = { ...prev };
  const norm = String(ev.a || '').trim().toUpperCase();
  const bet = ev.b == null ? 0n : (big(ev.b) < 0n ? 0n : big(ev.b));   // 新规则：注额≥0，0 也算一口
  const valid = norm === 'B' || norm === 'P';
  q.E = valid ? norm : '';
  const dir = ev.dir || 'B';
  // 庄赢：分 × 0.95 四舍五入到分；闲赢（只打闲）：注额 × 1；输：−注额
  q.D = valid ? (norm === dir ? (dir === 'B' ? new Q(bet * 95n, 100n).roundTo(0) : bet) : -bet) : '';
  q.V = prev.V + (ev.u != null ? big(ev.u) : 0n);
  for (const c of 'W X Y Z AB AC AD'.split(' ')) q[c] = '';
  if (valid) {
    const delta = norm === 'B' ? 1 : -1;
    const manual = ev.c === 1;
    const restart = manual || prev.F === 0;
    q.F = (restart ? 0 : prev.F) + delta;
    q.G = q.F === 0 ? 0 : (restart ? 1 : prev.G + 1);
    q.H = q.F === 0 ? 0 : (restart ? Number(delta === 1) : prev.H + Number(delta === 1));
    q.I = q.F === 0 ? 0n : (restart ? q.D : prev.I + q.D);
    q.J = prev.J + Number(delta === 1); q.K = prev.K + delta; q.L = prev.L + q.D;
    q.M = prev.M + Number(q.K === 0 && prev.K !== 0);
    q.N = (manual ? 0 : prev.N) + delta;
    q.R = prev.S === 0 ? 1 : prev.R + Number(restart);
    q.S = prev.S + 1;
    q.T = prev.S === 0 || restart ? q.D : prev.T + q.D;
    q.AA = prev.S === 0 || restart ? 1 : prev.AA + 1;
    if ((manual && prev.S > 0 && prev.F !== 0) || q.F === 0) {
      const end = manual ? prev : q;
      q.W = manual && prev.S > 0 && prev.F !== 0 ? prev.R : q.R;
      q.X = end.T; q.Y = manual ? '手动提前结算' : '庄闲相等归零';
      q.Z = end.S; q.AB = end.AA; q.AD = end.L;
      q.AC = initialCents + end.L + end.V; q.AE = row;
    }
  }
  return [q, valid];
}
export const funds = (s, initialCents) => initialCents + s.L + s.V;
export const isFinanceOnly = (ev) => (ev.a === 'B' || ev.a === 'P') && big(ev.b ?? 0) === ZERO_STAKE_FINANCE;

// ---------- 自动追加节点、B9 ----------
const NODES = [[5, 1000n], [10, 2000n], [15, 7000n], [20, 100000n]];   // 分
export function goalNodes(goalCents) {
  if (goalCents === 100000n) return NODES;
  const total = new Q(goalCents * 105n, 100n).roundTo(0);
  let left = total; const out = [];
  for (const [t, a] of NODES.slice(0, 3)) {
    const v = new Q(a * goalCents, 100000n).roundTo(0);
    const alloc = left < v ? left : v; out.push([t, alloc]); left -= alloc;
  }
  out.push([20, left]); return out;
}
export function b9Nodes(stakeCents) {
  const ratio = new Q(stakeCents, 1500n);
  const m = (v) => new Q(v * 100n).mul(ratio).roundTo(0);
  const early = [[5, m(10n)], [10, m(20n)], [15, m(70n)]];
  return [...early, [20, m(1100n) - early.reduce((s, [, v]) => s + v, 0n)]];
}
function b9Target(node, baseline, stakeCents) {
  const ceiling = new Q(130n * stakeCents, 1500n);
  if (node < 30 || node % 10) return null;
  if (node <= 100) { if (baseline.ge(ceiling)) return null; return baseline.add(ceiling.sub(baseline).mul(new Q(node - 20, 80))); }
  return ceiling;
}
function b9Addition(node, baseline, needQ, denominator, stakeCents) {
  const goal = b9Target(node, baseline, stakeCents);
  if (goal === null || denominator <= 0) return 0n;
  let gap = goal.mul(denominator).sub(needQ); if (gap.lt(0)) gap = new Q(0);
  return gap.ceilTo(2);   // 分，向上取整
}
export function dynamicTiers(avgQ) { if (!avgQ) return []; const out = []; for (let i = 13; i < 26; i++) out.push(Number(dec28(dec28(avgQ.mul(i)).div(10)).roundTo(0))); return out; }

// ---------- 按口数回收（count_dynamic）----------
const RATES = [90, 80, 70, 60, 50, 40];
function advanceCounts(b, deficit, lost) {
  if (deficit <= 0) { for (const k of Object.keys(b)) delete b[k]; return; }
  if ((!Object.keys(b).length && deficit >= 20) || (Object.keys(b).length && lost))
    for (const r of RATES) b[r] = deficit - Number(new Q(deficit * r, 100).roundTo(0));
}
function countQuotes(deficit, needQ, b, dir) {
  const need = needQ.lt(0) ? new Q(0) : needQ;
  return RATES.map((rate) => {
    const edge = b[rate]; const remaining = edge == null ? null : deficit - edge;
    const status = edge == null ? '未到下风20口' : (need.isZero() ? '已追回' : (remaining <= 0 ? '需重设目标' : '进行中'));
    let stake = null;
    if (status === '进行中') stake = dec28(dec28(need.div(remaining)).div(dir === 'B' ? new Q(95, 100) : new Q(1))).ceilTo(2);
    return { rate, boundary: edge ?? null, remaining, stake: stake === null ? null : money(stake), status };
  });
}

// ---------- 一侧统计（modification_one.Summary）----------
class Summary {
  constructor(direction, goalCents) {
    Object.assign(this, { direction, goal: goalCents, count: 0, diff: 0, real: 0n, real_for_average: 0n, target: 0n, manual_target: 0n,
      auto_target: 0n, target_auto: 0n, reached: new Set(), money_diff: 0, money_number: 1, money_real: 0n, money_target: 0n,
      money_manual_added: 0n, money_stage_added: 0n, money_b9_added: 0n, money_other_auto_added: 0n, money_peak: 0n,
      money_active: false, money_start: 0, money_max_downwind: 0, money_max_upwind: 0, money_rounds: [], money_max_average: 0,
      b9_enabled: false, b9_stake: 1500n, b9_baseline: null, b9_max_deficit: 0, count_boundaries: {} });
  }
  resetB9() { this.count_boundaries = {}; this.b9_baseline = null; this.b9_max_deficit = 0; }
  resetCurrent() { Object.assign(this, { diff: 0, real: 0n, real_for_average: 0n, target: 0n, target_auto: 0n, manual_target: 0n, auto_target: 0n, reached: new Set() }); this.resetB9(); }
  closeMoney(reason, eventId) {
    if (this.count <= this.money_start) return;
    this.money_rounds.push({ number: this.money_number, max_assets: this.money_peak, end: this.count, end_event: eventId, type: reason,
      hands: this.count - this.money_start, real_profit: this.money_real, virtual_goal: this.money_target,
      max_downwind: -this.money_max_downwind, max_upwind: this.money_max_upwind, max_average: this.money_max_average });
    Object.assign(this, { money_diff: 0, money_number: this.money_number + 1, money_start: this.count, money_max_downwind: 0, money_max_upwind: 0,
      money_real: 0n, money_target: 0n, money_manual_added: 0n, money_stage_added: 0n, money_b9_added: 0n, money_other_auto_added: 0n,
      money_peak: 0n, money_active: false, money_max_average: 0 });
  }
  needQ() { return Q.cents(this.manual_target + this.auto_target - this.real_for_average); }
  weightedAverage() { const need = this.manual_target + this.auto_target - this.real_for_average; return this.diff < 0 && need > 0n ? dec28(Q.cents(need).div(-this.diff)) : null; }
  observeAverage() { if (this.count <= this.money_start) return; const a = this.weightedAverage(); if (a) { const v = Number(a.roundTo(0)); if (v > this.money_max_average) this.money_max_average = v; } }
  virtual(amount, source = 'manual', kind = null) {
    this.target += amount; this.money_target += amount;
    if (source === 'automatic') { this.auto_target += amount; this.target_auto += amount; if (kind === 'stage') this.money_stage_added += amount; else if (kind === 'b9') this.money_b9_added += amount; else this.money_other_auto_added += amount; }
    else { this.manual_target += amount; this.money_manual_added += amount; }
    if (this.money_target - this.money_real > 0n) this.money_active = true;
    this.observeAverage();
  }
  record(result, profit, extra = 0n, autoStages = true) {
    this.count++; const d = result === this.direction ? 1 : -1; this.diff += d; this.money_diff += d;
    this.money_max_downwind = Math.min(this.money_max_downwind, this.money_diff);
    this.money_max_upwind = Math.max(this.money_max_upwind, this.money_diff);
    advanceCounts(this.count_boundaries, Math.max(0, -this.diff), result !== this.direction);
    this.real += profit; this.real_for_average += profit; this.money_real += profit;
    const deficit = Math.max(0, -this.diff);
    if (deficit >= 5 && this.reached.size < NODES.length) {
      for (const [t, add] of (this.b9_enabled ? b9Nodes(this.b9_stake) : goalNodes(this.goal)))
        if (deficit >= t && !this.reached.has(t)) { this.reached.add(t); if (autoStages) this.virtual(add, 'automatic', 'stage'); }
    }
    if (deficit >= 20 && this.b9_baseline === null) {
      const need = this.manual_target + this.auto_target - this.real_for_average;
      this.b9_baseline = dec28(Q.cents(need > 0n ? need : 0n).div(deficit));
    }
    if (this.b9_enabled && this.b9_baseline !== null && deficit > this.b9_max_deficit && deficit >= 30 && deficit % 10 === 0) {
      const extraB9 = (deficit <= this.b9_max_deficit) ? 0n : b9Addition(deficit, this.b9_baseline, this.needQ(), deficit, this.b9_stake);
      if (extraB9) this.virtual(extraB9, 'automatic', 'b9');
    }
    if (extra) this.virtual(extra, 'automatic', 'b9');
    this.b9_max_deficit = Math.max(this.b9_max_deficit, deficit);
    this.observeAverage();
    if (-this.money_real > this.money_peak) this.money_peak = -this.money_real;
    const outstanding = this.money_target - this.money_real;
    if (outstanding > 0n) this.money_active = true;
    if (this.money_active && outstanding <= 0n) this.closeMoney('automatic');
  }
  view() {
    const deficit = Math.max(0, -this.diff); const avg = this.weightedAverage();
    let total = 0n; const distribution = [];
    for (const [t, a] of (this.b9_enabled ? b9Nodes(this.b9_stake) : goalNodes(this.goal))) { total += a; distribution.push({ deficit: t, addition: a, cumulative: total }); }
    return { count: this.count, diff: this.diff, real: this.real, real_for_average: this.real_for_average, target: this.target,
      manual_target: this.manual_target, auto_target: this.auto_target, profit: this.real - this.target,
      average: avg ? Number(avg.roundTo(0)) : null, average_exact: avg, dynamic: dynamicTiers(avg),
      count_dynamic: countQuotes(deficit, this.needQ(), this.count_boundaries, this.direction),
      money_number: this.money_number, money_hands: this.count - this.money_start, money_profit: this.money_real, money_goal: this.money_target,
      money_pending: this.money_target - this.money_real > 0n ? this.money_target - this.money_real : 0n,
      money_max_downwind: this.money_max_downwind, money_max_upwind: this.money_max_upwind, money_rounds: this.money_rounds,
      max_average: this.money_max_average, money_peak: this.money_peak, reached: [...this.reached].sort((a, b) => a - b), distribution,
      b9: { enabled: this.b9_enabled, stake: this.b9_stake, baseline: this.b9_baseline, max_deficit: this.b9_max_deficit } };
  }
}

// ---------- 注码区间与预览（dynamic_controls）----------
function sideAverage(I, diff, current, count) {   // 返回 Q（两位小数）或文字
  if (current) return diff === 0 ? Q.cents(I) : new Q(dec28(Q.cents(I).div(Math.abs(diff))).roundTo(2), 100n);
  if (count === 0) return '—';
  return diff === 0 ? '已归零' : new Q(dec28(Q.cents(I).div(Math.abs(diff))).roundTo(2), 100n);
}
export function interval(strategy, tiers, current) {
  const avg = sideAverage(current ? strategy.I : strategy.L, current ? strategy.F : strategy.K, current, strategy.S);
  const upper = dec28(new Q(cents(tiers[2]) * 85n, 100n * 100n * 10n)).roundTo(0) * 10n;   // 元
  const lower = avg instanceof Q ? new Q(avg.abs().mul(new Q(3, 2)).roundTo(2), 100n) : null;
  let text;
  if (!lower) text = '—'; else if (lower.gt(upper)) text = '超出常规区间';
  else { const l = lower.roundTo(0); text = (new Q(l).eq(lower) ? l.toString() : money(lower.roundTo(2))) + '～' + upper.toString() + '元'; }
  return { average: avg, lower, upper, text };
}
export function preview(strategy, amountCents, direction) {
  const empty = { B5: '', B6: '', B9: '', I7: '', K7: '', I9: '', K9: '' };
  if (!(amountCents > 0n) || !['庄', '闲'].includes(direction)) return empty;
  const d = direction === '庄' ? 1 : -1;
  const net = direction === '庄' ? new Q(amountCents * 95n, 100n).roundTo(0) : amountCents;
  const profit = strategy.I, diff = strategy.F, history = strategy.L, histdiff = strategy.K;
  const avg = (p, k) => (k === 0 ? '自动归零' : new Q(dec28(Q.cents(p).div(Math.abs(k))).roundTo(2), 100n));
  const I7 = direction === '庄' ? new Q(history * 100n + amountCents * 95n, 10000n).roundTo(2) : history + amountCents;
  const K7 = history - amountCents;
  const I8 = histdiff + d, K8 = histdiff - d;
  return { B5: avg(profit + net, diff + d), B6: avg(profit - amountCents, diff - d), B9: net, I7, K7,
    I9: I8 === 0 ? '' : new Q(dec28(Q.cents(I7).div(Math.abs(I8))).roundTo(2), 100n), K9: K8 === 0 ? '' : new Q(dec28(Q.cents(K7).div(Math.abs(K8))).roundTo(2), 100n) };
}

// ---------- 整本重放 ----------
// book = { direction, initial(分), goal(分), events:[{id,a,b,c,u,quick}], virtual:[{id,anchor,amount}],
//          resets:[{anchor}], closes:[{anchor}], autoTargets:[{anchor,amount}], b9:[{anchor,enabled,stake}],
//          tiers:{current:[4],history:[4]} }
export function newBook(direction, initialYuan = '2000') {
  return { schema: 1, direction, initial: cents(initialYuan), goal: 100000n, nextId: 1, events: [], virtual: [], resets: [], closes: [],
    autoTargets: [], b9: [{ anchor: 0, enabled: true, stake: 1500n, order: 0 }], tiers: { current: ['30', '100', '200', '300'], history: ['30', '100', '200', '300'] },
    preview: { amount: '15', direction: direction === 'P' ? '闲' : '庄' } };
}

export function replay(book) {
  const dir = book.direction; const initial = book.initial;
  // 账本
  let state = zero(); const rows = []; let inputRow = 10; let lastValidId = 0;
  const stateAt = new Map();
  for (const ev of book.events) {
    const boundary = state.S > 0 && state.S % 2500 === 0 && (state.E === 'B' || state.E === 'P');
    const row = boundary ? 11 : inputRow + 1; const prev = { ...state }; if (row === 11) prev.AE = 0;
    const [next, valid] = step(prev, { ...ev, dir }, row, initial); inputRow = row; state = next; stateAt.set(ev.id, { state: next, valid });
    if (valid) { lastValidId = ev.id; rows.push({ id: ev.id, count: next.S, result: next.E, bet: ev.b, profit: next.D, round: next.R, diff: next.F,
      roundProfit: next.I, historyProfit: next.L, funds: funds(next, initial), end: next.Y, at: ev.at || '' }); }
  }
  // 投影（current/history 两侧）
  const timeline = new Map(); let order = 0;
  const put = (anchor, kind, value, seq) => { if (!timeline.has(anchor)) timeline.set(anchor, []); timeline.get(anchor).push({ seq: seq ?? order++, kind, value }); };
  for (const b of book.b9) put(b.anchor, 'b9', b, b.order);
  for (const v of book.virtual) put(v.anchor, 'addition', v.amount, v.order);
  for (const r of book.resets) put(r.anchor, 'reset', null, r.order);
  for (const c of book.closes) put(c.anchor, 'money_close', null, c.order);
  for (const a of book.autoTargets) put(a.anchor, 'auto_target', a.amount, a.order);
  const sum = { current: new Summary(dir, book.goal), history: new Summary(dir, book.goal) };
  const anchored = (eid) => {
    const items = (timeline.get(eid) || []).slice().sort((x, y) => (x.seq - y.seq) || ((x.kind === 'reset' ? 0 : 1) - (y.kind === 'reset' ? 0 : 1)));
    for (const { kind, value } of items) {
      const cur = sum.current;
      if (kind === 'auto_target') { cur.target += value - cur.target_auto; cur.target_auto = value; cur.auto_target = value; cur.observeAverage(); }
      else if (kind === 'b9') { cur.b9_enabled = value.enabled; cur.b9_stake = value.stake; }
      else if (kind === 'money_close') { for (const s of Object.values(sum)) if (s.count > s.money_start) s.closeMoney('manual', eid); }
      else if (kind === 'reset') { cur.real = 0n; cur.target = 0n; cur.target_auto = 0n; cur.manual_target = 0n; }
      else for (const s of Object.values(sum)) s.virtual(value);
    }
  };
  anchored(0);
  let currentRound = null; let assetRef = null; const assetRounds = []; let peak = 0n, moneyNo = 1, switchAt = null;
  // 手动结束资金回合时，电脑版以“点结束那一刻”的余额作为下一回合基准
  const closeAt = new Map(); for (const c of book.closes) closeAt.set(c.anchor, Math.max(closeAt.get(c.anchor) || 0, c.at ?? c.anchor));
  for (const ev of book.events) {
    const { state: s, valid } = stateAt.get(ev.id);
    if (valid) {
      if (s.R !== currentRound) { if (currentRound !== null) sum.current.resetCurrent(); currentRound = s.R; }
      const cur = sum.current; const before = cur.auto_target;
      cur.record(s.E, s.D);
      const extra = cur.b9_enabled ? cur.auto_target - before : 0n;
      sum.history.record(s.E, s.D, extra, !cur.b9_enabled);
      if (s.F === 0) sum.current.resetCurrent();
    } else if (ev.quick) { for (const x of Object.values(sum)) { x.real += big(ev.u); x.real_for_average += big(ev.u); x.money_real += big(ev.u); if (-x.money_real > x.money_peak) x.money_peak = -x.money_real; } }
    anchored(ev.id);
    // 本回合最大动用资产（只增不减；资金回合结束后从0重新起算）
    const balance = funds(s, initial); const cv = sum.current;
    if (cv.money_number !== moneyNo && switchAt === null) switchAt = closeAt.has(ev.id) ? closeAt.get(ev.id) : ev.id;
    if (switchAt !== null && ev.id >= switchAt) { assetRounds.push({ number: moneyNo, max_assets: peak, ending_balance: balance }); moneyNo = cv.money_number; peak = 0n; assetRef = balance; switchAt = null; }
    // 第一次观察：还没打口时以当时余额为基准，否则以初始资金为基准（与电脑版一致）
    if (assetRef === null) assetRef = cv.count > cv.money_start ? initial : balance;
    { const used = assetRef - balance > 0n ? assetRef - balance : 0n; const cap = assetRef > 0n ? assetRef : 0n; let u = used < cap ? used : cap; if (moneyNo === 1 && u > initial) u = initial; if (u > peak) peak = u; }
  }
  if (switchAt !== null) { assetRounds.push({ number: moneyNo, max_assets: peak, ending_balance: funds(state, initial) }); moneyNo = sum.current.money_number; peak = 0n; }
  const cur = sum.current.view(), hist = sum.history.view();
  const strategy = { ...state, I: cur.profit, L: hist.profit };
  const combined = cur.auto_target + cur.manual_target;
  return { state, rows, funds: funds(state, initial), initial, lastValidId, current: cur, history: hist, strategy,
    virtual: { auto_added: cur.auto_target, manual_added: cur.manual_target, combined_added: combined,
      combined_profit: cur.real_for_average - combined, combined_assets: initial + cur.real_for_average - combined },
    max_assets: peak, asset_rounds: assetRounds,
    interval: { current: interval(strategy, book.tiers.current, true), history: interval(strategy, book.tiers.history, false) } };
}

// ---------- 操作（每次都生成新账本对象，旧的不改）----------
const latestId = (book) => (book.events.length ? book.events[book.events.length - 1].id : 0);
const nextOrder = (book) => (book._order = (book._order || 0) + 1, book._order);
export function record(book, result, stakeYuan, { restart = false, at = '' } = {}) {
  const b = structuredClone(book);
  if (result === 'T') return b;
  if (!['B', 'P'].includes(result)) throw Error('结果只能为B或P');
  const stake = cents(stakeYuan === '' || stakeYuan == null ? '0' : stakeYuan); if (stake < 0n) throw Error('下注金额不能小于0');
  b.events.push({ id: b.nextId++, a: result, b: stake, c: restart ? 1 : 0, at }); return b;
}
export function cash(book, yuan, at = '') { const b = structuredClone(book); b.events.push({ id: b.nextId++, a: null, b: null, u: cents(yuan), at }); return b; }
export function addVirtual(book, yuan) { const v = cents(yuan); if (v <= 0n) throw Error('追加须为正数'); const b = structuredClone(book); b.virtual.push({ id: 'v' + (b.nextVirtual = (b.nextVirtual || 0) + 1), anchor: latestId(b), amount: v, order: nextOrder(b), at: new Date().toISOString() }); return b; }
export function resetVirtual(book) { const b = structuredClone(book); b.resets.push({ anchor: latestId(b), order: nextOrder(b) }); return b; }
export function finishMoneyRound(book) {
  const v = replay(book); if (v.current.money_hands <= 0) throw Error('本资金回合没有新增有效口数');
  const b = structuredClone(book); if (b.closes.some((c) => c.anchor === v.lastValidId)) throw Error('当前口数的资金回合已经手动结束，请先记录下一口');
  b.closes.push({ anchor: v.lastValidId, at: latestId(b), order: nextOrder(b) }); return b;
}
export function setAutoTarget(book, yuan) { const t = cents(yuan); if (t < 0n) throw Error('自动虚拟追加不得小于0'); if (replay(book).current.auto_target === t) return structuredClone(book); const b = structuredClone(book); b.autoTargets.push({ anchor: latestId(b), amount: t, order: nextOrder(b) }); return b; }
export function deleteEvents(book, ids) { const set = new Set(ids); const b = structuredClone(book); b.events = b.events.filter((e) => !set.has(e.id)); return b; }
export function editEvent(book, id, patch) { const b = structuredClone(book); const e = b.events.find((x) => x.id === id); if (!e) throw Error('找不到该口'); if (patch.a) { if (!['B', 'P'].includes(patch.a)) throw Error('结果必须为B或P'); e.a = patch.a; } if (patch.b != null) e.b = cents(patch.b); return b; }
export function setTiers(book, current, history) { const b = structuredClone(book); for (const v of [...current, ...history]) cents(v); b.tiers = { current: current.map(String), history: history.map(String) }; return b; }
export function setInitial(book, yuan) { const b = structuredClone(book); b.initial = cents(yuan); return b; }

// ---------- 保存/导出（BigInt 转文字）----------
export function serialize(book) { return JSON.stringify(book, (k, v) => (typeof v === 'bigint' ? { $c: v.toString() } : v)); }
export function deserialize(text) { return JSON.parse(text, (k, v) => (v && typeof v === 'object' && '$c' in v && Object.keys(v).length === 1 ? BigInt(v.$c) : v)); }

// 快速盈亏调整（电脑版 adjust_quick_result：不记口，只调整真实盈亏）
export function quickResult(book, won, yuan) {
  const stake = cents(yuan); if (stake < 0n) throw Error('请输入非负金额');
  const delta = won ? (book.direction === 'B' ? new Q(stake * 95n, 100n).roundTo(0) : stake) : -stake;
  const b = structuredClone(book); b.events.push({ id: b.nextId++, a: null, b: null, u: delta, quick: true, at: new Date().toISOString() }); return b;
}
// 起始注（B9）：从当前口起生效
export function setStartStake(book, yuan, enabled = true) {
  const s = cents(yuan); if (s <= 0n) throw Error('起始注必须为正数');
  const b = structuredClone(book); b.b9.push({ anchor: latestId(b), enabled, stake: s, order: nextOrder(b) }); return b;
}

// ---------- 百家乐K线（移植自电脑版 stock_kline_engine.py）----------
// 庄 +1、闲 −1 作收盘价；0.2 记账口不出K线。只打闲按电脑版镜像：闲为向上。
export const MA_HOURS = [1, 3, 5, 20, 30, 60, 144, 200], HANDS_PER_HOUR = 110;
export const MA_PERIODS = MA_HOURS.map((h) => h * HANDS_PER_HOUR);
export function klineSymbols(book) {
  const out = [];
  for (const ev of book.events) {
    if (ev.a !== 'B' && ev.a !== 'P') continue;
    if (isFinanceOnly(ev)) continue;
    out.push(book.direction === 'P' ? (ev.a === 'B' ? 'P' : 'B') : ev.a);
  }
  return out;
}
export function kline(symbols) {
  const n = symbols.length, NaNv = NaN;
  const k = { count: n, symbols, closes: new Int32Array(n), highs: new Int32Array(n), lows: new Int32Array(n), ma: {},
    bbMid: new Float64Array(n), bbUp: new Float64Array(n), bbLow: new Float64Array(n), dif: new Float64Array(n), dea: new Float64Array(n), hist: new Float64Array(n),
    K: new Float64Array(n), D: new Float64Array(n), J: new Float64Array(n), rsi: new Float64Array(n), pb: new Float64Array(n), bdir: { 3: new Int8Array(n), 4: new Int8Array(n), 5: new Int8Array(n) } };
  const win = {}, sums = {}; for (const p of MA_PERIODS) { k.ma[p] = new Float64Array(n); win[p] = []; sums[p] = 0; }
  const boll = []; let bs = 0, bq = 0, e12 = null, e26 = null, dea = 0, kk = 50, dd = 50, g = 0, l = 0, ag = null, al = null, prev = 0;
  for (let i = 0; i < n; i++) {
    const close = prev + (symbols[i] === 'B' ? 1 : -1);
    k.closes[i] = close; k.highs[i] = Math.max(prev, close); k.lows[i] = Math.min(prev, close);
    for (const p of MA_PERIODS) { const w = win[p]; if (w.length === p) sums[p] -= w.shift(); w.push(close); sums[p] += close; k.ma[p][i] = w.length === p ? sums[p] / p : NaNv; }
    if (boll.length === 20) { const o = boll.shift(); bs -= o; bq -= o * o; }
    boll.push(close); bs += close; bq += close * close;
    if (boll.length === 20) { const m = bs / 20, sg = Math.sqrt(Math.max(0, bq / 20 - m * m)); k.bbMid[i] = m; k.bbUp[i] = m + 2 * sg; k.bbLow[i] = m - 2 * sg; }
    else { k.bbMid[i] = k.bbUp[i] = k.bbLow[i] = NaNv; }
    const pb = Number.isFinite(k.bbLow[i]) && k.bbUp[i] > k.bbLow[i] ? (close - k.bbLow[i]) / (k.bbUp[i] - k.bbLow[i]) : NaNv;
    for (const side of [3, 4, 5]) {
      let sig = 0;
      if (Number.isFinite(pb) && i >= side) { let ok = true; for (let j = i - side; j < i; j++) { const v = k.pb[j]; if (!(Number.isFinite(v) && v >= 0.25 && v <= 0.75)) { ok = false; break; } } if (ok) sig = (pb > 0.75 ? 1 : 0) - (pb < 0.25 ? 1 : 0); }
      k.bdir[side][i] = sig;
    }
    k.pb[i] = pb;
    if (e12 === null) { e12 = e26 = close; dea = 0; } else { e12 += (close - e12) * 2 / 13; e26 += (close - e26) * 2 / 27; }
    const dif = e12 - e26; dea += (dif - dea) * 2 / 10; k.dif[i] = dif; k.dea[i] = dea; k.hist[i] = 2 * (dif - dea);
    let hi = -Infinity, lo = Infinity; for (let j = Math.max(0, i - 8); j <= i; j++) { if (k.highs[j] > hi) hi = k.highs[j]; if (k.lows[j] < lo) lo = k.lows[j]; }
    const rsv = hi === lo ? 50 : 100 * (close - lo) / (hi - lo); kk = 2 * kk / 3 + rsv / 3; dd = 2 * dd / 3 + kk / 3; k.K[i] = kk; k.D[i] = dd; k.J[i] = 3 * kk - 2 * dd;
    const mv = close - prev, gain = Math.max(0, mv), loss = Math.max(0, -mv), cnt = i + 1;
    if (cnt <= 14) { g += gain; l += loss; if (cnt === 14) { ag = g / 14; al = l / 14; } } else { ag = (13 * ag + gain) / 14; al = (13 * al + loss) / 14; }
    k.rsi[i] = ag === null ? NaNv : al === 0 ? (ag ? 100 : 50) : 100 - 100 / (1 + ag / al);
    prev = close;
  }
  return k;
}
export function klineRange(k, a, b) {
  const first = Math.min(a, b), last = Math.max(a, b); const hands = last - first + 1;
  const difference = k.closes[last] - (first ? k.closes[first - 1] : 0); const banker = (hands + difference) / 2;
  return { start: first + 1, end: last + 1, hands, banker, player: hands - banker, difference };
}
