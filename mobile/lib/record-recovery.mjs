/**
 * Mobile B81: a failed background cloud poll must not permanently disable B/P.
 * This gate never writes locally or remotely: it checks sync before allowing
 * the *existing* server-guarded mutate to run. No offline record queue.
 */
export function recordButtonsDisabled(busy) {
  return Boolean(busy);
}

export async function ensureRecordAccess({ready, expectedBookId, sync}) {
  if (!expectedBookId || typeof expectedBookId !== "string") {
    throw new Error("当前账本未准备好，未登记这一口");
  }
  if (ready) return {allowed:true, recovered:false, changed:false};
  // The caller must await the same shared-cloud synchronization used by
  // normal background polling. Never permit an unchecked offline write.
  const result=await sync(expectedBookId);
  if (!result || !result.book || typeof result.book.id !== "string") {
    throw new Error("云端同步尚未确认，未登记这一口");
  }
  if (result.changed || result.book.id !== expectedBookId) {
    return {allowed:false,recovered:true,changed:true,book:result.book};
  }
  return {allowed:true,recovered:true,changed:false,book:result.book};
}
