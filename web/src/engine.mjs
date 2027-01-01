// 只打庄/只打闲/庄闲通用 81858 网页版 —— 核心计算（移植自电脑版 221，逐口对照验证）。
// 庄闲通用：B=赢、P=输；赢的那口押庄按0.95、押闲按1倍，与电脑版逐口方向（_direction）的结算公式相同。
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
const ZERO_STAKE_FINANCE = 20n;
export const KS627 = true;   // 627（他电话里定的）：买闲那口（只打闲里买庄那口）口数只看出庄还是出闲（下分10口打闲打中出闲＝下分11口，打错出庄＝9口；上分反过来），钱照568按打中打错记。胜率、口差、平均负跟着变。改 false 回到626（口数按打中打错）
export const BX568 = true;   // 568（他定的）：只打庄里买闲那口（只打闲里买庄那口）由系统按买的那边记账：闲赢加注额不扣5%、闲输减注额（买庄赢扣5%）；下分口数、胜率、平均负、盈亏整理、消数都按这口真实输赢跟着算。改成 false 回到567（照旧全按庄记）   // 0.2 = 20 分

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
  const bx = BX568 && valid && ev.bx && ev.dir !== 'U';   // 568：这口买的是另一边
  const eff = bx ? (norm === (dir === 'P' ? 'B' : 'P') ? dir : (dir === 'P' ? 'B' : 'P')) : norm;   // 568：按输赢折成本账本这边——买对了＝本边赢，买错了＝本边输
  q.EA = valid ? eff : '';
  q.D = valid ? (bx ? (eff === dir ? (dir === 'P' ? (bet * 95n + 50n) / 100n : bet) : -bet) : norm === dir ? (dir === 'B' && ev.side !== 'P' ? (bet * 95n + 50n) / 100n : bet) : -bet) : '';
  q.V = prev.V + (ev.u != null ? big(ev.u) : 0n);
  for (const c of 'W X Y Z AB AC AD'.split(' ')) q[c] = '';
  if (valid) {
    const delta = (KS627 ? norm : eff) === 'B' ? 1 : -1;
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

// ---------- 228：可动用注码（电脑版 available_stakes.py）：只看真实资金，虚拟追加不进来 ----------
// 剩余资产＝总资产＋本资金回合真实净盈亏；可动用注数＝剩余资产÷真实平均输，向下取整（金额单位：分）
export function availableStakes(budget, realProfit, netHands) {
  const loss = realProfit < 0n ? -realProfit : 0n, deficit = Math.max(0, -netHands);
  const avg = loss > 0n && deficit ? Q.cents(loss).div(deficit) : null;
  const remaining = budget === null || budget === undefined ? null : (budget + realProfit > 0n ? budget + realProfit : 0n);
  const capacity = avg === null || remaining === null ? null : Number(remaining * BigInt(deficit) / loss);
  return { total: budget ?? null, remaining, real_average: avg === null ? null : avg.roundTo(2), capacity, deficit, real_loss: loss };
}
export function budgetValue(value) {   // 电脑版 budget_value
  const s = String(value ?? '').trim(); let c; try { c = cents(s); } catch { throw Error('总资产须为非负金额，最多两位小数且不超过十亿'); }
  if (c < 0n || c > 100000000000n) throw Error('总资产须为非负金额，最多两位小数且不超过十亿'); return c;
}
export function capacityText(value, details = null, partial = false) {   // 电脑版 statistics_display.capacity_text
  if (value === null || value === undefined) return '未记录（总资产或真实平均输未知）';
  let label = value + '注'; if (details) label += '（真实平均输' + dec28(details.stake).roundTo(0).toString() + '）';
  if (partial) label += '〔仅总资产已知期间〕'; return label;
}
// ---------- 一侧统计（modification_one.Summary）----------
class Summary {
  constructor(direction, goalCents) {
    Object.assign(this, { direction, goal: goalCents, count: 0, diff: 0, real: 0n, real_for_average: 0n, target: 0n, manual_target: 0n,
      auto_target: 0n, target_auto: 0n, reached: new Set(), money_diff: 0, money_number: 1, money_real: 0n, money_target: 0n,
      money_manual_added: 0n, money_stage_added: 0n, money_b9_added: 0n, money_other_auto_added: 0n, money_peak: 0n,
      money_active: false, money_start: 0, money_max_downwind: 0, money_max_upwind: 0, money_rounds: [], money_max_average: 0,
      b9_enabled: false, b9_stake: 1500n, b9_baseline: null, b9_max_deficit: 0, b9_rows: [], count_boundaries: {},
      reserve_budget: null, money_max_capacity: null, money_capacity_partial: false, money_max_capacity_details: null,
      auto_enabled: true, money_max_average_old: 0, avg_real_since: 0 });   // 238：虚拟利润自动追加开关；240：平均负只算真实输赢（升级前结束的资金回合保留原来的加权最大值）
  }
  resetB9() { this.count_boundaries = {}; this.b9_baseline = null; this.b9_max_deficit = 0; }
  resetCurrent() { Object.assign(this, { diff: 0, real: 0n, real_for_average: 0n, target: 0n, target_auto: 0n, manual_target: 0n, auto_target: 0n, reached: new Set() }); this.resetB9(); }
  observeCapacity() {   // 电脑版 observe_capacity：只在本资金回合有新口后观察；总资产未知的期间标“仅总资产已知期间”
    if (this.count <= this.money_start) return;
    if (this.reserve_budget === null) { this.money_capacity_partial = true; return; }
    const r = availableStakes(this.reserve_budget, this.money_real, this.money_diff);
    if (r.capacity !== null && (this.money_max_capacity === null || r.capacity > this.money_max_capacity)) {
      this.money_max_capacity = r.capacity;
      this.money_max_capacity_details = { basis: 'real_average', stake: dec28(Q.cents(r.real_loss).div(r.deficit)), real_loss: r.real_loss, deficit: r.deficit, remaining: r.remaining, count: this.count };
    }
  }
  closeMoney(reason, eventId) {
    if (this.count <= this.money_start) return;
    this.observeCapacity();
    const reserve = availableStakes(this.reserve_budget, this.money_real, this.money_diff);
    this.money_rounds.push({ max_capacity: this.money_max_capacity, capacity_partial: this.money_capacity_partial, number: this.money_number, max_assets: this.money_peak, end: this.count, end_event: eventId, type: reason,
      hands: this.count - this.money_start, real_profit: this.money_real, virtual_goal: this.money_target, unrecovered_goal: this.money_target - this.money_real > 0n ? this.money_target - this.money_real : 0n,
      direction: this.direction, end_diff: this.money_diff, max_capacity_details: this.money_max_capacity_details ? { ...this.money_max_capacity_details } : null,
      max_downwind: -this.money_max_downwind, max_upwind: this.money_max_upwind, max_average: this.count <= this.avg_real_since ? this.money_max_average_old : this.money_max_average, max_average_old: this.count <= this.avg_real_since });
    if (reserve.remaining !== null) this.reserve_budget = reserve.remaining;
    Object.assign(this, { money_max_capacity: null, money_capacity_partial: false, money_max_capacity_details: null, money_diff: 0, money_number: this.money_number + 1, money_start: this.count, money_max_downwind: 0, money_max_upwind: 0,
      money_real: 0n, money_target: 0n, money_manual_added: 0n, money_stage_added: 0n, money_b9_added: 0n, money_other_auto_added: 0n,
      money_peak: 0n, money_active: false, money_max_average: 0, money_max_average_old: 0 });
  }
  needQ() { return Q.cents(this.manual_target + this.auto_target - this.real_for_average); }
  // 240：平均负＝真实输÷下风口数（不含虚拟追加）；手动/自动虚拟追加各自÷下风口数，放进注码组合
  weightedAverage() { const need = -this.real_for_average; return this.diff < 0 && need > 0n ? dec28(Q.cents(need).div(-this.diff)) : null; }
  perHand(amount) { return this.diff < 0 && amount > 0n ? dec28(Q.cents(amount).div(-this.diff)) : null; }
  observeAverage() { if (this.count <= this.money_start || this.diff >= 0) return; const den = BigInt(-this.diff) * 100n, half = (need) => Number((2n * need + den) / (2n * den));
    const need = -this.real_for_average; if (need > 0n) { const v = half(need); if (v > this.money_max_average) this.money_max_average = v; }
    if (this.count <= this.avg_real_since) { const old = this.manual_target + this.auto_target - this.real_for_average; if (old > 0n) { const v = half(old); if (v > this.money_max_average_old) this.money_max_average_old = v; } } }
  virtual(amount, source = 'manual', kind = null) {
    this.target += amount; this.money_target += amount;
    if (source === 'automatic') { this.auto_target += amount; this.target_auto += amount; if (kind === 'stage') this.money_stage_added += amount; else if (kind === 'b9') this.money_b9_added += amount; else this.money_other_auto_added += amount; }
    else { this.manual_target += amount; this.money_manual_added += amount; }
    if (this.money_target - this.money_real > 0n) this.money_active = true;
    this.observeAverage();
  }
  record(result, profit, extra = 0n, autoStages = true, pa = profit) {   // 605：pa＝算平均负用的盈亏（0、0.1那口是0）
    this.count++; const d = result === this.direction ? 1 : -1; this.diff += d; this.money_diff += d;
    this.money_max_downwind = Math.min(this.money_max_downwind, this.money_diff);
    this.money_max_upwind = Math.max(this.money_max_upwind, this.money_diff);
    advanceCounts(this.count_boundaries, Math.max(0, -this.diff), result !== this.direction);
    this.real += profit; this.real_for_average += pa; this.money_real += profit;
    const deficit = Math.max(0, -this.diff);
    if (deficit >= 5 && this.reached.size < NODES.length) {
      for (const [t, add] of (this.b9_enabled ? b9Nodes(this.b9_stake) : goalNodes(this.goal)))
        if (deficit >= t && !this.reached.has(t)) { this.reached.add(t); if (autoStages && this.auto_enabled) this.virtual(add, 'automatic', 'stage'); }
    }
    if (deficit >= 20 && this.b9_baseline === null) {
      const need = this.manual_target + this.auto_target - this.real_for_average;
      this.b9_baseline = dec28(Q.cents(need > 0n ? need : 0n).div(deficit));
    }
    if (this.b9_enabled && this.b9_baseline !== null && deficit > this.b9_max_deficit && deficit >= 30 && deficit % 10 === 0) {
      const extraB9 = (deficit <= this.b9_max_deficit) ? 0n : b9Addition(deficit, this.b9_baseline, this.needQ(), deficit, this.b9_stake);
      const goal = b9Target(deficit, this.b9_baseline, this.b9_stake);   // 233：B9 逐节点明细（电脑版 b9_rows）
      this.b9_rows.push({ count: this.count, node: deficit, denominator: deficit, baseline: this.b9_baseline, stake: this.b9_stake, before: dec28(this.needQ().div(deficit)), target: goal, addition: extraB9 });
      if (extraB9 && this.auto_enabled) this.virtual(extraB9, 'automatic', 'b9');
    }
    if (extra && this.auto_enabled) this.virtual(extra, 'automatic', 'b9');
    this.b9_max_deficit = Math.max(this.b9_max_deficit, deficit);
    this.observeAverage();
    if (-this.money_real > this.money_peak) this.money_peak = -this.money_real;
    this.observeCapacity();   // 这一口的自动追加都结算完再观察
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
      auto_enabled: this.auto_enabled, manual_average: this.perHand(this.manual_target), auto_average: this.perHand(this.auto_target),
      count_dynamic: countQuotes(deficit, this.needQ(), this.count_boundaries, this.direction),
      money_number: this.money_number, money_hands: this.count - this.money_start, money_profit: this.money_real, money_goal: this.money_target,
      money_pending: this.money_target - this.money_real > 0n ? this.money_target - this.money_real : 0n,
      money_max_downwind: this.money_max_downwind, money_max_upwind: this.money_max_upwind, money_rounds: this.money_rounds,
      max_average: this.money_max_average, money_peak: this.money_peak, reached: [...this.reached].sort((a, b) => a - b), distribution,
      b9: { enabled: this.b9_enabled, stake: this.b9_stake, baseline: this.b9_baseline, max_deficit: this.b9_max_deficit, rows: this.b9_rows },
      reserve: availableStakes(this.reserve_budget, this.money_real, this.money_diff), money_max_capacity: this.money_max_capacity,
      money_capacity_partial: this.money_capacity_partial, money_max_capacity_details: this.money_max_capacity_details };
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

// ---------- 容量：手机版先做50万口（电脑版为300万口） ----------
export let RECORD_LIMIT = 500000, LIMIT_TEXT = '已达到当前版本50万口容量，历史数据保留，请等待经验证的升级版本'; export const BATCH = 2500;
export function setRecordLimit(n) { RECORD_LIMIT = n; LIMIT_TEXT = '已达到当前版本' + (n >= 10000 ? n / 10000 + '万' : n) + '口容量，历史数据保留，请等待经验证的升级版本'; }

// ---------- 紧凑账本（类型数组，50万口也不占多少内存）----------
// kind: 1=B 2=P 3=存取款 4=快速盈亏；amount: 注额或金额（分）；flag: 1=下一口重开；t: 时间（秒）
const KIND = { B: 1, P: 2, U: 3, Q: 4 }, KCH = ['', 'B', 'P', 'U', 'Q'];
export class EventStore {
  constructor(cap = 1024) { this.n = 0; this._alloc(cap); }
  _alloc(cap) { const o = this; const id = new Int32Array(cap), kind = new Uint8Array(cap), amt = new Float64Array(cap), flag = new Uint8Array(cap), t = new Uint32Array(cap), src = new Uint8Array(cap), dev = new Uint8Array(cap);
    if (o.id) { id.set(o.id.subarray(0, o.n)); kind.set(o.kind.subarray(0, o.n)); amt.set(o.amt.subarray(0, o.n)); flag.set(o.flag.subarray(0, o.n)); t.set(o.t.subarray(0, o.n)); src.set(o.src.subarray(0, o.n)); dev.set(o.dev.subarray(0, o.n)); }
    Object.assign(o, { id, kind, amt, flag, t, src, dev, cap }); }
  get length() { return this.n; }
  push(e) { if (this.n === this.cap) this._alloc(this.cap * 2); const i = this.n++; this.id[i] = e.id; this.kind[i] = KIND[e.k]; this.amt[i] = Number(e.amt); this.flag[i] = (e.flag ? 1 : 0) | (e.side === 'P' ? 2 : 0) | (e.bx ? 4 : 0); this.t[i] = e.t || 0; this.src[i] = e.src || 0; this.dev[i] = e.dev || 0; return i; }
  insertAt(i, e) { this.push(e); const last = this.n - 1; if (i >= last) return i; for (const a of [this.id, this.kind, this.amt, this.flag, this.t, this.src, this.dev]) { const v = a[last]; a.copyWithin(i + 1, i, last); a[i] = v; } return i; }
  raw(i) { return { id: this.id[i], k: KCH[this.kind[i]], amt: this.amt[i], flag: this.flag[i] & 1, side: this.flag[i] & 2 ? 'P' : 'B', bx: this.flag[i] & 4 ? 1 : 0, t: this.t[i], src: this.src[i], dev: this.dev[i] }; }
  get(i) { const k = KCH[this.kind[i]], amt = BigInt(this.amt[i]);
    if (k === 'B' || k === 'P') return { id: this.id[i], a: k, b: amt, c: this.flag[i] & 1, side: this.flag[i] & 2 ? 'P' : 'B', bx: this.flag[i] & 4 ? 1 : 0, t: this.t[i] };
    // 462：纯净账户——快速盈亏全部不算；改之前的存取款 / 修改账户资产不算（记录都还在，只是不计入，book.pure 去掉就恢复）
    const off = k === 'Q' ? this.noQuick || (this.quickCut > 0 && this.id[i] <= this.quickCut) : this.pureCut > 0 && this.id[i] <= this.pureCut;   // 485：赢、输框放回来以后新记的快速盈亏照常计入，462以前的照旧不算
    return { id: this.id[i], a: null, b: null, u: off ? 0n : amt, quick: k === 'Q', t: this.t[i] }; }
  isValid(i) { return this.kind[i] === 1 || this.kind[i] === 2; }
  lastId() { return this.n ? this.id[this.n - 1] : 0; }
  indexOf(id) { let lo = 0, hi = this.n - 1; while (lo <= hi) { const m = (lo + hi) >> 1, v = this.id[m]; if (v === id) return m; if (v < id) lo = m + 1; else hi = m - 1; } return -1; }
  removeAt(i) { for (const a of [this.id, this.kind, this.amt, this.flag, this.t, this.src, this.dev]) a.copyWithin(i, i + 1, this.n); this.n--; }
  // 每块2500口编码成短文字：类型+金额(36进制)+[!重开]+[^通用模式押闲赢]+[#编号差]+[@时间差]+[~买点来源]
  encode(from, to) { const out = []; let pid = from ? this.id[from - 1] : 0, pt = from ? this.t[from - 1] : 0;
    for (let i = from; i < to; i++) { const a = this.amt[i]; let s = KCH[this.kind[i]] + (a < 0 ? '-' + (-a).toString(36) : a.toString(36));
      if (this.flag[i] & 1) s += '!'; if (this.flag[i] & 2) s += '^'; if (this.flag[i] & 4) s += '*'; const d = this.id[i] - pid; if (d !== 1) s += '#' + d.toString(36); const dt = this.t[i] - pt; if (dt) s += '@' + (dt < 0 ? '-' + (-dt).toString(36) : dt.toString(36)); if (this.src[i]) s += '~' + this.src[i].toString(36); if (this.dev[i]) s += '&' + this.dev[i].toString(36); out.push(s); pid = this.id[i]; pt = this.t[i]; }
    return out.join(','); }
  decodeAppend(text) { if (!text) return; let pid = this.lastId(), pt = this.n ? this.t[this.n - 1] : 0;
    for (const tok of text.split(',')) { const m = /^([BPUQ])(-?[0-9a-z]+)(!?)(\^?)(\*?)(?:#([0-9a-z]+))?(?:@(-?[0-9a-z]+))?(?:~([0-9a-z]+))?(?:&([0-9a-z]+))?$/.exec(tok); if (!m) throw Error('账本数据损坏，无法读取');
      const amt = parseInt(m[2], 36), id = pid + (m[6] ? parseInt(m[6], 36) : 1), t = pt + (m[7] ? parseInt(m[7], 36) : 0);
      this.push({ id, k: m[1], amt, flag: m[3] === '!', side: m[4] ? 'P' : 'B', bx: !!m[5], t, src: m[8] ? parseInt(m[8], 36) : 0, dev: m[9] ? parseInt(m[9], 36) : 0 }); pid = id; pt = t; } }
}
let NOW_OVERRIDE = null, DEVICE = '';
export function setOpContext(sec, device) { NOW_OVERRIDE = sec; DEVICE = device || ''; }   // 共享账本：按操作记录里的时间和设备执行，几台设备结果一致
const now = () => NOW_OVERRIDE ?? Math.floor(Date.now() / 1000);

// ---------- 账本 ----------
export function newBook(direction, initialYuan = '2000') {
  return { schema: 2, direction, initial: cents(initialYuan), goal: 100000n, goalHis: 100000n, nextId: 1, store: new EventStore(), virtual: [], resets: [], closes: [],
    autoTargets: [], reserves: [], autoSwitch: [{ anchor: 0, enabled: false, order: 0 }], avgRealSince: 0, b9: [{ anchor: 0, enabled: true, stake: 1500n, order: 0 }], tiers: { current: ['30', '100', '200', '300'], history: ['30', '100', '200', '300'] },
    notes: {}, entry: defaultEntrySettings(), _order: 0 };
}
// 240 升级（电脑版 modification_one 第一次打开时）：自动追加从现有最后一口以后默认关闭；平均负从现有最后一个有效口以后只算真实输赢
// 462：纯净账户（用户要求）：账户资产＝初始资金＋每口输赢；去掉快速盈亏；这次改之前的存取款 / 修改账户资产都不再计入（之后新记的照常计入）。
// 只记一个标记 book.pure，账本里的记录一条不删；把 book.pure 去掉就能恢复原来的算法
export function applyPure(book) { const p = book.pure, st = book.store; if (!st) return; st.noQuick = !!(p && p.quick); st.pureCut = p && p.cash ? Number(p.cut) || 0 : 0; st.quickCut = p && !p.quick ? Number(p.qcut) || 0 : 0; }
export function upgrade462(book, cash = true) {
  if (book.pure) return false;
  book.pure = { cut: book.store.length ? book.store.lastId() : 0, cash: !!cash, quick: true }; applyPure(book); return true;
}
export function upgrade240(book, force = false) {
  if (book.autoSwitch && !force) return false;
  const st = book.store; let li = st.length - 1; while (li >= 0 && !st.isValid(li)) li--;
  book._order = (book._order || 0) + 1; book.autoSwitch = [{ anchor: st.length ? st.lastId() : 0, enabled: false, order: book._order }];
  if (book.avgRealSince == null) { let n = 0; for (let i = 0; i < st.length; i++) if (st.isValid(i) && (st.kind[i] === 1 || st.kind[i] === 2)) n++; book.avgRealSince = n; }
  return true;
}
const nextOrder = (book) => (book._order = (book._order || 0) + 1, book._order);

// 正数文字 → 精确分数（电脑版 positive：必须是有效正数）
export function qParse(text) {
  const t = String(text ?? '').trim(); if (!/^\d*\.?\d+$|^\d+\.$/.test(t)) throw Error('请输入有效正数');
  const [a, f = ''] = t.split('.'); const q = new Q(BigInt((a || '0') + f), 10n ** BigInt(f.length)); if (q.n <= 0n) throw Error('请输入有效正数'); return q;
}
export function pyDec(t) { qParse(t); let [a, f] = String(t).trim().split('.'); a = (a || '0').replace(/^0+(?=\d)/, ''); return f ? a + '.' + f : a; }   // 照 Python str(Decimal(text))
export function clockDuration(count, rate) {   // 电脑版 modification_one.duration：分钟保留分数，不另设舍入
  if (rate === '' || rate == null) return null; const r = qParse(rate), minutes = new Q(BigInt(count) * 60n).div(r), hours = minutes.n / (minutes.d * 60n);
  return { hours: Number(hours), minutes: minutes.sub(new Q(hours * 60n)), hours_decimal: new Q(BigInt(count)).div(r) };
}
// 庄闲回归 50%/100%（电脑版 downwind_recovery.Downwind）：从第一口下风开始，峰值、回归一半、回到零轴
export class Downwind {
  constructor() { this.count = 0; this.number = 1; this.active = false; this.start = 0; this.peak = 0; this.peakAt = 0; this.diff = 0; this.halfAt = null; this.rounds = []; }
  record(result, dir) {
    if (result !== 'B' && result !== 'P') return; this.count++; const bad = dir === 'P' ? 'B' : 'P';
    if (!this.active) { if (result !== bad) return; this.active = true; this.start = this.peakAt = this.count; this.peak = this.diff = 1; this.halfAt = null; return; }
    this.diff += result === bad ? 1 : -1;
    if (this.diff > this.peak) { this.peak = this.diff; this.peakAt = this.count; this.halfAt = null; }
    if (this.halfAt === null && this.diff <= Math.floor(this.peak / 2)) this.halfAt = this.count;
    if (this.diff === 0) { this.rounds.push(this.row(true)); this.number++; this.active = false; this.diff = this.peak = 0; this.halfAt = null; }
  }
  row(complete = false) {
    const h = this.halfAt, end = complete ? this.count : null;
    return { number: this.number, peak: this.peak, to_peak: this.peakAt - this.start + 1, peak_to_half: h !== null ? h - this.peakAt : null, total_half: h !== null ? h - this.start + 1 : null,
      peak_to_zero: end !== null ? end - this.peakAt : null, total_zero: end !== null ? end - this.start + 1 : null, state: complete ? '100%已完成' : h !== null ? '50%已完成' : '进行中', deficit: complete ? 0 : this.diff };
  }
  view(order = 'latest') {
    const rows = this.rounds.slice(); if (this.active) rows.push(this.row());
    if (order === 'latest') rows.reverse(); else if (order === 'small') rows.sort((a, b) => a.peak - b.peak || b.number - a.number); else rows.sort((a, b) => b.peak - a.peak || b.number - a.number);
    return rows;
  }
}
export function rateValue(v) { let q; try { q = qParse(v); } catch { throw Error('每小时口数须为有效正数'); } if (q.gt(new Q(1000000000n))) throw Error('每小时口数须为有效正数'); return pyDec(String(v).trim()); }
// ---------- 计算引擎：平时只算新的一口；修改以前的口才从头重算 ----------
export class Engine {
  constructor(book) { this.book = book; applyPure(book); this.reset(); }
  reset() {
    const b = this.book; this.mode = b.direction; this.dir = b.direction === 'P' ? 'P' : 'B'; this.initial = b.initial;
    this.state = zero(); this.inputRow = 10; this.lastValidId = 0; this.pos = 0; this.rows = []; this.bp705 = []; this.ended = 0;
    this.timeline = new Map();
    // 227：挂靠的那一口被删除（撤销/删除）时，追加等条目照电脑版保留在原来的位置：挂到它前面最近的一条记录上（电脑版删除只把那一口标成无效，不改后面的数字）
    const st = b.store, fix = (a) => { if (!a || st.indexOf(a) >= 0) return a; let lo = 0, hi = st.length; while (lo < hi) { const m = (lo + hi) >> 1; if (st.id[m] < a) lo = m + 1; else hi = m; } return lo ? st.id[lo - 1] : 0; };
    this.fixAnchor = fix;
    const put = (anchor, kind, value, seq) => { anchor = fix(anchor); if (!this.timeline.has(anchor)) this.timeline.set(anchor, []); this.timeline.get(anchor).push({ seq, kind, value }); };
    for (const x of b.b9) put(x.anchor, 'b9', x, x.order);
    for (const v of b.virtual) put(v.anchor, 'addition', v, v.order);
    for (const r of b.resets) put(r.anchor, 'reset', null, r.order);
    for (const c of b.closes) put(c.anchor, 'money_close', null, c.order);
    for (const a of b.autoTargets) put(a.anchor, 'auto_target', a.amount, a.order);
    for (const r of b.reserves || []) put(r.anchor, 'reserve_budget', r.amount, r.order);
    for (const a of b.autoSwitch || []) put(a.anchor, 'auto_switch', a.enabled, a.order);
    this.closeAt = new Map(); this.closeT = new Map(); for (const c of b.closes) { const a = fix(c.anchor); this.closeAt.set(a, Math.max(this.closeAt.get(a) || 0, c.at ?? c.anchor)); if (c.t) this.closeT.set(a, c.t); }
    this.sum = { current: new Summary(this.dir, b.goal), history: new Summary(this.dir, b.goalHis ?? b.goal) };
    for (const x of Object.values(this.sum)) x.avg_real_since = b.avgRealSince || 0;
    this.entry = new EntryTracker((b.entry || defaultEntrySettings()).stakes); this.strength = new StrengthTracker(); this.cm = new ComboTracker(); this.cm.strength = this.strength; this.uzK = 0;   /* 509：庄闲通用庄转闲这一组打到第几注 */ this.cm.playerOn = settings221(b.entry || defaultEntrySettings()).playerEnabled;   // 400：综合图形模型
    const win = (start) => ({ start, b: 0, p: 0, w: 0, l: 0, net: 0n, first: null });
    this.newWin = win; this.hw = win(0); this.aw = win(0);
    this.recovery = new Downwind(); this.clkP = 0; this.clkS = []; this.wageP = -1; this.wageAcc = [];   // 时薪及口数（电脑版 modification_one clock / wage.segments）
    const sr = b.notes?.smallRound; this.sr = sr ? { ...win(0), marker: sr, start: sr.anchorId ? null : 0, initial: sr.initial, found: !sr.anchorId, lost: false, quick: 0n, zero: 0, gained: 0n, lostAmt: 0n, stakeSum: 0n, stakeHands: 0 } : null;
    this.curVirt = []; this.currentRound = null; this.curStartFunds = null; this.assetRef = null; this.assetRounds = []; this.peak = 0n; this.natPeak = 0n; this.natAtFix = null; this.moneyNo = 1; this.switchAt = null;
    if (this.sr && !this.sr.found && this.fixAnchor(this.sr.marker.anchorId) === 0) this.srFound719();   // 719：重启前那一口删掉了，前面什么都没有
    this.anchored(0);
  }
  // 719（他说“都改掉”）：重启小回合前的最后一口被删掉，起点接到它前面最近的一条（存取款、快速输赢、账本开头都行），小回合不再归零
  srFound719() { const r = this.sr, s = this.state; r.found = true; r.viaAnchor = true; r.start = s.S; r.initial = r.marker.initial + (s.L + s.V - r.marker.anchorDelta); }
  applyItem(kind, value, eid) {
    const cur = this.sum.current;
    if (kind === 'auto_target') { cur.target += value - cur.target_auto; cur.target_auto = value; cur.auto_target = value; cur.observeAverage(); }
    else if (kind === 'b9') { cur.b9_enabled = value.enabled; cur.b9_stake = value.stake; }
    else if (kind === 'reserve_budget') { for (const s of Object.values(this.sum)) s.reserve_budget = value; }
    else if (kind === 'auto_switch') { for (const s of Object.values(this.sum)) s.auto_enabled = value; }
    else if (kind === 'money_close') { for (const s of Object.values(this.sum)) if (s.count > s.money_start) s.closeMoney('manual', eid); }
    else if (kind === 'reset') { cur.real = 0n; cur.target = 0n; cur.target_auto = 0n; cur.manual_target = 0n; this.curVirt = []; }
    else { this.curVirt.push(value); for (const s of Object.values(this.sum)) s.virtual(value.amount); }   // addition：value = 追加条目 {id, amount}
  }
  anchored(eid) {
    const list = this.timeline.get(eid); if (!list) return;
    const items = list.slice().sort((x, y) => (x.seq - y.seq) || ((x.kind === 'reset' ? 0 : 1) - (y.kind === 'reset' ? 0 : 1)));
    for (const { kind, value } of items) this.applyItem(kind, value, eid);
    this.observeCapacity();
  }
  observeCapacity() { for (const s of Object.values(this.sum)) s.observeCapacity(); }   // 电脑版每条记录之后都观察一次（快速盈亏也算）
  feed(i) {
    const st = this.book.store, ev = st.get(i), prevS = this.state; this.curT = ev.t;
    const cb = this.book.clockBounds; if (cb) while (this.clkP < cb.length && cb[this.clkP].end < ev.id) this.clkS[this.clkP++] = prevS.S;
    const boundary = prevS.S > 0 && prevS.S % BATCH === 0 && (prevS.E === 'B' || prevS.E === 'P');
    const row = boundary ? 11 : this.inputRow + 1; const prev = { ...prevS }; if (row === 11) prev.AE = 0;
    const [s, valid] = step(prev, { ...ev, dir: this.dir }, row, this.initial); this.inputRow = row; this.state = s;
    const sum = this.sum;
    if (valid) {
      this.lastValidId = ev.id; if (s.Y) this.ended++; const sW = s.EA || s.E, sE = KS627 ? s.E : sW; this.recovery.record(sE, this.dir);   // 568：sE＝按买的那边折算的输赢
      const ws = this.book.wageSegs; if (ws && ws.length) { while (this.wageP + 1 < ws.length && ev.id > ws[this.wageP + 1].after) this.wageP++; if (this.wageP >= 0 && ev.id > ws[this.wageP].after) { const a = this.wageAcc[this.wageP] || (this.wageAcc[this.wageP] = { count: 0, profit: 0n }); a.count++; a.profit += s.D; } }
      if (st.amt[i] !== 20) { const sym = this.dir === 'P' ? (ev.a === 'B' ? 'P' : 'B') : ev.a; { const zp = this.entry.zzx(); this.uzK = sym !== 'B' ? 0 : zp ? 1 : this.uzK > 0 ? this.uzK + 1 : 0; }   /* 509：庄转闲买庄赢了接着打下一注，输了这一组结束 */ this.entry.consume(sym, money(ev.b), SRC_NAME(st.src[i])); this.cm.consume(sym); this.strength.consume(sym); }   // 0.2 不进买点、强弱（508：先算综合买点再更新强弱，让这一口的买点用出牌前的庄闲强弱）
      for (const w of [this.hw, this.aw]) { if (s.S <= w.start) continue; if (w.first === null) w.first = this.initial + s.L + s.V - s.D; if (sE === 'B') w.b++; else w.p++; if (s.D > 0n) w.w++; else if (s.D < 0n) w.l++; w.net += s.D; }
      const r = this.sr;
      if (r && r.found && !r.lost && s.S > r.start) { if (sE === 'B') r.b++; else r.p++; if (s.D !== 0n) { if (ev.b > 0n) { r.stakeSum += ev.b; r.stakeHands++; } } if (s.D > 0n) { r.w++; r.gained += s.D; } else if (s.D < 0n) { r.l++; r.lostAmt -= s.D; } else r.zero++; }
      if (r && !r.found && ev.id === this.fixAnchor(r.marker.anchorId)) { r.found = true; r.viaAnchor = true; r.start = s.S; r.initial = r.marker.initial + (s.L + s.V - r.marker.anchorDelta); }
      this.rows.push({ id: ev.id, count: s.S, result: s.E, side: ev.side, bx: ev.bx ? 1 : 0, won: sW === this.dir, dev: this.book.store.dev[i] ? (this.book.devNames || [])[this.book.store.dev[i] - 1] || '' : '', bet: ev.b, profit: s.D, round: s.R, diff: s.F, roundProfit: s.I, funds: funds(s, this.initial), end: s.Y, t: ev.t });
      if (this.rows.length > 1200) this.rows.splice(0, 200);
      this.bp705.push({ count: s.S, result: s.E });   // 705：大路图要看整本账的每一口（上面的表格只留最近1000多口在内存里，账本本身每口都存着）
      if (s.R !== this.currentRound || this.curStartFunds === null) this.curStartFunds = funds(s, this.initial) - s.D;   // 255：本庄闲回合开始时的账户资产
      if (s.R !== this.currentRound) { if (this.currentRound !== null) { sum.current.resetCurrent(); this.curVirt = []; } this.currentRound = s.R; }
      const cur = sum.current, before = cur.auto_target;
      const pa605 = (typeof ZD605 !== 'undefined' && ZD605 && st.amt[i] !== 20 && ev.b >= 0n && ev.b < 100n) ? 0n : s.D;   // 605：0、0.1那口的钱不算进平均负
      cur.record(sE, s.D, 0n, true, pa605);
      const extra = cur.b9_enabled ? cur.auto_target - before : 0n;
      sum.history.record(sE, s.D, extra, !cur.b9_enabled, pa605);
      if (s.F === 0) { sum.current.resetCurrent(); this.curVirt = []; this.curStartFunds = funds(s, this.initial); }
    } else if (ev.quick) { if (this.sr && ev.id > this.sr.marker.quickFrom) this.sr.quick += ev.u; for (const x of Object.values(sum)) { x.real += ev.u; x.real_for_average += ev.u; x.money_real += ev.u; if (-x.money_real > x.money_peak) x.money_peak = -x.money_real; } }
    // 457：最后一口之后、重启小回合之前的存取款 / 快速盈亏，重启时已算进小回合启动资产；重算（刷新、重新打开）时也要算进去，否则启动资产会变
    if (!valid && ev.u != null && this.sr && this.sr.viaAnchor && ev.id <= this.sr.marker.quickFrom) this.sr.initial += ev.u;
    if (!valid && this.sr && !this.sr.found && ev.id === this.fixAnchor(this.sr.marker.anchorId)) this.srFound719();
    // 电脑版是“记完这一口就观察一次资产”，之后挂在这一口上的操作（如结束资金回合）再观察一次
    if (this.timeline.has(ev.id)) { this.observeAssets(ev.id); this.anchored(ev.id); } else this.observeCapacity();
    this.observeAssets(ev.id);
    this.pos = i + 1;
  }
  // 时薪及口数：手动计时回合（每小时口数折算时间）与时薪阶段（每段一小时口数，真实净输赢 ÷ 折算小时）
  clockView() {
    const b = this.book, cb = b.clockBounds || [], S = (k) => (k < this.clkP ? this.clkS[k] : this.state.S), out = []; let start = 0;
    cb.forEach((x, k) => { const c = S(k); out.push({ number: k + 1, count: c - start, rate: x.rate, time: clockDuration(c - start, x.rate), ended: true }); start = c; });
    out.push({ number: cb.length + 1, count: this.state.S - start, rate: b.clockRate || '', time: clockDuration(this.state.S - start, b.clockRate || ''), ended: false });
    const wages = (b.wageSegs || []).map((w, k) => { const a = this.wageAcc[k] || { count: 0, profit: 0n }; return { after: w.after, rate: w.rate, count: a.count, profit: a.profit }; });
    let hrs = new Q(0n), prof = 0n, cnt = 0;
    for (const w of wages) { const h = new Q(BigInt(w.count) * 1n, 1n).div(qParse(w.rate)); w.hours = h; w.hourly = w.count && w.profit > 0n ? Q.cents(w.profit).div(h) : null; hrs = hrs.add(h); prof += w.profit; cnt += w.count; }
    return { clock: out.reverse(), wages, total: { count: cnt, profit: prof, hours: hrs, hourly: cnt && prof > 0n ? Q.cents(prof).div(hrs) : null } };
  }
  observeAssets(eid) {
    const balance = funds(this.state, this.initial), cv = this.sum.current;
    if (cv.money_number !== this.moneyNo && this.switchAt === null) { this.switchAt = this.closeAt.has(eid) ? this.closeAt.get(eid) : eid; this.switchT = this.closeT.get(eid) || this.curT || 0; }
    if (this.switchAt !== null && eid >= this.switchAt) {   // 228：动用统计表另记已打口数、结束类型、结束时间
      const mr = cv.money_rounds.findLast((r) => r.number === this.moneyNo);
      this.assetRounds.push({ number: this.moneyNo, max_assets: this.peak, ending_balance: balance, hands: mr ? mr.hands : null, reason: mr ? mr.type : null, t: this.switchT || 0 }); this.moneyNo = cv.money_number; this.peak = 0n; this.natPeak = 0n; this.natAtFix = null; this.assetRef = balance; this.switchAt = null; }
    if (this.assetRef === null) this.assetRef = cv.count > cv.money_start ? this.initial : balance;
    const used = this.assetRef - balance > 0n ? this.assetRef - balance : 0n, cap = this.assetRef > 0n ? this.assetRef : 0n;
    let u = used < cap ? used : cap; if (this.moneyNo === 1 && u > this.initial) u = this.initial; if (u > this.natPeak) this.natPeak = u;
    // 249：手动改过的最大动用资产，改多少就是多少（升级、同步、重算都不变）；存取款、修改账户资产都不影响它；
    //      之后只有本资金回合的真实亏损比改的时候更大，才按多亏的部分往上加
    const fix = this.book.peakFix;
    if (fix && fix.n === this.moneyNo) {
      const loss = cv.money_peak || 0n;
      if (eid <= fix.anchor || this.natAtFix === null) { this.peak = BigInt(fix.value); this.natAtFix = loss; }
      else this.peak = BigInt(fix.value) + (loss > this.natAtFix ? loss - this.natAtFix : 0n);
    }
    else this.peak = this.natPeak;
    if (typeof MP591 !== 'undefined' && MP591 && !(typeof MP592 !== 'undefined' && MP592) && this.natPeak > this.peak) this.peak = this.natPeak;   // 592：不再用整段历史最低点（他账上出现过资产到0的时刻，结果显示18000），改在页面里用“现在的回撤＋存下的节点”   // 591（他定的）：最大动用资产跟着回撤走——（开始资产－现在资产）比手填的大就用大的，回撤变浅不往回降；只影响显示，不进下注计算   // 237：手动校正的最大动用资产（照电脑版实时记下的数），之后只有回撤更大才往上涨
    const start = this.state.S - (cv.count - cv.money_start); if (start !== this.aw.start) this.aw = this.newWin(start);   // 本资金回合统计窗口（电脑版 asset_stats_148）
  }
  assetStats() {
    const f = funds(this.state, this.initial), v = (w, initial) => ({ initial, account_assets: f, hands: w.b + w.p, banker: w.b, player: w.p, wins: w.w, losses: w.l, net: w.net });
    return { current: v(this.aw, this.aw.first !== null ? this.aw.first : f), history: v(this.hw, this.initial) };
  }
  // 519：账面资产差额用于显示及结转。旧流水净额仍供历史操作回放和注码组合使用。
  smallRound519() {
    const r = this.smallRound(), notes = this.book.notes, rows = notes.srHist || [];
    const sum = rows.reduce((v, x) => v + BigInt(x.net || 0), 0n);
    const prior = BigInt(notes.smallRound?.cumulative || 0);
    const adjustment = BigInt(notes.srAdjustment519 ?? (rows.length ? 0n : prior));
    return { ...r, net: r.active ? r.account_assets - r.initial : r.net,
      ledgerNet: r.net, adjustment, cumulative_profit: sum + adjustment,
      previousTotal: notes.srPrevious519 ?? (prior !== sum + adjustment ? String(prior) : null) };
  }
  smallRound() {   // 电脑版 small_round_144.view
    const r = this.sr, f = funds(this.state, this.initial);
    const empty = (initial) => ({ hands: 0, banker: 0, player: 0, wins: 0, losses: 0, zero: 0, gained: 0n, lost: 0n, net: 0n, initial, code_hole_stake_sum: 0n, code_hole_stake_hands: 0, code_hole_complete: true });
    if (!r) return { ...empty(f), status: '未启动：点击重启', active: false };
    if (!r.found || r.lost) return { ...empty(r.marker.initial), account_assets: f, status: '无法核实小回合起点，请核对历史或重启', active: false };
    const adj = r.marker.adj || {}, ab = Number(adj.b || 0), ap = Number(adj.p || 0);   // 264：小回合数据手动修改（只改小回合展示，重启后清零）
    const net = r.gained - r.lostAmt + r.quick + BigInt(adj.net || 0), bb = Math.max(0, r.b + ab), pp = Math.max(0, r.p + ap), hands = bb + pp;
    return { hands, banker: bb, player: pp, wins: r.w, losses: r.l, zero: r.zero, gained: r.gained, lost: r.lostAmt, net, initial: r.initial, code_hole_stake_sum: r.stakeSum, code_hole_stake_hands: r.stakeHands, code_hole_complete: true,
      status: '统计中', active: true, cumulative_profit: r.marker.cumulative || 0n, start_count: r.start, account_assets: f };
  }
  // 补算到账本末尾；onProgress 可显示进度（每 chunk 口让出一次）
  catchUp() { const st = this.book.store; while (this.pos < st.length) this.feed(this.pos); return this; }
  async catchUpAsync(onProgress, chunk = 20000) { const st = this.book.store; while (this.pos < st.length) { const end = Math.min(st.length, this.pos + chunk); while (this.pos < end) this.feed(this.pos); if (onProgress) onProgress(this.pos, st.length); await new Promise((r) => setTimeout(r, 0)); } return this; }
  strengthView() { const v = this.strength.view(); return v; }
  entryView(cur = this.sum.current.view()) {   // 221 买点（电脑版 SixModelUI 206 规则 + 221 每口审核）
    const S = this.book.entry || defaultEntrySettings(), dir = this.book.direction === 'P' ? 'P' : 'B', sr = this.smallRound();
    const combo = comboSettings(this.book.combo241), items = comboValues(cur, sr, this.book.notes?.smallRoundHoleBase ?? '', combo.increment, dir, combo);
    const basis = linkBasis(cur, settings221(S), comboTotal(items, combo.checks));
    const aw = this.assetStats().current, dw = Math.max(0, (dir === 'P' ? aw.banker - aw.player : aw.player - aw.banker));   // 369：本回合下风口数（同主界面平均负）
    const cs = this.cm.signals(settings221(S).playerEnabled);
    return { ...entryAdvice221(this.entry.state(), this.entry.roadSymbols(), S, basis, this.strength.view(), this.strengthMode || '86版', { dir, sr, dw }), combo: { items, total: comboTotal(items, combo.checks), settings: combo },
      cm: { ...cs, count: this.cm.count, prevKind: this.cm.count ? this.cm.kindAt(this.cm.count - 1) : '', kinds: Array.from({ length: Math.min(60, this.cm.count) }, (_, k) => this.cm.kindAt(this.cm.count - 1 - k)), names: Array.from({ length: Math.min(60, this.cm.count) }, (_, k) => this.cm.nameAt(this.cm.count - 1 - k)), alt: this.cm.alt() } };   // 413：交替行情   // 404：kinds[0]＝最近一口当时的买点种类，往前依次排   // 400：综合图形模型（下一口的买点 + 上一口是哪种买点）
  }
  // 233：资金回合最大平均负“看到过的值”另存（电脑版 money_average_observed）：已结束的资金回合保留当时看到的峰值，
  // 以后改历史、改虚拟追加、重算都不回头改；进行中的回合按这次重算的值记下，结束时与记下的值取大。
  observePeaks() {
    const obs = this.book.avgObserved || (this.book.avgObserved = {});
    for (const [side, sm] of Object.entries(this.sum)) {
      for (const row of sm.money_rounds) {
        const key = side + ':' + (row.end - row.hands), old = obs[key];
        if (old && old[1]) row.max_average = old[0];
        else { row.max_average = Math.max(row.max_average, old ? old[0] : 0); obs[key] = [row.max_average, 1]; }
      }
      if (sm.count > sm.money_start) { const key = side + ':' + sm.money_start, old = obs[key]; if (!old || old[1] || sm.money_max_average !== old[0]) obs[key] = [sm.money_max_average, 0]; }
    }
  }
  view() {
    const state = this.state, initial = this.initial;
    let peak = this.peak, assetRounds = this.assetRounds;
    if (this.switchAt !== null) { const mr = this.sum.current.money_rounds.findLast((r) => r.number === this.moneyNo); assetRounds = [...assetRounds, { number: this.moneyNo, max_assets: peak, ending_balance: funds(state, initial), hands: mr ? mr.hands : null, reason: mr ? mr.type : null, t: this.switchT || 0 }]; peak = 0n; }
    this.observePeaks();
    const cur = this.sum.current.view(), hist = this.sum.history.view();
    if (this.sum.current.b9_enabled) hist.distribution = cur.distribution.slice();   // 电脑版：B9 开着时历史的预盈分布跟本回合一样（历史算的是同一批 B9 追加）
    { // 255：平均负＝（回合开始时的账户资产 − 现在的账户资产）÷ 下风口数（赌场真实输掉的钱，含存取款）；第1回合本回合与历史一样
      const f = funds(state, initial), av = (start, diff) => { const need = start - f; return diff < 0 && need > 0n ? dec28(Q.cents(need).div(-diff)) : null; };
      const put = (o, a) => { o.average = a ? Number(a.roundTo(0)) : null; o.average_exact = a; o.dynamic = dynamicTiers(a); };
      put(cur, av(this.curStartFunds ?? initial, cur.diff)); put(hist, av(initial, hist.diff)); }
    const strategy = { ...state, I: cur.profit, L: hist.profit };
    const combined = cur.auto_target + cur.manual_target;
    return { state, rows: this.rows, bp705: this.bp705, ended: this.ended, funds: funds(state, initial), initial, lastValidId: this.lastValidId, current: cur, history: hist, strategy,
      virtual: { auto_added: cur.auto_target, manual_added: cur.manual_target, combined_added: combined,
        combined_profit: cur.real_for_average - combined, combined_assets: initial + cur.real_for_average - combined + BigInt(this.book.virtAssetOffset || 0) },   // 241：做盘虚拟资产可手动修改（只改显示的起点，之后照常随盈亏变化）
      max_assets: peak, asset_rounds: assetRounds, entry: this.entryView(cur),
      interval: { current: interval(strategy, this.book.tiers.current, true), history: interval(strategy, this.book.tiers.history, false) } };
  }
}
export function replay(book) { return new Engine(book).catchUp().view(); }

// ---------- 操作：直接改账本，再让引擎补算（不复制整本账）----------
// 每个操作返回 { rebuild: 是否需要从头重算, from: 云端需要重存的起始口序号 }
// 共享账本：每口记下是哪台设备记的（设备名列表存在账本里）
function devIndex(book) { if (!DEVICE) return 0; book.devNames = book.devNames || []; let i = book.devNames.indexOf(DEVICE); if (i < 0) { if (book.devNames.length >= 250) return 0; book.devNames.push(DEVICE); i = book.devNames.length - 1; } return i + 1; }
// 操作记录（撤销、修改、删除、恢复都留记录；最多保留2000条）
function audit(book, action, detail) { const n = book.notes || (book.notes = {}); n.audit = [...(n.audit || []), { t: now(), by: DEVICE || '本机', action, detail }].slice(-2000); }
export class Session {
  constructor(book) { this.book = book; this.engine = new Engine(book); }
  view() { return this.engine.view(); }
  _validCount() { return this.engine.state.S; }
  record(result, stakeYuan, { restart = false, side = 'B', bx = false } = {}) {
    if (result === 'T') return { from: null };
    if (!['B', 'P'].includes(result)) throw Error('结果只能为B或P');
    const stake = cents(stakeYuan === '' || stakeYuan == null ? '0' : stakeYuan); if (stake < 0n) throw Error('下注金额不能小于0');
    if (this._validCount() + 1 > RECORD_LIMIT) throw Error(LIMIT_TEXT);
    const src = SRC_CODE(this.engine.entryView().source);   // 记下这一口按哪个买点下注（四式胜进注码要用，与电脑版相同）
    const i = this.book.store.push({ id: this.book.nextId++, k: result, amt: stake, flag: restart, side: this.book.direction === 'U' && result === 'B' ? side : 'B', bx: BX568 && bx && this.book.direction !== 'U' && stake >= 100n, t: now(), src, dev: devIndex(this.book) }); this.engine.catchUp(); return { from: i };
  }
  cash(yuan) { const v = cents(yuan); const i = this.book.store.push({ id: this.book.nextId++, k: 'U', amt: v, t: now() }); this.engine.catchUp(); return { from: i }; }
  quick(won, yuan, side = 'B', exact = false) {
    const stake = cents(yuan); if (stake < 0n) throw Error('请输入非负金额');
    // 485：电脑版赢、输两个框放回来（用户要求）：第一次再记快速盈亏时打开，以前（462去掉时）的快速盈亏记录照旧不算，从这一条起照常计入
    if (this.book.pure && this.book.pure.quick) { this.book.pure.quick = false; this.book.pure.qcut = this.book.store.length ? this.book.store.lastId() : 0; applyPure(this.book); }
    const banker = this.book.direction === 'B' || this.book.direction === 'S' || (this.book.direction === 'U' && side !== 'P');   // 486：评分打庄也是打庄，赢了扣5%（跟记一口庄赢一样；461以前评分打庄没扣）
    const delta = won ? (exact ? stake : banker ? (stake * 95n + 50n) / 100n : stake) : -stake;   // 485：赢框填多少就加多少（exact），输框填多少就减多少
    const i = this.book.store.push({ id: this.book.nextId++, k: 'Q', amt: delta, t: now() }); this.engine.catchUp(); return { from: i };
  }
  _anchorItem(list, item, kind, value) {   // 新条目挂在最后一口上：引擎已算到最后一口，直接补上这一条即可
    const b = this.book; item.order = nextOrder(b); list.push(item);
    const e = this.engine; if (!e.timeline.has(item.anchor)) e.timeline.set(item.anchor, []); e.timeline.get(item.anchor).push({ seq: item.order, kind, value });
    e.applyItem(kind, value, item.anchor); e.observeCapacity(); e.observeAssets(item.anchor); return { from: null };
  }
  addVirtual(yuan) { const v = cents(yuan); if (v === 0n) throw Error('请填正数（追加）或负数（减少），不能为0'); if (v < 0n && this.engine.sum.current.manual_target + v < 0n) throw Error('手动虚拟追加最多只能减到0（现在手动部分是 ' + money(this.engine.sum.current.manual_target) + ' 元）'); const item = { id: 'v' + nextOrder(this.book), anchor: this.book.store.lastId(), amount: v, t: now() }; return this._anchorItem(this.book.virtual, item, 'addition', item); }   // 245：手动虚拟追加可填负数＝减少
  // ---------- 233：虚拟追加管理（电脑版 virtual_accounts._edit_rows / set_total）、预盈、B9 ----------
  _editVirtual(changes) {   // [[id, 新金额分 或 null=删除], ...]；只改虚拟目标，不动真实记录
    if (!changes.length) return { from: null }; if (new Set(changes.map((c) => c[0])).size !== changes.length) throw Error('同一笔虚拟追加不能重复修改');
    for (const [id, v] of changes) { if (!this.book.virtual.some((x) => x.id === id)) throw Error('该虚拟追加记录已不存在，请刷新历史再操作'); if (v !== null && v <= 0n) throw Error('虚拟追加金额须为正数，最多两位小数；清零请选删除'); }
    const del = new Set(changes.filter((c) => c[1] === null).map((c) => c[0])), upd = new Map(changes.filter((c) => c[1] !== null));
    this.book.virtual = this.book.virtual.filter((x) => !del.has(x.id)).map((x) => (upd.has(x.id) ? { ...x, amount: upd.get(x.id) } : x));
    return { rebuild: true, from: null };
  }
  reviseVirtual(id, yuan) { const v = cents(yuan); if (v <= 0n) throw Error('虚拟追加金额须为正数，最多两位小数；清零请选删除'); return this._editVirtual([[id, v]]); }
  removeVirtual(ids) { const list = [...new Set(ids)]; if (!list.length) throw Error('请选择要删除的追加记录'); return this._editVirtual(list.map((id) => [id, null])); }
  setVirtualTotal(yuan) {   // 改本回合手动虚拟追加总额：先改最近一笔，减少时从最近往前减到0为止（电脑版 set_total）
    const target = cents(yuan); if (target < 0n) throw Error('本回合虚拟追加不得小于0');
    const entries = this.engine.curVirt.slice().reverse(), old = entries.reduce((t, x) => t + x.amount, 0n);
    if (old === target) return { from: null };
    if (!entries.length) return this.addVirtual(money(target));
    const delta = target - old; let changes = [];
    if (delta > 0n) changes = [[entries[0].id, entries[0].amount + delta]];
    else { let left = -delta; for (const x of entries) { if (left <= 0n) break; const cut = x.amount < left ? x.amount : left, rest = x.amount - cut; changes.push([x.id, rest > 0n ? rest : null]); left -= cut; } if (left !== 0n) throw Error('虚拟追加调整金额超过有效历史'); }
    return this._editVirtual(changes);
  }
  // 时薪及口数（电脑版 modification_one：clock.rate / finish_clock / wage.rate）
  // 返水资金转出（电脑版 rebate_log：独立记账，不进下注和资金计算）
  _rebateCents(text) { const m = /^([0-9]{1,12})(?:\.([0-9]{1,2}))?$/.exec(String(text ?? '').trim()); if (!m) throw Error('请输入有效的正数金额，最多两位小数。'); const c = BigInt(m[1]) * 100n + BigInt((m[2] || '').padEnd(2, '0')); if (c === 0n) throw Error('金额必须大于零。'); return c; }
  addRebate(text) { const c = this._rebateCents(text), b = this.book, list = b.rebates || (b.rebates = []); const id = list.reduce((m, r) => Math.max(m, r.id), 0) + 1; list.push({ id, cents: c, t: now() }); return { from: null }; }
  updateRebate(id, text) { const c = this._rebateCents(text), r = (this.book.rebates || []).find((x) => x.id === id); if (!r) throw Error('这笔记录已不存在。'); r.cents = c; return { from: null }; }
  deleteRebate(id) { const list = this.book.rebates || [], i = list.findIndex((x) => x.id === id); if (i < 0) throw Error('这笔记录已不存在。'); list.splice(i, 1); return { from: null }; }
  setRecoveryRate(text) { this.book.recoveryRate = rateValue(text); return { from: null }; }
  setClockRate(text) { const v = String(text ?? '').trim(); if (v !== '') qParse(v); this.book.clockRate = v === '' ? '' : pyDec(v); return { from: null }; }
  finishClock(text) {
    if (text !== undefined) this.setClockRate(text); const b = this.book, st = b.store, cb = b.clockBounds || (b.clockBounds = []), last = cb.length ? cb[cb.length - 1].end : 0, end = st.lastId();
    let ok = false; for (let i = st.length - 1; i >= 0 && st.id[i] > last; i--) if (st.isValid(i)) { ok = true; break; }
    if (!ok) throw Error('当前回合没有有效口数'); qParse(b.clockRate); cb.push({ end, rate: b.clockRate }); return { from: null };
  }
  setWageRate(text) {
    const v = pyDec(String(text ?? '').trim()), b = this.book, ws = b.wageSegs || (b.wageSegs = []);
    if (!ws.length) { ws.push({ after: 0, rate: v }); return { rebuild: true, from: null }; }
    if (ws[ws.length - 1].rate !== v) ws.push({ after: b.store.lastId(), rate: v }); return { from: null };
  }
  setGoal(side, yuan) {   // 预盈（电脑版 current.goal / history.goal）：改了以后整本重新计算
    const v = cents(yuan); if (v <= 0n) throw Error('预盈须为正数'); const key = side === 'history' ? 'goalHis' : 'goal';
    if (this.book.goalHis == null) this.book.goalHis = this.book.goal;   // 老账本两边原来共用一个预盈：改哪一边，另一边都保持原值
    if (this.book[key] === v) return { from: null }; this.book[key] = v; return { rebuild: true, from: null };
  }
  setB9(enabled, yuan) {   // B9 比例追加开关与起始注（电脑版 set_b9：从当前口以后生效）
    const s = cents(yuan); if (s <= 0n) throw Error('起始注必须为正数'); if (s > 100000000000n) throw Error('起始注最多两位小数，且不超过十亿');
    const item = { anchor: this.book.store.lastId(), enabled: !!enabled, stake: s }; return this._anchorItem(this.book.b9, item, 'b9', item);
  }
  resetVirtual() { return this._anchorItem(this.book.resets, { anchor: this.book.store.lastId() }, 'reset', null); }
  setAutoTarget(yuan) { const t = cents(yuan); if (t < 0n) throw Error('自动虚拟追加不得小于0'); if (this.view().current.auto_target === t) return { from: null }; return this._anchorItem(this.book.autoTargets, { anchor: this.book.store.lastId(), amount: t }, 'auto_target', t); }
  // 电脑版改总资产后整本重算：挂在最后一口上的总资产排在这一口之后的观察之前，所以这里也从头重算
  // 238：虚拟利润自动追加（预盈分档／B9）开关，从最新一口以后生效；已发生的追加不变，手动追加不受影响
  setAutoEnabled(on) { const b = this.book; b.autoSwitch = b.autoSwitch || []; if (this.view().current.auto_enabled === !!on) return { from: null }; return this._anchorItem(b.autoSwitch, { anchor: b.store.lastId(), enabled: !!on }, 'auto_switch', !!on); }
  pureAccount(cash = true) { if (this.book.pure) return { from: null }; upgrade462(this.book, cash); return { rebuild: true, from: null }; }   // 462：共享账本也走操作，几台设备结果一样
  upgrade240() { if (this.book.autoSwitch) return { from: null }; upgrade240(this.book); return { rebuild: true, from: null }; }
  setReserve(yuan) { const v = budgetValue(yuan); const b = this.book; b.reserves = b.reserves || []; b.reserves.push({ anchor: b.store.lastId(), amount: v, order: nextOrder(b) }); return { rebuild: true, from: null }; }
  setStartStake(yuan, enabled = true) { const s = cents(yuan); if (s <= 0n) throw Error('起始注必须为正数'); const item = { anchor: this.book.store.lastId(), enabled, stake: s }; return this._anchorItem(this.book.b9, item, 'b9', item); }
  finishMoneyRound() {
    const v = this.view(); if (v.current.money_hands <= 0) throw Error('本资金回合没有新增有效口数');
    const b = this.book; if (b.closes.some((c) => c.anchor === v.lastValidId)) throw Error('当前口数的资金回合已经手动结束，请先记录下一口');
    const ct = now(); b.closes.push({ anchor: v.lastValidId, at: b.store.lastId(), order: nextOrder(b), t: ct }); this.engine.closeT.set(v.lastValidId, ct);
    if (v.lastValidId === b.store.lastId()) { this.engine.closeAt.set(v.lastValidId, b.store.lastId()); this.engine.applyItem('money_close', null, v.lastValidId); this.engine.observeAssets(v.lastValidId);
      const e = this.engine; if (!e.timeline.has(v.lastValidId)) e.timeline.set(v.lastValidId, []); e.timeline.get(v.lastValidId).push({ seq: b._order, kind: 'money_close', value: null }); return { from: null }; }
    return { rebuild: true, from: null };   // 结束点之后还有存取款或快速盈亏：从头重算以与电脑版一致
  }
  deleteIds(ids, why = '删除') {   // 删除先进回收站，可恢复
    const st = this.book.store, n = this.book.notes || (this.book.notes = {}); let first = st.length; const bin = [...(n.recycle || [])], gone = [];
    for (const id of ids) { const i = st.indexOf(id); if (i >= 0) { const r = st.raw(i); bin.push({ ...r, amt: String(r.amt), at: now(), by: DEVICE || '本机', why }); gone.push((r.k === 'B' || r.k === 'P' ? r.k + ' ' : '') + money(BigInt(r.amt))); st.removeAt(i); first = Math.min(first, i); } }
    n.recycle = bin.slice(-500); if (gone.length) audit(this.book, why, gone.length + '条：' + gone.slice(0, 5).join('，') + (gone.length > 5 ? '……' : ''));
    return { rebuild: true, from: first };
  }
  restore(id) {   // 从回收站恢复到原来的位置
    const n = this.book.notes || {}, bin = n.recycle || [], k = bin.findIndex((x) => x.id === id); if (k < 0) throw Error('回收站里没有这一条');
    const r = bin[k], st = this.book.store; if (st.indexOf(id) >= 0) throw Error('这一条已经在账本里');
    let lo = 0, hi = st.length; while (lo < hi) { const m = (lo + hi) >> 1; if (st.id[m] < id) lo = m + 1; else hi = m; }
    st.insertAt(lo, { ...r, amt: Number(r.amt) }); n.recycle = bin.filter((_, j) => j !== k); audit(this.book, '恢复', (r.k === 'B' || r.k === 'P' ? r.k + ' ' : '') + money(BigInt(r.amt)));
    return { rebuild: true, from: lo };
  }
  setNotes(patch) { const cur = this.book.notes || {}; let p = patch;
    if (ORGM614 && p && p.organizer329 && cur.organizer329) { const a = cur.organizer329, b = p.organizer329;   // 614：旧版设备整份存盈亏整理时，不再把别的设备删掉的那几笔盖回来（删除名单合并；改起点＝重新开始才整份换）
      if (a.from === b.from && a.fromId === b.fromId) { const ids = new Set((b.manual || []).map((x) => x.id)); p = { ...p, organizer329: { ...b, hidden: [...new Set([...(a.hidden || []).map(String), ...(b.hidden || []).map(String)])], manual: [...(b.manual || []), ...(a.manual || []).filter((x) => !ids.has(x.id))] } }; } }
    this.book.notes = { ...cur, ...p }; return { from: null }; }
  orgPatch(d) {   // 614（他说“改吧”）：盈亏整理每删一笔、每改一处单独同步——删除名单只加不减，哪台设备删的都算数，几台设备谁先谁后结果都一样
    const n = this.book.notes = { ...(this.book.notes || {}) }, o = { ...(n.organizer329 || {}) };
    if (d.hiddenAdd) o.hidden = [...new Set([...(o.hidden || []).map(String), ...d.hiddenAdd.map(String)])];
    if (d.manualAdd || d.manualDel) { const del = new Set(d.manualDel || []), m = (o.manual || []).filter((x) => !del.has(x.id)), ids = new Set(m.map((x) => x.id)); for (const x of d.manualAdd || []) if (!ids.has(x.id) && !del.has(x.id)) { m.push(x); ids.add(x.id); } o.manual = m; }
    for (const k of ['fixed', 'overrides', 'xsPref', 'roundModes']) if (d[k]) { const t = { ...(o[k] || {}) }; for (const [x, v] of Object.entries(d[k])) { if (v === null) delete t[x]; else t[x] = v; } o[k] = t; }
    if (d.order) o.order = d.order;
    n.organizer329 = o; return { from: null };
  }
  editEvent(id, patch) {
    const st = this.book.store, i = st.indexOf(id); if (i < 0) throw Error('找不到该口');
    { const r = st.raw(i); audit(this.book, '修改', `${r.k} ${money(BigInt(r.amt))} → ${patch.a || r.k} ${patch.b != null ? patch.b : money(BigInt(r.amt))}`); }
    if (patch.a) { if (!['B', 'P'].includes(patch.a)) throw Error('结果必须为B或P'); st.kind[i] = KIND[patch.a]; }
    if (patch.b != null) { const v = cents(patch.b); if (v < 0n) throw Error('下注金额不能小于0'); st.amt[i] = Number(v); }
    if (this.book.direction === 'U') { const sd = patch.side || (st.flag[i] & 2 ? 'P' : 'B'); st.flag[i] = (st.flag[i] & 5) | (KCH[st.kind[i]] === 'B' && sd === 'P' ? 2 : 0); }
    if (patch.bx != null && this.book.direction !== 'U') st.flag[i] = (st.flag[i] & 3) | (patch.bx ? 4 : 0);   // 568：改这口买哪边
    return { rebuild: true, from: i };
  }
  setTiers(current, history) { for (const v of [...current, ...history]) cents(v); this.book.tiers = { current: current.map(String), history: history.map(String) }; return { from: null }; }
  setCombo(c) {   // 240 注码组合：勾选项与增量资金（只改联动注码，不动账本数字）
    const inc = String(c.increment ?? '').trim(); if (inc && !posQ(inc)) throw Error('增量资金请填正数，或留空清零');
    const lk = String(c.lock ?? '').trim(); if (lk && !posQ(lk)) throw Error('锁利金额请填正数，或留空'); const sp = String(c.step ?? '').trim(); if (sp && !posQ(sp)) throw Error('递增金额请填正数，或留空'); const xa = String(c.xsAdd ?? '').trim(); if (xa && !posQ(xa)) throw Error('消数加码请填正数，或留空'); const ma = String(c.mcAdd ?? '').trim(); if (ma && !posQ(ma)) throw Error('每注盈利请填正数，或留空'); const wa = String(c.wjAdd ?? '').trim(); if (wa && !posQ(wa)) throw Error('胜进加码请填正数，或留空'); const sp2 = String(c.scStep ?? '').trim(); if (sp2 && !posQ(sp2)) throw Error('评分每分加减请填正数'); for (const [k, t] of [['nsA', '无信号第一注'], ['nsB', '无信号第二注'], ['nsC', '无信号第三注'], ['pxPat', '拍拍闲注码'], ['pxZzx', '庄转闲注码'], ['fxLo', '纠正最低'], ['fxHi', '纠正最高'], ['fxStep', '每级差']]) { const v = String(c[k] ?? '').trim(); if (v && !posQ(v)) throw Error(t + '请填正数，或留空'); }
    if (c.fxLo && c.fxHi && Number(c.fxLo) >= Number(c.fxHi)) throw Error('纠正最低要小于最高');
    { const cs = comboSettings({ checks: c.checks, dynIndex: c.dynIndex, dynRate: c.dynRate, lockOn: c.lockOn, lock: lk, stepOn: c.stepOn, step: sp, altOn: c.altOn, xsOn: c.xsOn, xsAdd: xa, xsTier: c.xsTier, xsMax: c.xsMax, mcOn: c.mcOn, mcAdd: ma, scOn: c.scOn, scStep: sp2 || '10', nsA: c.nsA, nsB: c.nsB, nsC: c.nsC, pxPat: c.pxPat, pxZzx: c.pxZzx, xqA: c.xqA, xqL: c.xqL, xqM: c.xqM, fxLo: c.fxLo, fxHi: c.fxHi, fxStep: c.fxStep, fxReset: c.fxReset, fxOn: c.fxOn, zhOn: c.zhOn, xsAlt: c.xsAlt, wjAdd: wa }); this.book.combo241 = { checks: cs.checks, increment: inc, dynIndex: cs.dynIndex, dynRate: cs.dynRate, lockOn: cs.lockOn, lock: cs.lock, stepOn: cs.stepOn, step: cs.step, altOn: cs.altOn, xsOn: cs.xsOn, xsAdd: cs.xsAdd, xsTier: cs.xsTier, xsMax: cs.xsMax, mcOn: cs.mcOn, mcAdd: cs.mcAdd, scOn: cs.scOn, scStep: cs.scStep, nsA: cs.nsA, nsB: cs.nsB, nsC: cs.nsC, pxPat: cs.pxPat, pxZzx: cs.pxZzx, xqA: cs.xqA, xqL: cs.xqL, xqM: cs.xqM, fxLo: cs.fxLo, fxHi: cs.fxHi, fxStep: cs.fxStep, fxReset: cs.fxReset, fxOn: cs.fxOn, zhOn: cs.zhOn, xsAlt: cs.xsAlt, wjAdd: cs.wjAdd }; } delete this.book.combo; return { rebuild: false, from: null };
  }
  setEntry(patch) {
    const e = { ...defaultEntrySettings(), ...(this.book.entry || {}) }, next = { ...e, ...patch, enabled: { ...e.enabled, ...(patch.enabled || {}) }, manual: { ...e.manual, ...(patch.manual || {}) }, graph: { ...e.graph, ...(patch.graph || {}) }, player: { ...(e.player || {}), ...(patch.player || {}) }, unified: patch.unified ? { ...patch.unified } : { ...(e.unified || {}) } };
    if (patch.stakes) { const v = patch.stakes.map((x) => String(x).trim()); if (v.length !== 3 || !v.some(Boolean)) throw Error('三珠路下注至少填写一档金额'); for (const x of v) if (x && !(decOk(x, true) > 0)) throw Error('每档金额须大于0'); next.stakes = v; }
    const rebuild = JSON.stringify(e.stakes) !== JSON.stringify(next.stakes); this.book.entry = next; return { rebuild, from: null };
  }
  // 结转和写历史作为一次共享操作执行。旧版无参数操作维持原语义。
  restartSmallRound(snapshot519 = null) {
    if (snapshot519) {
      const r = this.engine.smallRound519(), notes = this.book.notes;
      if (r.active && (r.hands > 0 || r.net !== 0n)) {
        const row = { ...snapshot519, start: r.start_count, end: this.engine.state.S,
          hands: r.hands, net: String(r.net), ledgerNet: String(r.ledgerNet) };
        notes.srHist = [...(notes.srHist || []), row];
        notes.srLast = row;
      }
      notes.srAdjustment519 = String(r.adjustment);
      if (r.previousTotal != null) notes.srPrevious519 = r.previousTotal;
      const result = this.restartSmallRound();
      this.book.notes.smallRound.cumulative = this.engine.smallRound519().cumulative_profit;
      return result;
    }
   // 小回合重启：从当前口起重新统计；累计盈利加上上一小回合的实际盈亏
    const e = this.engine, prev = e.smallRound(), st = this.book.store; let li = st.length - 1; while (li >= 0 && !st.isValid(li)) li--;
    const cumulative = (this.book.notes.smallRound?.cumulative || 0n) + (prev.active ? prev.net : 0n);
    const anchorId = li >= 0 ? st.id[li] : 0, s = e.state;
    const marker = { anchorId, anchorDelta: anchorId ? s.L + s.V : 0n, initial: funds(s, e.initial), cumulative, quickFrom: st.lastId(), count: s.S };
    this.book.notes = { ...this.book.notes, smallRound: marker };
    e.sr = { ...e.newWin(0), marker, start: s.S, initial: marker.initial, found: true, lost: false, quick: 0n, zero: 0, gained: 0n, lostAmt: 0n, stakeSum: 0n, stakeHands: 0 };
    return { from: null };
  }
  setSmallRoundInitial(yuan) { const m = this.book.notes.smallRound, r = this.engine.smallRound(); if (!m || !r.active) throw Error('小回合未启动，请先重启小回合'); m.initial = BigInt(m.initial) + cents(yuan) - r.initial; return { rebuild: true, from: null }; }   // 244：小回合启动真实账户资产可修改
  setSmallRoundStats(f) {   // 264：修改小回合数据：累计盈利、庄、闲、实际盈亏（其余跟着重算）
    const m = this.book.notes.smallRound, r = this.engine.smallRound(); if (!m || !r.active) throw Error('小回合未启动，请先重启小回合');
    if (f.link519) {
      const a = this.engine.smallRound519(), notes = this.book.notes;
      const total = f.cumulative == null || f.cumulative === '' ? null : cents(f.cumulative);
      const net = f.net == null || f.net === '' ? null : cents(f.net);
      this.setSmallRoundStats({ banker: f.banker, player: f.player });
      if (total !== null) {
        if (a.previousTotal != null) notes.srPrevious519 = a.previousTotal;
        notes.srAdjustment519 = String(a.adjustment + total - a.cumulative_profit);
        m.cumulative = total;
      }
      if (net !== null && net !== a.net) return this.setSmallRoundInitial(money(a.account_assets - net));
      return { from: null };
    }
    const adj = { ...(m.adj || {}) }, int = (v, name) => { const n = Number(String(v).trim()); if (!Number.isInteger(n) || n < 0) throw Error(name + '请填0或正整数'); return n; };
    if (f.cumulative !== undefined && String(f.cumulative).trim() !== '') m.cumulative = cents(f.cumulative);
    if (f.banker !== undefined && String(f.banker).trim() !== '') adj.b = Number(adj.b || 0) + int(f.banker, '庄') - r.banker;
    if (f.player !== undefined && String(f.player).trim() !== '') adj.p = Number(adj.p || 0) + int(f.player, '闲') - r.player;
    if (f.net !== undefined && String(f.net).trim() !== '') adj.net = String(BigInt(adj.net || 0) + cents(f.net) - r.net);
    m.adj = adj; return { from: null };
  }
  clearSmallRoundProfit() { const m = this.book.notes.smallRound; if (m) { m.cumulative = 0n; } return { from: null }; }
  setVirtualAssets(yuan) { const v = cents(yuan), cur = this.engine.view().virtual.combined_assets, off = BigInt(this.book.virtAssetOffset || 0); this.book.virtAssetOffset = String(off + v - cur); return { from: null }; }
  setFunds(yuan) { const d = cents(yuan) - this.engine.view().funds; if (d === 0n) return { from: null }; return this.cash(String(Number(d) / 100)); }   // 242：修改本回合账户资产＝记一笔差额存取款（例如补抽水），之后照常计算
  restoreEdits(f) { const b = this.book; if (f.peakFix !== undefined) b.peakFix = f.peakFix; if (f.virtAssetOffset !== undefined) b.virtAssetOffset = f.virtAssetOffset; if (f.histVirtOffset !== undefined) b.histVirtOffset = f.histVirtOffset; return { rebuild: true, from: null }; }   // 250：旧版本设备打包时丢了的“改过的数据”，新版本自动补回
  setHistVirtual(yuan) { const v = cents(yuan); if (v < 0n) throw Error('历史虚拟追加不能为负数'); const cur = this.engine.view().history.target, off = BigInt(this.book.histVirtOffset || 0); this.book.histVirtOffset = String(v - cur); void off; return { from: null }; }   // 251：历史虚拟追加可修改，之后的追加接着新的数往上加（只改显示，不改计算公式）
  setInitial(yuan) { this.book.initial = cents(yuan); return { rebuild: true, from: null }; }
  setAssetPeak(yuan) { const v = cents(yuan); if (v < 0n) throw Error('金额不能为负数'); this.book.peakFix = { n: this.engine.sum.current.money_number, value: String(v), anchor: this.book.store.lastId() }; return { rebuild: true, from: null }; }   // 237：校正本回合最大动用资产
  rebuild() { this.engine = new Engine(this.book); this.engine.catchUp(); }
  async rebuildAsync(onProgress) { this.engine = new Engine(this.book); await this.engine.catchUpAsync(onProgress); }
}

// ---------- 保存格式：账本信息（JSON）+ 每2500口一块的紧凑文字 ----------
export const enc = (v) => JSON.stringify(v, (k, x) => (typeof x === 'bigint' ? { $c: x.toString() } : x));
export const dec = (t) => JSON.parse(t, (k, x) => (x && typeof x === 'object' && '$c' in x && Object.keys(x).length === 1 ? BigInt(x.$c) : x));
export function metaOf(book) { const { store, ...rest } = book; return JSON.parse(enc({ ...rest, eventCount: store.length, batch: BATCH })); }
export function chunkCount(book) { return Math.ceil(book.store.length / BATCH); }
export function chunkText(book, i) { return book.store.encode(i * BATCH, Math.min(book.store.length, (i + 1) * BATCH)); }
export function bookFrom(meta, chunks) {
  const { eventCount, batch, ...rest } = dec(JSON.stringify(meta)); const store = new EventStore(Math.max(1024, eventCount || 0));
  for (const c of chunks) store.decodeAppend(c);
  if (!rest.entry) rest.entry = defaultEntrySettings();
  if (eventCount != null && store.length !== eventCount) throw Error('账本块数不完整，请稍后重试或用备份恢复');
  return { ...rest, store };
}
export function serialize(book) { const parts = []; for (let i = 0; i < chunkCount(book); i++) parts.push(chunkText(book, i)); return JSON.stringify({ format: 'zdz81858-mobile-2', meta: metaOf(book), chunks: parts }); }
// 读取备份：新格式，或第一版（events 数组）
export function deserialize(text) {
  const o = JSON.parse(text);
  if (o.format === 'zdz81858-mobile-2') return bookFrom(o.meta, o.chunks);
  return fromLegacy(dec(text));
}
export function fromLegacy(old) {   // 第一版手机网页（schema 1）的账本
  const store = new EventStore(Math.max(1024, (old.events || []).length));
  for (const e of old.events || []) {
    const t = e.at ? Math.floor(Date.parse(e.at) / 1000) || 0 : 0;
    if (e.a === 'B' || e.a === 'P') store.push({ id: e.id, k: e.a, amt: e.b ?? 0n, flag: e.c === 1, t });
    else store.push({ id: e.id, k: e.quick ? 'Q' : 'U', amt: e.u ?? 0n, t });
  }
  const { events, ...rest } = old; return { ...rest, schema: 2, store, notes: rest.notes || {}, entry: rest.entry || defaultEntrySettings(), _order: rest._order || 0 };
}
export function isFinanceOnlyAt(store, i) { return store.isValid(i) && store.amt[i] === 20; }

// ---------- 百家乐K线（移植自电脑版 stock_kline_engine.py）----------
// 庄 +1、闲 −1 作收盘价；0.2 记账口不出K线。只打闲按电脑版镜像：闲为向上。
export const MA_HOURS = [1, 3, 5, 20, 30, 60, 144, 200], HANDS_PER_HOUR = 110;
export const MA_PERIODS = MA_HOURS.map((h) => h * HANDS_PER_HOUR);
export function klineSymbols(book) {   // 0.2 只分摊平均数，不产生K线
  const st = book.store, flip = book.direction === 'P', out = [];
  for (let i = 0; i < st.length; i++) { if (!st.isValid(i) || st.amt[i] === 20) continue; const k = st.kind[i] === 1 ? 'B' : 'P'; out.push(flip ? (k === 'B' ? 'P' : 'B') : k); }
  return out;
}
export function kline(symbols) {
  const n = symbols.length, NaNv = NaN;
  const k = { count: n, symbols, closes: new Int32Array(n), highs: new Int32Array(n), lows: new Int32Array(n), ma: {},
    bbMid: new Float32Array(n), bbUp: new Float32Array(n), bbLow: new Float32Array(n), dif: new Float64Array(n), dea: new Float64Array(n), hist: new Float64Array(n),
    K: new Float64Array(n), D: new Float64Array(n), J: new Float64Array(n), rsi: new Float64Array(n), pb: new Float32Array(n), bdir: { 3: new Int8Array(n), 4: new Int8Array(n), 5: new Int8Array(n) } };
  const win = {}, sums = {}; for (const p of MA_PERIODS) { k.ma[p] = new Float64Array(n); win[p] = []; sums[p] = 0; }
  const boll = []; let bs = 0, bq = 0, e12 = null, e26 = null, dea = 0, kk = 50, dd = 50, g = 0, l = 0, ag = null, al = null, prev = 0;
  for (let i = 0; i < n; i++) {
    const close = prev + (symbols[i] === 'B' ? 1 : -1);
    k.closes[i] = close; k.highs[i] = Math.max(prev, close); k.lows[i] = Math.min(prev, close);
    for (const p of MA_PERIODS) { if (i >= p) sums[p] -= k.closes[i - p]; sums[p] += close; k.ma[p][i] = i + 1 >= p ? sums[p] / p : NaNv; }
    if (i >= 20) { const o = k.closes[i - 20]; bs -= o; bq -= o * o; }
    bs += close; bq += close * close;
    if (i >= 19) { const m = bs / 20, sg = Math.sqrt(Math.max(0, bq / 20 - m * m)); k.bbMid[i] = m; k.bbUp[i] = m + 2 * sg; k.bbLow[i] = m - 2 * sg; }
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
  klineExtras(k);
  return k;
}
export function klineRange(k, a, b) {
  const first = Math.min(a, b), last = Math.max(a, b); const hands = last - first + 1;
  const difference = k.closes[last] - (first ? k.closes[first - 1] : 0); const banker = (hands + difference) / 2;
  return { start: first + 1, end: last + 1, hands, banker, player: hands - banker, difference };
}

// ---------- 买点（电脑版215，206规则：三珠路买庄、打不同、二加一、拍拍连、闲转庄、赌场图形、单闲买庄）----------
// 只打闲：买点引擎读镜像路单（庄↔闲），文字再把庄/闲对调，与电脑版P215相同。0.2 不进买点。
export const FOUR_NAMES = ['三珠路', '单跳', '打不同', '二加一'], GRAPH_NAMES = ['拍拍连', '单拍连', '闲转庄'];
export const EIGHT_NAMES = [...FOUR_NAMES, ...GRAPH_NAMES, '全盘三珠路'];
export const ALL_COVER = '全覆盖买点';
const SINGLE_NAME = '单闲买庄', CASINO_NAME = '赌场图形', BEAD_LABEL = '三珠路买庄';
const REMOVED_206 = new Set(['单跳', '单拍连', '全盘三珠路']), FIXED_206 = new Set(['BBP', 'BPB', 'BPP', 'PBP', 'PPB', 'PPP']);
export const CASINO_PATTERNS = { B: ['PBP', 'BBPP', 'PBBBP', 'PBBPBBBB', 'PBPBBPBB'], P: ['BPB', 'PPBB', 'BPPPB', 'PPPPPBBB', 'PBPPPBBB'] };
export const SRC_CODE = (name) => (name == null ? 0 : name === '' ? 1 : EIGHT_NAMES.indexOf(name) + 2);
export const SRC_NAME = (code) => (code === 0 ? null : code === 1 ? '' : EIGHT_NAMES[code - 2]);
export function defaultEntrySettings() {
  const manual = {}; for (const k of [...EIGHT_NAMES, ...Object.entries(CASINO_PATTERNS).flatMap(([s, ps]) => ps.map((p) => s + ':' + p)), '突破打单跳', '两庄打闲', '布林线买点', SINGLE_NAME]) manual[k] = '';
  const enabled = {}; for (const k of [...EIGHT_NAMES, '突破打单跳', '两庄打闲']) enabled[k] = true; enabled['布林线买点'] = false; enabled[SINGLE_NAME] = true; enabled[ALL_COVER] = true;
  return { stakes: ['10', '20', '40'], enabled, manual, graph: { 拍拍连: '', 单拍连: '', 闲转庄: '' }, casinoAmount: '', casinoEnabled: true, progression: '' };
}
const decOk = (raw, positive) => { const s = String(raw ?? '').trim(); if (!/^\d+(\.\d+)?$|^\d*\.\d+$/.test(s)) return null; const v = Number(s); return positive ? (v > 0 ? v : null) : v; };

class PatternModels {   // pattern_entry_121.PatternModelTracker
  constructor() { Object.assign(this, { symbol: null, length: 0, pat_multi: 0, pat_armed: false, ppr: 0, ppready: false, ppactive: false, player_phase: 0, player_armed: false, player_overlap: false, single_phase: 0, single_armed: false, single_overlap: false, xmulti: 0, xarmed: false, xon: false, xlast: 0, uref: null, uk: 0, puref: null, puk: 0, bk: 0, bact: false, bsingle: false, pk: 0, pact: false, psingle: false }); }
  _close(symbol, length) {
    if (symbol === 'B') {
      if (length === 1) this.uk++; else { this.uref = this.uk; this.uk = 0; }   // 371：上一列单庄数
      if (length === 1) { this.bsingle = !!(this.bact || this.bsingle); this.bact = false; this.bk = 0; } else { this.bk++; if (!this.bact && length >= 3 && (this.bk >= 2 || this.bsingle)) this.bact = true; this.bsingle = false; }   // 403：隔几个单庄都能重新进入   // 372：拍拍庄（同闲拍拍连）；386：单颗断开后一组≥3颗重新进入，只限前面真的成过拍拍庄、刚被单颗断开；没成过的，要连两组≥2颗才算
      if (this.single_phase === 0 && length === 1) { this.single_phase = 1; this.single_overlap = false; }
      else if (this.single_phase === 1 && length >= 2) { this.single_phase = 2; this.single_overlap = false; }
      else if (this.single_phase === 2 && length === 1) { this.single_armed = true; this.single_phase = 1; this.single_overlap = true; }
      else if (this.single_phase === 1 && length === 1 && this.single_overlap) { this.single_overlap = false; }
      else { this.single_armed = false; this.single_phase = length === 1 ? 1 : 0; this.single_overlap = false; }
      if (length >= 2) this.pat_multi++; else { this.pat_armed = this.pat_multi >= 2; this.pat_multi = 0; }
    } else {
      if (length === 1) this.puk++; else { this.puref = this.puk; this.puk = 0; }   // 371：上一列单闲数
      // 372：闲拍拍连——连两组闲≥2颗、最后一组≥3颗＝成形（第一买点）；单闲断后再出一组≥3颗闲＝第二买点；成形后不出单闲，每组闲不管几颗都买；出单闲结束
      if (length === 1) { this.psingle = !!(this.pact || this.psingle); this.pact = false; this.pk = 0; }   // 386：同拍拍庄
       else { this.pk++; if (!this.pact && length >= 3 && (this.pk >= 2 || this.psingle)) this.pact = true; this.psingle = false; }
      this.xlast = length;   // 367：记住上一组闲的颗数（闲拍拍连买点要求上一组闲≥3颗）
      if (length >= 2) this.xmulti++; else { this.xarmed = this.xmulti >= 2; this.xmulti = 0; this.xon = false; }   // 318：闲拍拍连＝拍拍庄镜像（单闲后出庄＝旧模型结束、组合断了）
      if (this.ppactive) { if (length === 1) { this.ppactive = false; this.ppready = false; this.ppr = 0; } }
      else if (this.ppready) { if (length >= 2) this.ppactive = true; }
      else if (length >= 2) this.ppr = Math.min(2, this.ppr + 1);
      else { this.ppready = this.ppr === 2; this.ppr = 0; }
      const single = length === 1;
      if (this.player_phase === 0 && single) { this.player_phase = 1; this.player_overlap = false; }
      else if (this.player_phase === 1 && !single) { this.player_phase = 2; this.player_overlap = false; }
      else if (this.player_phase === 2 && single) { this.player_armed = true; this.player_phase = 1; this.player_overlap = true; }
      else if (this.player_phase === 1 && single && this.player_overlap) { this.player_overlap = false; }
      else { this.player_armed = false; this.player_phase = single ? 1 : 0; this.player_overlap = false; }
    }
  }
  consume(symbol) { if (this.symbol === symbol) this.length++; else { if (this.symbol !== null) this._close(this.symbol, this.length); this.symbol = symbol; this.length = 1; } if (this.xpat()) this.xon = true; }
  pUnit(k) { return this.symbol === 'P' && this.puref === k && this.puk === 0; }   // 371：闲方上一列单闲数＝k，这一列还没出单闲
  xpatOn() { return this.symbol === 'P' && (this.pact || this.pk >= 2); }   // 372：闲拍拍连显示（没成买点＝红字名字）
  xpat() { return this.xpatOn() && this.length === 1; }
  xpat_buy() { return this.symbol === 'P' && this.length === 1 && this.pact && this.xlast >= 3; }   // 508：上一组闲三颗以上才买闲，两颗不提示   // 372：成形后每组闲出第一颗都买闲
  unitModel() { return this.symbol === 'B' && this.length === 1 && this.uref !== null && this.uref <= 2 && this.uk === this.uref ? this.uref : -1; }   // 371：照抄紧挨的上一列——单庄数 0 拍拍连 / 1 打不同 / 2 二加一
  pat() { return this.symbol === 'B' && this.length === 1 && this.bact; }   // 372：拍拍庄两个买点，同闲拍拍连
  single_pat() { return this.single_armed && this.single_phase === 2 && this.symbol === 'B' && this.length === 1; }
  player_turn() { return this.pUnit(1) && this.length === 1; }
  player_pat() { return this.xpat_buy(); }
}

// 电脑版 boll_entry_161：庄闲各三条布林线买点（20口，±2倍标准差），只读已出的牌
class BollSide {
  constructor() { this.prev = null; this.prev_low = false; this.outer_armed = this.opposite_seen = this.mid_armed = false; }
  consume(same, d, sd) {
    const lo = d <= -2 * sd + 1e-10, hi = d >= 2 * sd - 1e-10;
    const lower = same && (lo || this.prev_low), second = this.outer_armed && this.opposite_seen && same, upper = (hi && same) || second;
    if (second) this.outer_armed = this.opposite_seen = false;
    if (hi && !this.outer_armed) { this.outer_armed = true; this.opposite_seen = false; }
    if (this.outer_armed && !same) this.opposite_seen = true;
    const crossDown = this.prev !== null && this.prev > 0 && d <= 0, crossUp = this.prev !== null && this.prev < 0 && d >= 0;
    if (crossDown) this.mid_armed = true;
    const middle = same && (crossUp || this.mid_armed); if (middle) this.mid_armed = false;
    this.prev = d; this.prev_low = lo; return [upper, middle, lower];
  }
}
class BollEntry {
  constructor() { this.window = []; this.close = 0; this.banker = new BollSide(); this.player = new BollSide(); this.signal = null; }
  consume(symbol) {
    this.close += symbol === 'B' ? 1 : -1; this.window.push(this.close); if (this.window.length > 20) this.window.shift();
    this.signal = null; if (this.window.length < 20) return null;
    let sum = 0, sq = 0; for (const x of this.window) { sum += x; sq += x * x; }
    const mid = sum / 20, sd = Math.sqrt(Math.max(0, sq / 20 - mid * mid)), d = this.close - mid;
    for (const [side, tr, delta, names] of [['B', this.banker, d, ['上轨', '中轨', '下轨']], ['P', this.player, -d, ['下轨', '中轨', '上轨']]]) {
      const flags = tr.consume(symbol === side, delta, sd);
      if (flags.some(Boolean)) this.signal = [side, names.filter((_, i) => flags[i])];
    }
    return this.signal;
  }
}
// 电脑版 player_entry_188：三穿八买闲、庄闲强弱买闲
function playerBuySignals(road) {
  if (!road.endsWith('P')) return [];
  const above = (r) => [...r.slice(-3)].filter((c) => c === 'P').length * 8 > [...r.slice(-8)].filter((c) => c === 'P').length * 3;
  const strong = (r) => typeof XQ557 !== 'undefined' && XQ557 ? r.length >= 20 && [...r.slice(-12)].filter((c) => c === 'P').length >= 7 && [...r.slice(-6)].filter((c) => c === 'P').length >= 4 : r.length >= 20 && [...r.slice(-20)].filter((c) => c === 'P').length >= 11 && [...r.slice(-10)].filter((c) => c === 'P').length >= 6;   // 557：庄闲强弱买闲跟新闲强（6口4闲＋12口7闲）
  const prev = road.slice(0, -1), out = [];
  if (prev.length >= 8 && above(road) && !above(prev)) out.push('三穿八买闲');
  if (strong(road) && !strong(prev)) out.push('庄闲强弱买闲');
  return out;
}

// ---------- 400：81858庄闲综合图形模型（2026-12-10《综合升级完整版编程说明》）----------
// 逐口扫描：每记一口庄或闲（和局、0.2 不进），立即重扫全部模型，给出“下一口”的买点。只用已经出的牌。
// 单庄/单闲要等反方向的牌出来才算确认；多庄/多闲＝连续两颗以上。所有参照都只看紧挨着的上一组，中间换了走法就不算。
export const COMBO_CASINO_B = ['闲庄闲', '庄庄闲闲', '闲庄庄庄闲', '闲庄庄闲庄庄庄庄', '闲庄闲庄庄闲庄庄'], COMBO_CASINO_P = ['庄闲庄', '闲闲庄庄', '庄闲闲闲庄', '闲闲闲闲闲庄庄庄', '闲庄闲闲闲庄庄庄'];
export const PP720 = true;   // 720：改 false 回到719
export class ComboTracker {
  constructor() { this.groups = []; this.open = null; this.close = 0; this.win = []; this.count = 0; this.kinds = []; this.tail = ''; this.groupSig = false; }
  consume(sym) {   // sym：'B' 本方（只打庄＝庄）/ 'P' 对方
    const before = this.signals(!!this.playerOn); const kb = this.kindBase || 0; this.kinds[this.count - kb] = before.formal.length ? 'formal' : before.nosig ? 'nosig' : ''; this.names = this.names || []; this.names[this.count - kb] = before.formal.map((x) => x.name + '|' + x.side).concat(before.zzx ? ['庄转闲|B'] : []).join(',');   /* 508：庄转闲记成买庄，给买点成绩单用 */   /* 420：名字|方向，给买点成绩单用 */   // 412：记下每口当时的正式买点名字
    if (this.kinds.length > 4000) { const drop = this.kinds.length - 2000; this.kinds = this.kinds.slice(drop); this.names = (this.names || []).slice(drop); this.kindBase = (this.kindBase || 0) + drop; }   // 499：原来按绝对口数存、又按相对位置读，过4000口后买点记录全变空；改成存相对位置，删掉多少就把起点挪多少
    { const b0 = this.boll(); this.prevOS = !!(b0 && b0.close <= b0.low + 1e-9) && !!this.open && this.open.s === 'P'; }   // 436：上一口（闲）收盘时是不是在布林线下轨超卖
    if (this.open && this.open.s === sym) this.open.L++;
    else { if (this.open) { this.groups.push(this.open); if (this.groups.length > 60) this.groups.shift(); } this.open = { s: sym, L: 1 }; this.groupSig = false; }
    if (before.formal.some((x) => x.side === 'B') && sym === 'B') this.groupSig = true;   // 这一组庄里正式买点已经出过（成功后由使用者手动跟进，不再提示无信号）
    this.close += sym === 'B' ? 1 : -1; this.win.push(this.close); if (this.win.length > 20) this.win.shift();
    this.tail = (this.tail + sym).slice(-8); this.count++;
  }
  // 508：庄强闲短路（小碎步）——最近走完的6组：庄每组2～4颗、闲每组1～2颗，正在走的这组没超出（庄≤4、闲≤2），而且86版主强弱（双六）是庄强。只用来语音提示，不进任何计算
  smallStep() { const st = this.strength, o = this.open; if (!st || st.count < 20 || st.double_signal !== 1 || !o || (o.s === 'B' ? o.L > 4 : o.L > 2)) return false;
    const g = this.groups.slice(-6); return g.length === 6 && g.every((x) => (x.s === 'B' ? x.L >= 2 && x.L <= 4 : x.L <= 2)); }
  kindAt(i) { const b = this.kindBase || 0; return i - b >= 0 ? this.kinds[i - b] || '' : ''; }
  // 413：交替行情——把已经走完的庄组按“列”分（一列＝几个单庄＋一组多庄），列的类型＝前面单庄个数：0 拍拍庄、1 单多、2 二加一、3以上 单跳；
  // 最近四列是 A、B、A、B 两种轮着来，而且其中一种是拍拍庄 → 交替行情，下一列大概率轮到 A
  alt() { const G = this.closed('B').slice().reverse(), cols = []; let n = 0; for (const L of G) { if (L === 1) n++; else { cols.push(n); n = 0; } }
    if (cols.length < 4) return { on: false }; const [a, b, c, d] = cols.slice(-4), nm = (x) => (x === 0 ? '拍拍庄' : x === 1 ? '单多' : x === 2 ? '二加一' : '单跳');
    return a === c && b === d && a !== b && (a === 0 || b === 0) ? { on: true, a: nm(c), b: nm(d), next: nm(c) } : { on: false }; }
  nameAt(i) { const b = this.kindBase || 0; return i - b >= 0 && this.names ? this.names[i - b] || '' : ''; }
  closed(sym) { const out = []; for (let i = this.groups.length - 1; i >= 0 && out.length < 20; i--) if (this.groups[i].s === sym) out.push(this.groups[i].L); return out; }   // 已确认的组，从新到旧
  boll() { if (this.win.length < 20) return null; let sum = 0, sq = 0; for (const x of this.win) { sum += x; sq += x * x; } const mid = sum / 20, sd = Math.sqrt(Math.max(0, sq / 20 - mid * mid)); return { up: mid + 2 * sd, low: mid - 2 * sd, close: this.close }; }
  // playerOn：买闲总开关（只管拍拍闲和赌场买闲方向；突破打单跳、庄转闲照样提示）
  signals(playerOn = false) {
    const o = this.open, out = [], add = (name, side) => { if (!out.some((x) => x.name === name)) out.push({ name, side }); }; let zz = false;   // 508：庄转闲
    if (!o) return { formal: [], nosig: false, zzx: false };
    const B = this.closed('B'), P = this.closed('P'), one = (x) => x === 1, multi = (x) => x >= 2;
    const reIn = (G) => { if (!multi(G[0])) return false; let k = 1; while (one(G[k])) k++; return k > 1 && multi(G[k]) && multi(G[k + 1]); };   // 403：拍拍庄/拍拍闲成过以后，中间不管隔几个单颗，再来一组多颗就重新进入
    if (o.s === 'B' && o.L === 1) {
      const colEnd = (x) => x === undefined || multi(x);   // 401：一列＝几个单庄＋一组多庄；参照只认紧挨的上一列，上一列前面必须是另一列的多庄（或者路单开头）
      if (one(B[0]) && multi(B[1]) && one(B[2]) && colEnd(B[3])) add('打不同', 'B');    // 庄六式① 上一列＝单庄＋多庄（参照），这一列出了单庄，多庄组第一颗 → 买第二颗
      if (one(B[0]) && one(B[1]) && multi(B[2]) && one(B[3]) && one(B[4]) && colEnd(B[5])) add('二加一', 'B');   // 庄六式② 401：上一列＝单庄、单庄、多庄（参照），这一列又两个单庄，第三组第一颗 → 买第二颗
      if (multi(B[0]) && multi(B[1])) add('拍拍庄', 'B');                               // 庄六式③ 第一买点：连续两组以上多庄
      if (reIn(B)) add('拍拍庄', 'B');   // 庄六式③ 第二买点：连续多庄被单庄打断后，紧跟一组新多庄
      if (one(B[0]) && one(B[1]) && one(B[2])) add('二加一突破打单跳', 'P');            // 买闲① 连续三个单庄确认，第四组第一颗 → 买闲
      if (multi(B[0]) && one(B[1]) && multi(B[2]) && one(B[3]) && !(typeof ZXOFF603 !== 'undefined' && ZXOFF603)) zz = true;   // 603：庄转闲关掉     // 买闲② 单庄、多庄、单庄（共用中间单庄）再重复 → 最后一组第一颗（508：不再买闲，改成打庄，注码跟无信号买庄一样，不进正式买点）
    }
    if (o.s === 'B' && o.L === 2 && one(B[0]) && one(B[1]) && one(B[2])) add('单跳转连庄', 'B');   // 庄六式⑥ 单跳被两颗连庄打破 → 买第三颗
    if (o.s === 'P' && o.L === 1) {
      if (multi(P[0]) && one(P[1]) && multi(P[2]) && one(P[3])) add('闲转庄', 'B');     // 庄六式④ 庄转闲的镜像
      if (multi(B[0]) && one(P[0]) && multi(B[1])) add('单闲买庄', 'B');                // 第四章：多庄、单闲、多庄成立后，多庄结束出第一颗闲
      if (P[0] >= 3 && multi(P[1])) add('拍拍闲', 'P');   // 508：上一组闲要有三颗以上才提示（两颗不提示）                               // 买闲③ 拍拍庄镜像，第一买点（401：不受买闲总开关限制）
      if (P[0] >= 3 && reIn(P)) add('拍拍闲', 'P');   // 买闲③ 第二买点（508：上一组闲要有三颗以上）
    }
    if (o.s === 'P' && o.L === 2 && ((typeof LX605 !== 'undefined' && LX605) ? B[0] === 2 : multi(B[0]))) add('两闲买庄', 'B');   // 605：前面正好两个庄                 // 庄六式⑤ 多庄后连续两颗闲，第二颗闲出现时
    if (o.s === 'B' && o.L === 2 && ((typeof LX605 !== 'undefined' && LX605) ? P[0] === 2 : multi(P[0]))) add('两庄买闲', 'P');   // 605：前面正好两个闲                 // 401：两闲买庄的镜像——多闲后连续两颗庄，第二颗庄出现时买闲（第三颗庄就退出）
    const t = this.tail.replaceAll('B', '庄').replaceAll('P', '闲');
    COMBO_CASINO_B.forEach((p, i) => { if (i !== 1 && typeof CS592 !== 'undefined' && CS592) return; if (i === 1 && (typeof LX605 !== 'undefined' && LX605)) return; if (t.endsWith(p) && !(i === 1 && out.some((x) => x.name === '两闲买庄'))) add('赌场第' + '一二三四五'[i] + '式（' + p + '）', 'B'); });   // 庄庄闲闲与两闲买庄重叠时只算两闲买庄
    if (playerOn && !(typeof NOCP583 !== 'undefined' && NOCP583)) COMBO_CASINO_P.forEach((p, i) => { if (t.endsWith(p) && !(i === 1 && out.some((x) => x.name === '两庄买闲'))) add('赌场买闲第' + '一二三四五'[i] + '式（' + p + '）', 'P'); });   // 闲闲庄庄与两庄买闲重叠时只算两庄买闲
    const bb = this.boll();
    if (bb && o.s === 'B' && o.L === 1 && this.groups.length && bb.close > bb.up + 1e-9) add('布林线上轨突破', 'B');   // 第五章：闲后第一颗庄强势突破上轨，只管下一口
    if (o.s === 'B' && o.L === 1 && this.prevOS) { const s5 = this.strength, d5 = s5 && s5.count >= 20 ? s5.double_signal : 0; add('下轨超卖', d5 === 1 ? 'B' : 'P'); }   // 509：跟双六强弱走——庄强买庄（注码照打庄，跟508以前一样），闲强／不明买闲（打闲那套）   // 508：改成买闲（原来叫布林线超跌反弹、买庄），注码用打闲那套   // 436：超卖时先等；出庄那一口的上一口闲还在下轨超卖 → 出庄这一口提示，下一口买庄（超卖先消失就作废）
    let formal = out;
    if (o.s === 'P' && o.L >= 3) formal = formal.filter((x) => x.side !== 'B');      // 第六章①：连续三颗闲以后屏蔽第四口买庄
    { const hasB = zz || formal.some((x) => x.side === 'B'), hasP = formal.some((x) => x.side === 'P'), st = this.strength, d = st && st.count >= 20 ? st.double_signal : 0;   // 508：庄闲同时出现 → 跟86版主强弱（双六）走：庄强只留买庄，闲强只留买闲；方向不明照原来
      const pb = formal.some((x) => x.side === 'B' && x.name === '拍拍庄'), pp = formal.some((x) => x.side === 'P' && x.name === '拍拍闲');   // 720（他电话里定的）：庄闲两边都有买点，有拍拍庄（拍拍闲）先听拍拍，不管庄强闲强；没有拍拍才看庄强闲强
      const k = PP720 && d !== 0 && pb !== pp ? (pb ? 1 : -1) : d;
      if (hasB && hasP && k === 1) formal = formal.filter((x) => x.side === 'B'); else if (hasB && hasP && k === -1) { formal = formal.filter((x) => x.side === 'P'); zz = false; } }
    const nosig = o.s === 'B' && !formal.length && !this.groupSig;                 // 无信号买庄：出庄、没有正式买点、这一组庄里正式买点没出过
    return { formal, nosig, zzx: zz };   // 508：zzx＝庄转闲成立（提示“庄转闲”、下庄；没有别的买庄买点时按无信号买庄下注）
  }
}

export class EntryTracker {   // four_entry_120.FourEntryTracker，只保留206规则用到的部分
  constructor(stakes = ['10', '20', '40']) {
    this.active_stakes = stakes.filter((v) => String(v).trim() !== '');
    this.runs = []; this.different_chain = 0; this.different_ready = false;
    this.tp_single = 0; this.tp_ref = false; this.tp_multi = false;
    this.pm = new PatternModels(); this.count = 0; this.tier = 0; this.tail8 = ''; this.page = '';
    this.single_count = 0; this.double_ready = false; this.boll = new BollEntry(); this.ptail = '';   // 221：突破打单跳、两庄打闲、布林线、闲方指标
  }
  zzx() {   // 397：庄转闲——紧挨着的单庄、多庄、单庄、多庄（中间都隔着闲，中间换了别的走法就不算），刚出新的一个庄 → 下一口买闲（押这个庄是单庄）
    if (typeof ZXOFF603 !== 'undefined' && ZXOFF603) return false;   // 603：庄转闲关掉
    const pg = this.page; if (!pg.endsWith('PB')) return false;
    const g = []; let i = pg.length - 2;
    while (i >= 0 && g.length < 4) { if (pg[i] === 'B') { let L = 0; while (i >= 0 && pg[i] === 'B') { L++; i--; } g.push(L); } else i--; }
    return g.length === 4 && i >= 0 && g[0] >= 2 && g[1] === 1 && g[2] >= 2 && g[3] === 1;   // g 从新到旧：多、单、多、单；最旧的单庄前面必须看得到闲
  }
  state() {   // = entry_rules_206.banker_state(FourEntryTracker.preview())
    const runs = this.runs, last = runs[runs.length - 1], tail = this.tail8, blocked = tail.endsWith('PPP');
    const models = [];
    if (this.count && this.count % 3 === 0 && FIXED_206.has(tail.slice(-3))) models.push('三珠路');
    if (last && last[0] === 'B' && last[1] === 1) { const u = this.pm.unitModel(); if (u === 1) models.push('打不同'); if (u === 2) models.push('二加一'); }
    const graph = []; if (this.pm.pat()) graph.push('拍拍连'); if (this.pm.player_turn()) graph.push('闲转庄');
    const t8 = tail.slice(-8), casino = blocked ? [] : CASINO_PATTERNS.B.filter((p) => t8.endsWith(p)).map((p) => ['B', p]);
    const stake = this.active_stakes[this.tier];
    return { count: this.count, models: blocked ? [] : models, graph_models: blocked ? [] : graph, casino_rolling_matches: casino, casino_rolling_tail: tail,
      active: !blocked && models.length > 0, stake, tier_index: this.tier, full_board_pattern: '',
      // 221：电脑版 FourEntryTracker.preview 里买闲与布林线用到的原始字段
      reverse_single_signal: this.single_count >= 4 && !!last && last[0] === 'B' && last[1] === 1,
      reverse_double_signal: this.double_ready && !!last && last[0] === 'B' && last[1] === 2,
      casino_all: ['B', 'P'].flatMap((sd) => CASINO_PATTERNS[sd].filter((p) => t8.endsWith(p)).map((p) => [sd, p])),
      boll_entry_161: this.boll.signal, player_pat_signal: this.pm.player_pat(), xpat_on: this.pm.xpatOn(), xpat_buy: this.pm.xpat_buy(), player_indicator_signals: playerBuySignals(this.ptail), zzx_signal: this.zzx() };
  }
  consume(outcome, actualStake, source) {   // source: null=旧记录（不知来源）
    const pending = this.state();
    if (pending.models.length) {
      const amount = decOk(actualStake, false);
      const fourSelected = source == null || pending.models.includes(source);
      if (amount !== null && amount > 0 && fourSelected) {
        if (outcome === 'B') { if (this.tier === this.active_stakes.length - 1) this.tier = 0; else this.tier++; } else this.tier = 0;
      }
    }
    const runs = this.runs, last = runs[runs.length - 1];
    const lastSide = last ? last[0] : null, lastSize = last ? last[1] : 0;
    if (outcome === 'B') { if (lastSide !== 'B') this.single_count++; else { this.single_count = 0; if (lastSize >= 2) this.double_ready = false; } }
    else if (lastSide === 'B' && lastSize === 2) this.double_ready = true;
    this.boll.consume(outcome); this.ptail = (this.ptail + outcome).slice(-21);
    this.pm.consume(outcome); this.count++;
    this.tail8 = (this.tail8 + outcome).slice(-8);
    this.page = (this.page + outcome); if (this.page.length > 600) this.page = this.page.slice(-300);
    if (last && last[0] === outcome) last[1]++;
    else {
      if (last && last[0] === 'B') {
        const length = last[1];
        if (length === 1) { this.tp_single = Math.min(3, this.tp_single + 1); this.tp_multi = false; }
        else { if (!this.tp_multi) this.tp_ref = this.tp_single >= 2; this.tp_single = 0; this.tp_multi = true; }
        if (length === 1) { this.different_ready = this.different_chain === 2; this.different_chain = 1; }
        else { this.different_ready = false; if (this.different_chain) this.different_chain = 2; }
      }
      runs.push([outcome, 1]); if (runs.length > 12) runs.shift();
    }
  }
  roadSymbols() {   // 三珠路最新一页（90组）的符号，单闲买庄用
    const total = this.count, first = Math.max(0, Math.floor((total + 2) / 3) - 90), n = total - first * 3;
    return this.page.slice(Math.max(0, this.page.length - n));
  }
}

const bankerOffer = (q, tail, progression) => {
  if (!q || q.direction !== 'B') return q; if (tail.endsWith('PPP')) return null;
  if (progression && tail.endsWith('BB') && !tail.endsWith('BBB')) return { ...q, amount: progression, automatic_progression: true };
  return q;
};
// 电脑版 SixModelUI._sync_original_bet + refresh_dual_caption（206规则、买闲总开关关闭、不用比例联动）
export function entryAdvice(st, road, S) {
  const en = (n) => S.enabled[n] !== false, manual = S.manual, graph = S.graph;
  const mval = (k) => manual[k] || '';
  // ratio_proposal → configured_proposal
  let selected = null;
  if (st.graph_models.includes('拍拍连') && en('拍拍连')) { const raw = mval('拍拍连') || graph['拍拍连'] || ''; selected = { name: '拍拍连', amount: raw, direction: 'B', count: 1, pat_priority: true, manual_stake: raw !== '' }; }
  else {
    const models = st.models.filter(en), graphs = st.graph_models.filter(en);
    let old = null; const props = [];
    const four = st.active ? models : [];
    if (four.length) { const a = decOk(st.stake, true); if (a !== null) for (const n of FOUR_NAMES) if (four.includes(n)) props.push([n, String(st.stake), a]); }
    for (const n of GRAPH_NAMES) if (graphs.includes(n)) { const a = decOk(graph[n], true); if (a !== null) props.push([n, String(graph[n]).trim(), a]); }
    if (props.length) { let w = props[0]; for (const p of props) if (p[2] > w[2]) w = p; old = { name: w[0], amount: w[1] }; }
    if (EIGHT_NAMES.some((n) => mval(n) !== '')) {
      let best = null;
      for (const n of EIGHT_NAMES) { if (!en(n)) continue;
        const active = FOUR_NAMES.includes(n) ? st.active && st.models.includes(n) : GRAPH_NAMES.includes(n) ? st.graph_models.includes(n) : false; if (!active) continue;
        const ex = mval(n), raw = ex !== '' ? ex : FOUR_NAMES.includes(n) ? (st.stake ?? '') : GRAPH_NAMES.includes(n) ? (graph[n] || '') : '20';
        const v = decOk(raw, false); if (v !== null && (v > 0 || (v === 0 && ex !== '')) && (!best || v > best[0])) best = [v, n, String(raw)]; }
      old = best ? { name: best[1], amount: best[2] } : null;
    }
    const active = new Set(); if (st.active) for (const n of st.models) if (FOUR_NAMES.includes(n) && en(n)) active.add(n);
    for (const n of st.graph_models) if (GRAPH_NAMES.includes(n) && en(n)) active.add(n);
    const side = S.casinoEnabled && st.casino_rolling_matches.length ? 'B' : '';
    if (side) active.add(CASINO_NAME);
    let ordinary = null;
    if (active.has('拍拍连')) ordinary = { name: '拍拍连', amount: graph['拍拍连'] || '', direction: 'B' };
    else if (active.has(CASINO_NAME)) ordinary = { name: CASINO_NAME, amount: S.casinoAmount, direction: side };
    else if (old) ordinary = { ...old, direction: 'B' };
    if (ordinary) { ordinary.count = active.size;
      const explicit = { ...graph }; for (const [k, v] of Object.entries(manual)) if (v !== '') explicit[k] = v;
      let key = ordinary.name, label = key, ok = true;
      if (key === CASINO_NAME) { const i = CASINO_PATTERNS.B.findIndex((p) => st.casino_rolling_matches.some((m) => m[1] === p)); if (i < 0) ok = false; else { key = 'B:' + CASINO_PATTERNS.B[i]; label = '庄图形' + (i + 1); } }
      const amt = ok ? explicit[key] || '' : '';
      selected = amt === '' ? ordinary : { ...ordinary, name: label, amount: amt, entry_amount_override: true, manual_stake: true, stake_key: key };
      if (selected.name === CASINO_NAME && S.casinoAmount) selected = { ...selected, manual_stake: true, stake_key: CASINO_NAME };
    }
  }
  const tail = st.casino_rolling_tail.slice(-3);
  let single = en(SINGLE_NAME) && /BPB{2,}P$/.test(road);
  if (single) selected = { name: SINGLE_NAME, direction: 'B', count: 1 + (selected?.count || 0), amount: mval(SINGLE_NAME), entry_amount_override: true, manual_stake: !!mval(SINGLE_NAME) };
  selected = bankerOffer(selected, tail, S.progression);
  if (tail.endsWith('PPP')) single = false;
  const quotes = [];
  if (!tail.endsWith('PPP')) {
    const append = (name, explicit, fallback = '') => quotes.push(bankerOffer({ direction: 'B', name, amount: explicit || fallback, manual_stake: !!explicit }, tail, S.progression));
    for (const n of st.models) if (en(n)) append(n === '三珠路' ? BEAD_LABEL : n, mval(n), st.stake ?? '');
    for (const n of st.graph_models) if (en(n)) append(n, mval(n) || graph[n] || '');
    if (S.casinoEnabled) CASINO_PATTERNS.B.forEach((p, i) => { if (st.casino_rolling_matches.some((m) => m[1] === p)) append(`赌场图形第${'一二三四五'[i]}式（${[...p].map((c) => (c === 'B' ? '庄' : '闲')).join('')}）`, mval('B:' + p) || S.casinoAmount); });
    if (single) append(SINGLE_NAME, mval(SINGLE_NAME));
  }
  const caption = quotes.map((q) => q.name + ' ' + (q.amount || '未设注码') + (q.automatic_progression ? '（自动胜进）' : '')).join(' / ');
  const inputAmount = (c) => { if (!c) return ''; const raw = String(c.amount || '').trim(); return decOk(raw, false) !== null ? raw : ''; };
  return { caption, quotes, suggested: quotes.length > 1 ? null : inputAmount(selected), source: selected && EIGHT_NAMES.includes(selected.name) ? selected.name : '', selected, tier: st.tier_index, stake: st.stake };
}
// ---------- 221 买点显示（电脑版 SixModelUI._sync_original_bet / refresh_dual_caption，206 规则 + 221 每口审核）----------
// 金额判断照 Python Decimal：用精确分数，不用浮点数。
const qOf = (raw) => { const t = String(raw ?? '').trim(); const m = /^([+-]?)(\d+)?(?:\.(\d*))?$/.exec(t); if (!m || (m[2] === undefined && !m[3])) return null;
  const frac = m[3] || '', n = BigInt((m[2] || '0') + frac) * (m[1] === '-' ? -1n : 1n); return new Q(n, 10n ** BigInt(frac.length)); };
export const RATIOS = [50, 60, 70, 80, 90, 100];
export function ratioAmount(average, percent) {   // entry_ratio_154.amount：联动金额四舍五入到十位
  if (percent == null) return null; const v = qOf(average); if (!v || v.sign() < 0) return null;
  return String(v.mul(percent).div(100).div(10).roundTo(0) * 10n);
}
export function playerStake(average, manual = '') {   // player_entry_165.stake：自动买闲注码 = 加权平均负 × 0.4，四舍五入到 5
  if (manual !== '') return String(manual).trim(); const v = qOf(average); if (!v || v.sign() < 0) return '';
  return String(v.mul(new Q(2n, 5n)).div(5).roundTo(0) * 5n);
}
const PAIR = '庄庄闲闲买点', displayName = (t) => String(t || '').replaceAll('庄图形2', PAIR).replaceAll('闲图形2', PAIR);
export const playerLabel = (items) => items.map(([n, a]) => (n.endsWith('买闲') ? displayName(n) : displayName(n) + ' 买闲') + (a ? ' ' + a : '')).join(' / ');
const inputAmount = (c) => { if (!c) return ''; const raw = String(c.amount || '').trim(); const v = qOf(raw); return v && v.sign() >= 0 ? raw : ''; };
function patPriority(st, en, amounts, graph) {
  if (!st.graph_models.includes('拍拍连') || !en('拍拍连')) return null;
  let raw = amounts['拍拍连'] || ''; if (raw === '') raw = graph['拍拍连'] || '';
  return { name: '拍拍连', amount: raw, direction: 'B', count: 1, entry_amount_override: true, pat_priority: true, manual_stake: raw !== '' };
}
function chooseEight(st, graph, en) {   // eight_entry_133 + seven_entry_132（全盘三珠路在206规则下不出现）
  const four = st.active ? st.models.filter(en) : [], graphs = st.graph_models.filter(en), props = [];
  if (four.length) { const a = qOf(st.stake); if (a && a.sign() > 0) for (const n of FOUR_NAMES) if (four.includes(n)) props.push([n, String(st.stake), a]); }
  for (const n of GRAPH_NAMES) if (graphs.includes(n)) { const o = String(graph[n] || '').trim(), a = qOf(o); if (a && a.sign() > 0) props.push([n, o, a]); }
  if (!props.length) return null; let w = props[0]; for (const q of props) if (q[2].gt(w[2])) w = q; return { name: w[0], amount: w[1] };
}
function casinoHint(st, graph, en, casinoAmount, casinoEnabled, legacy) {   // casino_road_141.hint
  const active = new Set(); if (st.active) for (const n of st.models) if (FOUR_NAMES.includes(n) && en(n)) active.add(n);
  for (const n of st.graph_models) if (GRAPH_NAMES.includes(n) && en(n)) active.add(n);
  let side = ''; if (casinoEnabled) { const sides = [...new Set(st.casino_rolling_matches.map((m) => m[0]))]; side = sides.length === 1 ? sides[0] : ''; }
  if (side) active.add(CASINO_NAME);
  let chosen; if (active.has('拍拍连')) chosen = { name: '拍拍连', amount: graph['拍拍连'] || '', direction: 'B' };
  else if (active.has(CASINO_NAME)) chosen = { name: CASINO_NAME, amount: casinoAmount, direction: side };
  else if (legacy) chosen = { ...legacy, direction: 'B' }; else return null;
  chosen.count = active.size; return chosen;
}
function applyAmount(chosen, st, amounts) {   // entry_amounts_153.apply_amount
  if (!chosen) return chosen; let key = chosen.name, label = key;
  if (key === CASINO_NAME) { const sd = chosen.direction, i = CASINO_PATTERNS[sd].findIndex((q) => st.casino_rolling_matches.some((m) => m[0] === sd && m[1] === q)); if (i < 0) return chosen;
    key = sd + ':' + CASINO_PATTERNS[sd][i]; label = (sd === 'B' ? '庄' : '闲') + '图形' + (i + 1); }
  const amount = amounts[key] ?? ''; if (amount === '') return chosen;
  return { ...chosen, name: label, amount, entry_amount_override: true, manual_stake: true, stake_key: key };
}
function configuredProposal(st, graph, fullAmount, en, casinoAmount, casinoEnabled, amounts) {   // entry_amounts_153.configured_proposal
  const pr = patPriority(st, en, amounts, graph); if (pr) return pr;
  let old = chooseEight(st, graph, en);
  if (EIGHT_NAMES.some((n) => (amounts[n] ?? '') !== '')) {
    let best = null;
    for (const n of EIGHT_NAMES) { if (!en(n)) continue;
      const active = FOUR_NAMES.includes(n) ? st.active && st.models.includes(n) : GRAPH_NAMES.includes(n) ? st.graph_models.includes(n) : false; if (!active) continue;
      const ex = amounts[n] ?? '', raw = ex !== '' ? ex : FOUR_NAMES.includes(n) ? (st.stake ?? '') : GRAPH_NAMES.includes(n) ? (graph[n] || '') : fullAmount;
      const v = qOf(raw); if (v && (v.sign() > 0 || (v.sign() === 0 && ex !== '')) && (!best || v.gt(best[0]))) best = [v, n, String(raw)]; }
    old = best ? { name: best[1], amount: best[2] } : null;
  }
  const ordinary = casinoHint(st, graph, en, casinoAmount, casinoEnabled, old);
  const explicit = { ...graph }; for (const [k, v] of Object.entries(amounts)) if (v !== '') explicit[k] = v;
  const sel = applyAmount(ordinary, st, explicit);
  if (sel && sel.name === CASINO_NAME && casinoAmount) return { ...sel, manual_stake: true, stake_key: CASINO_NAME };
  return sel;
}
function ratioProposal(st, graph, en, casinoAmount, casinoEnabled, manual, average, percent) {   // entry_ratio_154.proposal
  const pr = patPriority(st, en, manual, graph);
  if (pr) return pr.manual_stake || percent == null ? pr : { ...pr, amount: ratioAmount(average, percent) || '' };
  if (percent == null) return configuredProposal(st, graph, '20', en, casinoAmount, casinoEnabled, manual);
  const linked = ratioAmount(average, percent), ref = linked !== null ? linked : '0';
  const amounts = {}; for (const k of ENTRY_KEYS) amounts[k] = ref;
  let chosen = configuredProposal(st, graph, ref, en, ref, casinoEnabled, amounts);
  if (chosen) { const explicit = { ...graph }; for (const [k, v] of Object.entries(manual)) if (v !== '') explicit[k] = v;
    const key = chosen.stake_key || chosen.name; let m = explicit[key] || '';
    if (!m && (key === CASINO_NAME || key.startsWith('B:') || key.startsWith('P:'))) m = casinoAmount;
    chosen = { ...chosen, amount: m || linked || '', manual_stake: !!m, ratio_percent: percent, ratio_average_available: linked !== null }; }
  return chosen;
}
export const ENTRY_KEYS = [...EIGHT_NAMES, ...['B', 'P'].flatMap((sd) => CASINO_PATTERNS[sd].map((q) => sd + ':' + q)), '突破打单跳', '两庄打闲', '布林线买点', SINGLE_NAME];
export const PLAYER_KEYS = ['P:BPPBP', 'P:PBBPPBP', 'P:PBPPBPP', 'P:pat', 'P:three_over_eight', 'P:strength'];
export function settings221(S) {   // 手机版设置补齐电脑版 221 的各项（旧账本没有的项用电脑版默认值）
  const manual = {}; for (const k of ENTRY_KEYS) manual[k] = (S.manual || {})[k] ?? '';
  const player = {}; for (const k of PLAYER_KEYS) player[k] = (S.player || {})[k] ?? '';
  const enabled = { ...defaultEntrySettings().enabled, ...(S.enabled || {}) };
  return { ...S, manual, player, enabled, graph: { 拍拍连: '', 单拍连: '', 闲转庄: '', ...(S.graph || {}) }, unified: { ...(S.unified || {}) },
    playerEnabled: S.playerEnabled === true, ratioPercent: S.ratioPercent ?? null, ratioSource: S.ratioSource || 'average',
    dynRate: S.dynRate ?? 80, dynIndex: S.dynIndex ?? 0, casinoEnabled: S.casinoEnabled !== false, casinoAmount: S.casinoAmount || '', progression: S.progression || '' };
}
// 联动来源：加权平均负 / 注码动态（按口数回收，选定比例）/ 资金动态（13档中选定一档）—— entry_source_155.dynamic_values
export function linkBasis(cur, S, comboSum) {   // 240：有注码组合时，平均负这一项换成注码组合合计（勾选的项目相加）
  const whole0 = (v) => { if (v == null || v === '') return '—'; const q = qOf(v); if (!q) return String(v); const r = q.roundTo(0); return r === 0n ? '0' : String(r); };
  const row = (cur.count_dynamic || []).find((r) => r.rate === S.dynRate), amt = (cur.dynamic || [])[S.dynIndex];
  const average = comboSum !== undefined && 'manual_average' in cur ? comboSum : cur.average == null ? '—' : String(cur.average);
  return { average, count: row && row.stake != null ? whole0(row.stake) : '—', amount: amt != null ? whole0(amt) : '—' };
}
// 强弱冲突投票（conflict_vote_179）：强弱与翻牌率同色优先，否则翻牌率、CHOP、LSI60 三取二
export function conflictVotes(sv, mode) {
  if (!sv) return null; const strength = mode === '85版' ? sv.fusion_signal : sv.double_signal;
  const flip = !sv.flip ? 0 : sv.flip.flips >= 12 ? -1 : sv.flip.flips >= 9 ? 0 : 1;
  const chop = Number.isNaN(sv.chop) ? 0 : sv.chop < 30 ? 1 : sv.chop <= 45 ? 0 : -1;
  return [strength, flip, chop, sv.count >= 60 ? sv.lsi60_state : 0];
}
function chooseVote([strength, flip, chop, lsi]) { if ((strength === 1 || strength === -1) && strength === flip) return strength; const v = [flip, chop, lsi]; for (const sd of [1, -1]) if (v.filter((x) => x === sd).length >= 2) return sd; return 0; }
const PREFIX = '庄闲冲突｜';
// 一口牌的买点建议（不含“下一注”的状态，见 BetFollower）
export function entryAdvice221(raw, road, S0, basis, strengthView = null, strengthMode = '86版', ctx = null) {
  const S = settings221(S0), en = (n) => S.enabled[n] !== false, manual = S.manual, graph = S.graph, unified = S.unified;
  // 240：只打庄（含庄闲通用）联动来源固定为注码组合合计、比例100%（电脑版 combo_basis）
  const forced = ctx && ctx.dir === 'B', percent = forced ? 100 : S.ratioPercent, source = forced ? 'average' : S.ratioSource;
  const sourceBasis = source === 'average' ? basis.average : basis[source] ?? '—', average = basis.average;
  const playerOn = S.playerEnabled, uP = unified.P ?? '';
  const breakActive = raw.reverse_single_signal && en('突破打单跳');
  // 221：最新这一口的庄方视图；二加一突破成立时不显示打不同
  const bank = { ...raw, models: breakActive ? raw.models.filter((n) => n !== '打不同') : raw.models };
  bank.active = bank.models.length > 0;
  // 买闲（电脑版只打庄 206：总开关关时只留突破打单跳）
  const reverse = (key, flag) => { if (!raw[flag] || !en(key)) return null; const ex = manual[key] || uP;
    return [key, percent != null ? (ex || ratioAmount(sourceBasis, percent) || '') : playerStake(average, ex)]; };
  let players = [];
  if (!playerOn) { const r = reverse('突破打单跳', 'reverse_single_signal'); if (r) players.push(r); }
  else {
    if (raw.player_pat_signal) players.push(['拍拍闲', playerStake(average, S.player['P:pat'] || uP)]);
    const r = reverse('突破打单跳', 'reverse_single_signal'); if (r) players.push(r);
    if (S.casinoEnabled && raw.casino_all.some((m) => m[0] === 'P' && m[1] === 'PPBB')) players.push(['闲图形2', playerStake(average, manual['P:PPBB'] || uP)]);
  }
  // 508：庄转闲改成买庄（放进下面庄方买点明细），不再提示买闲   // 397：庄转闲买闲（不写金额；买闲总开关关着也照样提示，跟突破打单跳一样）
  let selected = ratioProposal(bank, graph, en, S.casinoAmount, S.casinoEnabled, manual, sourceBasis, percent);
  const linked = ratioAmount(sourceBasis, percent);
  let single = en(SINGLE_NAME) && /BPB{2,}P$/.test(road);
  if (single) { const m = manual[SINGLE_NAME] || ''; selected = { name: SINGLE_NAME, direction: 'B', count: 1 + (selected?.count || 0), amount: m || linked || '', entry_amount_override: true, manual_stake: !!m }; }
  // 布林线（庄方去掉中轨；买闲总开关关时不出闲方）
  let bs = raw.boll_entry_161; if (bs) { let [sd, tr] = bs; if (sd === 'B') tr = tr.filter((t) => t !== '中轨'); else if (!playerOn) tr = []; bs = tr.length ? [sd, tr] : null; }
  let boll = null; if (en('布林线买点') && bs) { const ex = manual['布林线买点'] || ''; boll = { name: '布林线买点', direction: bs[0], amount: ex || ratioAmount(sourceBasis, percent) || '', count: 1, manual_stake: !!ex, entry_amount_override: true, boll_tracks: bs[1] }; }
  if (boll && boll.direction === 'P') { if (playerOn) players.push(['布林线' + boll.boll_tracks.join('／'), playerStake(average, manual['布林线买点'] || uP)]); boll = null; }
  if (selected && selected.direction === 'P') selected = null;
  if (!selected && boll && boll.direction === 'B') selected = boll;
  if ('B' in unified) { const adj = (q) => (q && !q.manual_stake ? { ...q, amount: unified.B } : q); selected = adj(selected); boll = adj(boll); }
  const tail3 = raw.casino_rolling_tail.slice(-3), filtered = tail3.endsWith('PPP');
  selected = bankerOffer(selected, tail3, S.progression); boll = bankerOffer(boll, tail3, S.progression); if (filtered) single = false;
  // 庄方买点明细（entry_rules_206.banker_quotes）
  let quotes = [];
  if (!filtered) {
    const lk = percent != null ? linked : null;
    const append = (name, explicit, fallback = '') => { const o = { direction: 'B', name, amount: explicit || lk || fallback, manual_stake: !!explicit }; if ('B' in unified && !explicit) o.amount = unified.B; quotes.push(bankerOffer(o, tail3, S.progression)); };
    for (const n of bank.models) if (en(n)) append(n === '三珠路' ? BEAD_LABEL : n, manual[n] || '', percent == null ? bank.stake ?? '' : '');
    for (const n of bank.graph_models) if (en(n)) append(n, manual[n] || graph[n] || '');
    if (S.casinoEnabled) CASINO_PATTERNS.B.forEach((q, i) => { if (bank.casino_rolling_matches.some((m) => m[1] === q)) append(`赌场图形第${'一二三四五'[i]}式（${[...q].map((c) => (c === 'B' ? '庄' : '闲')).join('')}）`, manual['B:' + q] || S.casinoAmount); });
    if (single) append(SINGLE_NAME, manual[SINGLE_NAME] || '');
    if (raw.zzx_signal && en('庄转闲')) append('庄转闲', manual['庄转闲'] || '');   // 508：庄转闲买庄
    if (boll && boll.direction === 'B') for (const t of boll.boll_tracks) quotes.push({ ...boll, name: '布林线' + t + '买庄' });
  }
  // 221 每口审核：被这一口破坏的买点作废；二加一突破 → 下一注为闲
  let breakthrough = null;
  if (breakActive) { quotes = quotes.filter((q) => q.name !== '打不同'); const hit = players.find((x) => x[0] === '突破打单跳'); if (hit) { breakthrough = { name: '突破打单跳', direction: 'P', amount: hit[1] || '' }; selected = null; } }
  if (!breakthrough && selected) {
    if (selected.direction !== 'B' || !quotes.length) selected = null;
    else if (FOUR_NAMES.includes(selected.name) && !(bank.active && bank.models.includes(selected.name))) selected = null;
    else if (GRAPH_NAMES.includes(selected.name) && !bank.graph_models.includes(selected.name)) selected = null;
  }
  const manualChoice = !playerOn && !breakthrough && quotes.length > 1;
  const details = []; const seen = new Set();
  for (const r of [...quotes.map((q) => ['庄', q.name, q.amount || '', !!q.automatic_progression]), ...players.map(([n, a]) => ['闲', n, a, false])]) { const k = JSON.stringify(r); if (!seen.has(k)) { seen.add(k); details.push(r); } }
  // 238/239：无信号买庄（只打庄；本回合路单最新一口是庄、下一口没有任何正式买庄买点）
  // 295：全覆盖买点（庄后、一颗闲后、两颗闲后都提示买庄；连出三颗闲停；只提示，不影响其他买点和无信号买庄）
  const ftail = [...(raw.casino_rolling_tail || '')].filter((c) => c === 'B' || c === 'P').join('');
  const allCover = ctx && en(ALL_COVER) && !breakthrough && ftail.length > 0 && !ftail.endsWith('PPP') ? { name: ALL_COVER, amount: ((x) => (x && x !== '0' ? x : ''))(ratioAmount(average, 100)), afterPlayer: ftail.endsWith('P') } : null;
  if (allCover) details.unshift(['庄', '全买点', allCover.amount, false]);   // 297：显示名改为“全买点”（开关仍用全覆盖买点）
  const noSignal = ctx && ctx.dir === 'B' && !breakthrough && !quotes.length && !selected ? noSignalLabel(ctx.sr, [...(raw.casino_rolling_tail || '')].filter((c) => c === 'B' || c === 'P').join('').endsWith('B')) : '';
  const sig = JSON.stringify([manualChoice, boll && boll.direction === 'B' ? '布林线买庄 ' + boll.amount : '', percent, percent != null ? source : null, percent != null ? sourceBasis : null,
    raw.count, selected ? Object.entries(selected).sort() : [], breakthrough ? Object.entries(breakthrough).sort() : [], quotes.map((q) => q.name)]);
  // 庄方信号名（dual_caption_173.bank_signals）
  let names = [];
  if (!filtered) { for (const n of EIGHT_NAMES) { const act = FOUR_NAMES.includes(n) ? bank.active && bank.models.includes(n) : GRAPH_NAMES.includes(n) ? bank.graph_models.includes(n) : false; if (act && en(n)) names.push(n); }
    if (S.casinoEnabled) CASINO_PATTERNS.B.forEach((q, i) => { if (bank.casino_rolling_matches.some((m) => m[1] === q)) names.push('庄图形' + (i + 1)); });
    if (boll && boll.direction === 'B') names.push('布林线买点'); names = [...new Set(names)]; if (single) names.push(SINGLE_NAME); if (raw.zzx_signal && en('庄转闲')) names.push('庄转闲'); }
  const xpat = !!(allCover && raw.xpat_on), sSig = strengthView && strengthView.count === raw.count && raw.count >= 20 ? (strengthMode === '85版' ? strengthView.fusion_signal : strengthView.double_signal) : 0;
  // 368：去掉庄强/闲强条件——只看上一组闲：≥3颗 → 买闲（蓝字、响、平均负七成）；两颗 → 只显示红字、不响
  // 369：下风不足 8 口照常提示买闲，另加一行提醒——打七成输了平均负会多涨（超过一成），打不打自己决定
  const XPAT_MIN_DW = 8, xpatShort = !!(xpat && raw.xpat_buy && ctx && ctx.dw != null && ctx.dw < XPAT_MIN_DW);
  const xpatStrong = false, xpatBuy = xpat && !!raw.xpat_buy ? { amount: ((x) => (x && x !== '0' ? x : ''))(ratioAmount(average, 70)) } : null;
  return { selected, quotes, players, breakthrough, manualChoice, details, allCover, xpat, xpatStrong, xpatShort, xpatBuy, sig, count: raw.count, names, playerOn, noSignal, votes: strengthView && strengthView.count === raw.count ? conflictVotes(strengthView, strengthMode) : null,
    source: selected && EIGHT_NAMES.includes(selected.name) ? selected.name : '', direction: breakthrough || xpatBuy ? 'P' : 'B', tier: raw.tier_index, stake: raw.stake,
    avgFill: ((x) => (x && x !== '0' ? x : ''))(ratioAmount(average, 100)) };   // 236：下一注联动金额（注码组合合计，默认就是平均负）四舍五入到整十
}
// 买点明细两行文字（买庄 / 买闲），bet = 当前注额框
export function entryCaptions(a, bet) {
  if (!a.playerOn) return { bank: a.quotes.map((q) => q.name + ' ' + (q.amount || '未设注码') + (q.automatic_progression ? '（自动胜进）' : '')).join(' / '), player: a.players.length ? playerLabel(a.players) : '' };
  const names = [...a.names], parts = [], sel = a.selected, nm = sel?.name;
  if (sel) { parts.push('买庄 ' + nm + ' ' + bet); const i = names.indexOf(nm); if (i >= 0) names.splice(i, 1); }
  if (names.length) parts.push('庄信号：' + names.join(' / '));
  let bank = parts.join('｜'); let player = playerLabel(a.players);
  if (player && (names.length || sel)) bank = PREFIX + bank;
  if (nm === CASINO_NAME && a.names.includes('庄图形2')) bank = bank.replaceAll(CASINO_NAME, PAIR);
  bank = displayName(bank);
  if (sel && sel.automatic_progression) bank += '｜自动胜进';
  if (bank.startsWith(PREFIX) && player && a.votes) { const sd = a.votes[0] === 1 || a.votes[0] === -1 ? a.votes[0] : chooseVote(a.votes);   // 508：庄闲同时出现跟庄闲强弱走，强弱没方向才照原来投票
    if (sd === 1) { bank = PREFIX + '选择买庄｜' + bank.slice(PREFIX.length); player = ''; }
    else if (sd === -1) { player = PREFIX + '选择买闲｜' + player; bank = ''; }
    else bank = PREFIX + '待确认｜' + bank.slice(PREFIX.length); }
  const pair = a.players.filter((x) => x[0] === '闲图形2'); if (pair.length && !player) player = '冲突参考：' + playerLabel(pair);
  return { bank: bank.replaceAll('三珠路', '三珠路买庄').replaceAll('拍拍连', '拍拍庄'), player: player.replaceAll('拍拍连', '拍拍庄') };
}
// “下一注”跟着买点走（221）：新一口不沿用上一口的注额；同一口手动改的保留
export class BetFollower {
  constructor() { this.sig = null; this.lastAuto = null; this.hand = undefined; }
  apply(a, bet) {
    const newHand = a.count !== this.hand; this.hand = a.count;
    if (this.sig !== a.sig) { this.sig = a.sig;
      if (a.manualChoice) {   // 236：同时出现几个买点时不再清空——有自动胜进就填胜进金额，否则填平均负四舍五入到整十（94→90，96→100）
        const prog = a.quotes.find((q) => q && q.automatic_progression), fill = prog ? inputAmount(prog) : a.avgFill || '';
        if (fill) { bet = fill; this.lastAuto = bet; } else { if (newHand || bet === this.lastAuto) bet = ''; this.lastAuto = null; } }
      else if (a.breakthrough) { bet = inputAmount(a.breakthrough); this.lastAuto = bet; }
      else { bet = inputAmount(a.selected); if (!a.selected && !a.quotes.length && a.noSignal && a.noSignal.startsWith(NO_SIGNAL + ' ')) bet = a.noSignal.slice(NO_SIGNAL.length + 1); this.lastAuto = bet; } }
    return { bet, direction: a.direction };
  }
}
// ---------- 238/239 无信号买庄（nosignal_238）：只提示，金额＝小回合平均输四舍五入到整十，不动账本 ----------
export const NO_SIGNAL = '无信号买庄';
export function noSignalAmount(sr) {
  if (!sr || !(sr.net < 0n)) return ''; const nh = sr.banker - sr.player; if (nh >= 0) return '';   // 负溢出、“—”：没有平均输
  const d = BigInt(-nh), c2 = (2n * -sr.net + d) / (2n * d);   // 平均输（分，四舍五入到分，asset_stats.number）
  const tens = (2n * c2 + 1000n) / 2000n; return tens > 0n ? String(tens * 10n) : '';
}
export function noSignalLabel(sr, lastBanker) { if (!lastBanker) return ''; const a = noSignalAmount(sr && sr.active ? sr : null); return NO_SIGNAL + (a ? ' ' + a : ''); }
// ---------- 241 注码组合（stake_combo_241，下一注▸）：开着的项目相加＝下一注联动金额 ----------
export const COMBO_ITEMS = [['real', '平均负'], ['code_hole', '平均码洞'], ['manual', '虚拟追加'], ['increment', '增量资金'], ['fund_dyn', '资金动态'], ['count_dyn', '注码动态']];   // 476：手动、自动虚拟追加合成一项“虚拟追加”
const COMBO_CHECKS = { real: true, code_hole: true, manual: true, auto: false, increment: true, fund_dyn: false, count_dyn: false };   // 338：资金动态、注码动态默认关（有手气时自己打勾）   // 241：自动虚拟追加默认关，其余四项默认开
const posQ = (v) => { if (v == null) return null; const q = v instanceof Q ? v : qOf(v); return q && q.sign() > 0 ? q : null; };
export function comboSettings(c) { const checks = { ...COMBO_CHECKS }; for (const k of Object.keys(COMBO_CHECKS)) if (c && c.checks && k in c.checks) checks[k] = !!c.checks[k];
  const di = Number(c && c.dynIndex), dr = Number(c && c.dynRate);   // 338：资金动态选第几档（0～12 ＝ 0.3～1.5 倍平均负）、注码动态选回收比例
  return { checks, increment: c && posQ(c.increment) ? String(c.increment).trim() : '', dynIndex: Number.isInteger(di) && di >= 0 && di <= 12 ? di : 0, dynRate: RATES.includes(dr) ? dr : 80,
    lockOn: !!(c && c.lockOn), lock: c && posQ(c.lock) ? String(c.lock).trim() : '', stepOn: !!(c && c.stepOn), step: c && posQ(c.step) ? String(c.step).trim() : '', altOn: !!(c && c.altOn),
    xsOn: !!(c && c.xsOn), xsAdd: c && posQ(c.xsAdd) ? String(c.xsAdd).trim() : '', xsTier: c && ['auto', '0', '1', '2'].includes(String(c.xsTier)) ? String(c.xsTier) : 'auto', xsMax: c && ['0', '1', '2'].includes(String(c.xsMax)) ? String(c.xsMax) : '0',
    mcOn: !!(c && c.mcOn), mcAdd: c && posQ(c.mcAdd) ? String(c.mcAdd).trim() : '',
    scOn: !!(c && c.scOn), scStep: c && posQ(c.scStep) ? String(c.scStep).trim() : '10',
    nsA: c && posQ(c.nsA) ? String(c.nsA).trim() : '', nsB: c && posQ(c.nsB) ? String(c.nsB).trim() : '', nsC: c && posQ(c.nsC) ? String(c.nsC).trim() : '', pxPat: c && posQ(c.pxPat) ? String(c.pxPat).trim() : '', pxZzx: c && posQ(c.pxZzx) ? String(c.pxZzx).trim() : '', xqA: c && posQ(c.xqA) ? String(c.xqA).trim() : '', xqL: c && posQ(c.xqL) ? String(c.xqL).trim() : '', xqM: c && ['alt', 'flat', 'up'].includes(String(c.xqM)) ? String(c.xqM) : 'alt',   // 572：闲强绿灯——首注、锁利、打法（交替／平注／上进）   // 474：拍拍闲、庄转闲买闲注码（框里填多少下一注就打多少，没填就空着）   // 429：无信号买庄三注（框里的数一直留着，自己改才变）
    fxLo: c && posQ(c.fxLo) ? String(c.fxLo).trim() : '60', fxHi: c && posQ(c.fxHi) ? String(c.fxHi).trim() : '250', fxStep: c && posQ(c.fxStep) ? String(c.fxStep).trim() : '20',   // 429：近6口码差比纠正——最低、最高、每级差
    fxReset: c && Number.isInteger(Number(c.fxReset)) && Number(c.fxReset) > 0 ? Number(c.fxReset) : 0, fxOn: !(c && c.fxOn === false), zhOn: !(c && c.zhOn === false), xsAlt: c && ['0', '1', '2'].includes(String(c.xsAlt)) ? String(c.xsAlt) : '2', wjAdd: c && posQ(c.wjAdd) ? String(c.wjAdd).trim() : '' }; }   // 502：胜进加码（胜进口消盈亏整理最大那笔输额时另外加的钱，空着算0）   // 433：交替行情消第几大（默认第三大）   // 431：综合建议（胜进口按指标系数调，默认开）   // 430：近6口纠正开关（默认开）   // 429：近6口手动重启点（全局口数）   // 425：评分调整——组合金额按评分每分加减   // 411：自动最高档（413：默认又改回最大）；415：码差比——胜进口按保本金额＋每注盈利打   // 407：交替锁利；409：消数（胜进口按盈亏整理第一/二/三大的输额＋加码）   // 406：第四口起递增   // 405：第三口锁利（连赢两口后第三口＝组合合计减锁利金额）
// 338：资金动态、注码动态这两项只加“比平均负多出的部分”——平均负已经单独算了，所以去掉前面的 1：
// 资金动态 ＝ 平均负 ×（档位倍数 − 1），原来 ×1.3 的档变成 ×0.3；注码动态 ＝ 所选回收比例的注码 − 平均负（不够平均负就不加）。原来的动态注码表和公式不动。
export function dynItems(cur, dynIndex, dynRate) {
  const avg = cur && cur.average_exact ? cur.average_exact : null; let fund = null, count = null;
  if (avg) { fund = posQ(dec28(dec28(avg.mul(3 + dynIndex)).div(10)));
    const row = (cur.count_dynamic || []).find((r) => r.rate === dynRate), st = row && row.stake != null ? qOf(row.stake) : null;
    if (st) { const d = st.sub(avg); count = posQ(d); } }
  return { fund_dyn: fund, count_dyn: count };
}
export function comboValues(cur, sr, base, increment, dir, dyn) { let hole = null;   // 241：下风时平均码洞是负数，按金额大小计入（-50 → 50）；负溢出、— 不计
  try { const raw = String(codeHoleAverage(sr, base, dir)[0]); const q = raw === '—' || raw === '' ? null : qOf(raw); hole = q ? posQ(q.sign() < 0 ? q.neg() : q) : null; } catch { hole = null; }
  const dv = dynItems(cur, dyn ? dyn.dynIndex : 0, dyn ? dyn.dynRate : 80);
  return { real: posQ(cur.average_exact), code_hole: hole, manual: virtAvg(cur), auto: posQ(cur.auto_average), increment: posQ(increment), fund_dyn: dv.fund_dyn, count_dyn: dv.count_dyn }; }
export function virtAvg(cur) { const m = posQ(cur && cur.manual_average), a = posQ(cur && cur.auto_average); return m && a ? m.add(a) : m || a; }   // 476：每口虚拟追加＝手动＋自动（只留一个虚拟追加）
export function roundTen(v) { const q = v instanceof Q ? v : qOf(v); return q ? String(q.div(10).roundTo(0) * 10n) : '—'; }   // 241：合计四舍五入到整十
export function comboTotal(items, checks) { const parts = COMBO_ITEMS.map(([k]) => k).filter((k) => checks[k] && items[k]); if (!parts.length) return '—'; let t = new Q(0n); for (const k of parts) t = t.add(items[k]); return decimalText(t); }
export function comboShow(v) { if (v == null || v === '—') return '—'; const q = v instanceof Q ? v : qOf(v); if (!q) return '—'; const t = decimalText(new Q(q.roundTo(2), 100n)); return t.includes('.') ? t.replace(/\.?0+$/, '') || '0' : t; }   // 两位小数，去掉末尾的0
export const mirrorText = (t, dir) => (dir === 'P' ? t.replace(/[庄闲]/g, (c) => (c === '庄' ? '闲' : '庄')) : t);

// ---------- 庄闲强弱（电脑版 strength_tracker：86主强弱、85融合、近5口、波段、周期统计）+ CHOP20 / LSI60 / 翻牌率 ----------
class Grow { constructor(T) { this.T = T; this.a = new T(1024); this.n = 0; } push(v) { if (this.n === this.a.length) { const b = new this.T(this.a.length * 2); b.set(this.a); this.a = b; } this.a[this.n++] = v; } at(i) { return this.a[i]; } last() { return this.n ? this.a[this.n - 1] : 0; } set(i, v) { this.a[i] = v; } view() { return this.a.subarray(0, this.n); } }
class SignalSide {
  constructor(side) { Object.assign(this, { side, right: 0, wrong: 0, last_success: null, pending_errors: 0, consecutive_wrong: 0, groups: 0, error_hist: new Map(), gap_hist: new Map(), total_gap: 0, shortest: 0, longest: 0,
    three_hist: new Map(), three_completed: 0, three_net: 0, three_peak: 0, three_max_drawdown: 0, three_loss_run: 0, three_max_loss_run: 0, first: 0, records: [] }); }
  settled(correct, hand) {
    if (!correct) { this.consecutive_wrong++; this.wrong++; if (this.last_success !== null) this.pending_errors++; return; }
    this.consecutive_wrong = 0; this.right++;
    if (this.last_success !== null) { const gap = hand - this.last_success, errors = this.pending_errors; if (!this.groups) this.first = this.last_success; this.groups++;
      this.records.push([this.last_success, hand, errors, gap]); this.error_hist.set(errors, (this.error_hist.get(errors) || 0) + 1); this.gap_hist.set(gap, (this.gap_hist.get(gap) || 0) + 1); this.total_gap += gap;
      this.shortest = Math.min(this.shortest || gap, gap); this.longest = Math.max(this.longest, gap); }
    this.last_success = hand; this.pending_errors = 0;
  }
  finish_three(wins, profit) {
    this.three_completed++; this.three_hist.set(wins, (this.three_hist.get(wins) || 0) + 1); this.three_net += profit; this.three_peak = Math.max(this.three_peak, this.three_net);
    this.three_max_drawdown = Math.max(this.three_max_drawdown, this.three_peak - this.three_net);
    if (profit < -1e-9) { this.three_loss_run++; this.three_max_loss_run = Math.max(this.three_max_loss_run, this.three_loss_run); } else this.three_loss_run = 0;
  }
  view(hand) { const t = this.right + this.wrong;
    return { right: this.right, wrong: this.wrong, rate: t ? this.right / t : null, pending: this.pending_errors, consecutive_wrong: this.consecutive_wrong,
      live: this.last_success !== null ? hand - this.last_success : null, last_success: this.last_success, first: this.groups ? this.first : 0, last: this.last_success || 0,
      shortest: this.shortest, longest: this.longest, histogram: this.error_hist, gap_hist: this.gap_hist, total_gap: this.total_gap, groups: this.groups, records: this.records,
      triple: { completed: this.three_completed, histogram: this.three_hist, net: this.three_net, max_drawdown: this.three_max_drawdown, loss_run: this.three_loss_run, max_loss_run: this.three_max_loss_run } }; }
}
class StrengthStatistics {
  constructor() { this.sides = { 1: new SignalSide(1), '-1': new SignalSide(-1) }; this.pending_first = null; this.three_active = []; }
  consume(actual, hand) {
    if (this.pending_first) { const [side] = this.pending_first; this.sides[side].settled(actual === side, hand); this.pending_first = null; }
    const keep = [];
    for (const t of this.three_active) { const [side] = t; t[2] += actual === side ? 1 : 0; t[3] += actual === side ? (side === 1 ? 0.95 : 1.0) : -1.0; t[1]++; if (t[1] === 3) this.sides[side].finish_three(t[2], t[3]); else keep.push(t); }
    this.three_active = keep;
  }
  signal(side, hand) { this.pending_first = [side, hand]; this.three_active.push([side, 0, 0, 0]); }
  view(hand) { return { 1: this.sides[1].view(hand), '-1': this.sides[-1].view(hand) }; }
}
const fusionStrength = (r, p) => { const t = r + p; return r >= 6 && t >= 12 && r - p >= 2 ? 1 : r <= 4 && t <= 8 && p - r >= 2 ? -1 : 0; };
const doubleSixty = (r, p) => { const t = r + p; return r >= 6 && t >= 11 ? 1 : r <= 4 && t <= 9 ? -1 : 0; };
const ZQ557 = true;   // 557（他定的）：庄强改成最近6口有4口庄、加上最近12口有7口庄（两个都够才算），每出一口重算；闲强见 XQ557。所有用到庄强的地方（综合指标、小碎步灯、庄强乱路、胜进提前、庄闲冲突、下轨超卖等）都跟着走。改成 false 就回到556（10口6庄、20口11庄）
const XQ557 = true;   // 557（他后来又定）：闲强也改成最近6口有4口闲、加上最近12口有7口闲（两个都够才算），每出一口重算；改成 false 闲强就回到原来（10口里庄4口以下、20口里庄9口以下）
const zq557 = (r6, t12, r, t) => (r6 >= 4 && t12 >= 7 ? 1 : (XQ557 ? r6 <= 2 && t12 <= 5 : r <= 4 && t <= 9) ? -1 : 0);
const rollingStrength = (r, p) => (r >= 6 && r - p >= 2 ? 1 : r <= 4 && p - r >= 2 ? -1 : 0);
class ShortBankerRegion {
  constructor() { this.banker = this.player = this.banker_run = this.regional_hands = 0; this.following = false; this.window = []; }
  consume(r) {
    if (r === 'B') { this.banker_run = Math.min(3, this.banker_run + 1); this.following = false; if (this.banker_run === 3) { this.window = []; this.regional_hands = 0; } }
    else { if (this.banker_run) { this.following = this.banker_run < 3; if (this.following) { this.banker += this.banker_run; this.regional_hands += this.banker_run; for (let i = 0; i < this.banker_run; i++) this.window.push(1); } this.banker_run = 0; }
      if (this.following) { this.player++; this.regional_hands++; this.window.push(0); } }
    if (this.window.length > 20) this.window.splice(0, this.window.length - 20);
  }
  view() { const w = this.window, recent = w.slice(Math.max(0, w.length - 10)).reduce((a, b) => a + b, 0), previous = w.length === 20 ? w.slice(0, 10).reduce((a, b) => a + b, 0) : null;
    return { banker: this.banker, player: this.player, hands: this.regional_hands, previous, recent, signal: previous !== null ? rollingStrength(recent, previous) : 0 }; }
}
export function chop20(sym) {   // sym: 'B'/'P' 字符串最后20个
  if (sym.length < 20) return NaN; let at = 0, hi = 0, lo = 0;
  for (const c of sym.slice(-20)) { at += c === 'B' ? 1 : -1; if (at > hi) hi = at; if (at < lo) lo = at; }
  const spread = hi - lo; if (!spread) return NaN; return Math.min(100, Math.max(0, 100 * Math.log(20 / spread) / Math.log(20)));
}
export function flipRate(sym) { if (sym.length < 21) return null; const r = sym.slice(-21); let f = 0; for (let i = 1; i < 21; i++) if (r[i] !== r[i - 1]) f++;
  return { flips: f, percent: f * 5, shape: f >= 12 ? '短路' : f >= 9 ? '混合' : '长路' }; }
export class StrengthTracker {
  constructor() {
    this.count = 0; this.sbr = new ShortBankerRegion(); this.window = []; this.points = new Grow(Int8Array); this.openings = new Grow(Int8Array);
    this.markers = new Grow(Int8Array); this.double_markers = new Grow(Int8Array); this.results = new Grow(Uint8Array);
    this.statistics = new StrengthStatistics(); this.double_statistics = new StrengthStatistics();
    this.double_signal = 0; this.signal = this.wave = this.peak = this.side = this.remaining = 0; this.tail = ''; this.rh = 0;
    this.m60 = []; this.m60b = 0; this.medium_state = 0; this.lsi60 = NaN; this.m30 = []; this.m30b = 0; this.s30 = 0; this.lsi30 = NaN;   // 549：LSI30（30口17庄偏庄、17闲偏闲；退出 15口以下）
    this.m120 = []; this.m120b = 0; this.long_state = 0; this.lsi120 = NaN; this.mini = [];   // 主界面小图：最近32口 CHOP / LSI60（电脑版 strength_panel）
  }
  consume(result) {
    this.count++; this.sbr.consume(result);
    const v = result === 'B' ? 1 : -1; this.statistics.consume(v, this.count); this.double_statistics.consume(v, this.count);
    this.window.push(result === 'B' ? 1 : 0); if (this.window.length > 20) this.window.shift();
    const w = this.window, recent = w.slice(-10).reduce((a, b) => a + b, 0), net = recent * 2 - Math.min(10, this.count);
    this.openings.push(this.points.n ? this.points.last() : 0); this.points.push(net); this.results.push(result === 'B' ? 66 : 80); this.markers.push(0); this.double_markers.push(0);
    this.tail = (this.tail + result).slice(-21); this.rh = (Math.imul(this.rh || 0, 31) + result.charCodeAt(0)) >>> 0;   // 235：整条路的滚动校验（提醒用来判断是不是只多了一口）
    // LSI60
    if (this.m60.length === 60 && this.m60[0] === 'B') this.m60b--; this.m60.push(result); if (this.m60.length > 60) this.m60.shift(); if (result === 'B') this.m60b++;
    if (this.m60.length === 60) { const b = this.m60b, p = 60 - b; this.lsi60 = 100 * (b - p) / 60;
      if (this.medium_state === 1 && b <= 31) this.medium_state = 0; else if (this.medium_state === -1 && p <= 30) this.medium_state = 0;
      if (this.medium_state === 0) { if (b >= 34) this.medium_state = 1; else if (p >= 33) this.medium_state = -1; } }
    // 549（他批准）：LSI30——30口里庄≥17偏庄、闲≥17偏闲；偏庄后庄≤15才退（跟LSI60一样留一点余地，16照旧）
    if (this.m30.length === 30 && this.m30[0] === 'B') this.m30b--; this.m30.push(result); if (this.m30.length > 30) this.m30.shift(); if (result === 'B') this.m30b++;
    if (this.m30.length === 30) { const b = this.m30b, p = 30 - b; this.lsi30 = 100 * (b - p) / 30;
      if (this.s30 === 1 && b <= 15) this.s30 = 0; else if (this.s30 === -1 && p <= 15) this.s30 = 0;
      if (this.s30 === 0) { if (b >= 17) this.s30 = 1; else if (p >= 17) this.s30 = -1; } }
    // LSI120（电脑版 RollingLongIndicators：进 67/66，退 62/61）
    if (this.m120.length === 120 && this.m120[0] === 'B') this.m120b--; this.m120.push(result); if (this.m120.length > 120) this.m120.shift(); if (result === 'B') this.m120b++;
    if (this.m120.length === 120) { const b = this.m120b, p = 120 - b; this.lsi120 = 100 * (b - p) / 120;
      if (this.long_state === 1 && b <= 62) this.long_state = 0; else if (this.long_state === -1 && p <= 61) this.long_state = 0;
      if (this.long_state === 0) { if (b >= 67) this.long_state = 1; else if (p >= 66) this.long_state = -1; } }
    this.mini.push([chop20(this.tail), this.m60.length === 60 ? this.lsi60 : NaN, this.m60.length === 60 ? this.medium_state : 0]); if (this.mini.length > 32) this.mini.shift();
    if (this.count < 20) return;
    const total = w.reduce((a, b) => a + b, 0);
    const dc = ZQ557 ? zq557(w.slice(-6).reduce((a, b) => a + b, 0), w.slice(-12).reduce((a, b) => a + b, 0), recent, total) : doubleSixty(recent, total - recent);   // 557
    if (dc !== this.double_signal) { this.double_signal = dc; if (dc) { this.double_markers.set(this.double_markers.n - 1, dc); this.double_statistics.signal(dc, this.count); } }
    const cand = fusionStrength(recent, total - recent), prev = this.signal;
    if (this.signal === 1 && total <= 9) this.signal = 0; else if (this.signal === -1 && total >= 11) this.signal = 0;
    if (!this.signal && cand) { this.signal = cand; this.markers.set(this.markers.n - 1, cand); this.statistics.signal(cand, this.count); }
    const signal = this.signal; this.remaining = Math.max(0, this.remaining - 1);
    if (signal && signal !== prev) { this.wave = signal; this.peak = signal * net; if (!this.remaining || this.side !== signal) { this.side = signal; this.remaining = 3; } }
    if (this.wave) this.peak = Math.max(this.peak, this.wave * net);
  }
  view() {
    const w = this.window, sum = (a) => a.reduce((x, y) => x + y, 0);
    return { count: this.count, double_signal: this.double_signal, fusion_signal: this.signal, fusion_new_signal: this.markers.n ? this.markers.last() : 0,
      double_cycles: this.double_statistics.view(this.count), fusion_cycles: this.statistics.view(this.count), short_banker_region: this.sbr.view(),
      points: this.points.view(), openings: this.openings.view(), markers: this.markers.view(), double_markers: this.double_markers.view(), results: this.results.view(),
      recent: sum(w.slice(-10)), previous: w.length === 20 ? sum(w.slice(0, 10)) : null, total: sum(w), short: sum(w.slice(-5)), r6: sum(w.slice(-6)), t12: sum(w.slice(-12)),
      signal: this.signal, side: this.side, remaining: this.remaining, wave: this.wave, peak: this.peak,
      chop: chop20(this.tail), flip: flipRate(this.tail), lsi60: this.lsi60, lsi60_state: this.medium_state, lsi30: this.lsi30, lsi30_state: this.s30, lsi120: this.lsi120, lsi120_state: this.long_state, mini: this.mini.slice(), tail: this.tail, rh: this.rh || 0 };
  }
}

// ---------- 码洞（电脑版 code_hole_169，只打闲：闲为赢方）与资产统计显示（asset_stats_148）----------
export const OVERFLOW = '负溢出', WIN_OVERFLOW = '胜溢出';
export function codeHoleProjection(view, baseYuan, dir) {
  if (!view || !view.active) return null;
  const net = view.net, wins = dir === 'P' ? view.player : view.banker, losses = dir === 'P' ? view.banker : view.player;
  let base = null; try { if (/^[0-9]{0,12}(?:\.[0-9]{0,2})?$/.test(String(baseYuan)) && String(baseYuan) !== '' && String(baseYuan) !== '.') { const c = cents(String(baseYuan)); if (c > 0n) base = c; } } catch {}
  const count = losses - wins, theoretical = base !== null ? base * BigInt(Math.max(0, count)) : null;
  let result;
  if (count < 0) result = net < 0n ? WIN_OVERFLOW : net; else if (count === 0) result = net < 0n ? OVERFLOW : net;
  else if (theoretical === null) result = null; else { const gap = -net - theoretical; result = gap > 0n ? OVERFLOW : gap; }
  return { net, wins, losses, net_losses: count, theoretical, result };
}
const RED = '#bd1935', BLUE = '#1558bb', INK = '#222222';
export function codeHolePresent(view, base, dir) {
  const p = codeHoleProjection(view, base, dir), n = p ? p.result : null;
  if (n === null) return ['—', INK]; if (n === OVERFLOW) return [OVERFLOW, BLUE]; if (n === WIN_OVERFLOW) return [WIN_OVERFLOW, RED];
  if (n === 0n) return ['0', INK]; return [money(n).replace(/\.?0+$/, ''), n > 0n ? RED : BLUE];
}
export function codeHoleAverage(view, base, dir) {
  if (!view || !view.active) return ['—', INK]; const p = codeHoleProjection(view, base, dir); if (!p) return ['—', INK];
  if (typeof p.result !== 'bigint') return codeHolePresent(view, base, dir); if (p.net_losses <= 0) return ['—', INK];
  const v = Number(new Q(p.result, BigInt(p.net_losses) * 100n).roundTo(0)); return [String(v), v > 0 ? RED : v < 0 ? BLUE : INK];
}
export function codeHolePreviews(stats, base, stakeYuan, dir) {   // 假如赢 / 假如输 后的码洞
  let stake = null; try { if (/^[0-9]{0,12}(?:\.[0-9]{0,2})?$/.test(stakeYuan) && stakeYuan) { const c = cents(stakeYuan); if (c > 0n) stake = c; } } catch {}
  if (!stats || stake === null) return [['—', INK], ['—', INK]];
  const payout = dir === 'P' ? stake : (stake * 95n + 50n) / 100n, winKey = dir === 'P' ? 'player' : 'banker', lossKey = dir === 'P' ? 'banker' : 'player';
  const win = { ...stats, active: true, net: stats.net + payout, [winKey]: stats[winKey] + 1 }, loss = { ...stats, active: true, net: stats.net - stake, [lossKey]: stats[lossKey] + 1 };
  return [codeHolePresent(win, base, dir), codeHolePresent(loss, base, dir)];
}
const num2 = (c) => { const t = money(c); return t.includes('.') ? t.replace(/\.?0+$/, '') : t; };
export function assetDisplay(v, dir, outcomeCounts = false) {
  const b = v.banker, p = v.player, mine = dir === 'P' ? p : b, other = dir === 'P' ? b : p, hands = b + p;
  const netHands = outcomeCounts ? mine - other : v.wins - v.losses, net = v.net;
  const avg = netHands < 0 && net > 0n ? '正溢出' + num2(net) : netHands > 0 && net < 0n ? OVERFLOW + num2(-net) : !netHands ? '—' : num2(new Q(net, BigInt(Math.abs(netHands))).roundTo(0));   // 400：第十章——正溢出/负溢出直接显示金额，不除口数；口差为零不做除法
  const rate = hands ? (other > mine ? '-' : '') + String(Number(new Q(BigInt(mine) * 100n, BigInt(hands)).roundTo(0))) + '%' : '—';
  return { initial: num2(v.initial), account_assets: v.account_assets != null ? num2(v.account_assets) : '—', hands: String(v.hands ?? hands), bp: `${b} / ${p}`, rate, net_hands: String(netHands), net: num2(net), average: avg };
}

// ---------- 走势图（电脑版 controller.chart：最多500段，每段保留首、最低、最高、末点）----------
export const CHART_SERIES = { 当前回合庄闲差: 'current_diff', 历史庄闲差: 'history_diff', 回合真实盈亏: 'round_profit', 历史累计盈亏: 'history_profit', 总资金: 'funds', 手动区间庄闲差: 'manual_diff',
  已结算回合盈亏: 'settled_profit', 已结算回合资金: 'settled_funds', '回合庄胜率回归（%）': 'current_rate', '历史庄胜率回归（%）': 'history_rate', '原版当前回合盈亏（归零为0）': 'original_round_profit',
  '最近30局·各局结算盈亏': 'recent_settled_profit', '最近30局·历史累计盈亏（双线）': 'recent_settled_history' };
const CHART_FIELD = { current_diff: 'F', history_diff: 'K', round_profit: 'T', history_profit: 'L', manual_diff: 'N', settled_profit: 'X', settled_funds: 'AC', current_rate: 'H', history_rate: 'J', original_round_profit: 'I' };
function eachState(book, fn) {   // 只重放账本（不做投影），给走势图用
  applyPure(book); const st = book.store; let state = zero(), inputRow = 10;
  for (let i = 0; i < st.length; i++) { const ev = st.get(i); const boundary = state.S > 0 && state.S % BATCH === 0 && (state.E === 'B' || state.E === 'P');
    const row = boundary ? 11 : inputRow + 1; const prev = { ...state }; if (row === 11) prev.AE = 0; const [s, valid] = step(prev, { ...ev, dir: book.direction === 'P' ? 'P' : 'B' }, row, book.initial); inputRow = row; state = s; fn(s, valid, ev, i); }
  return state;
}
// 区间真实盈亏（电脑版 modification_one.interval）：起止全局口号之间所有有效口的本口盈亏
export function intervalByCount(book, start, end) {
  if (!Number.isInteger(start) || !Number.isInteger(end) || start < 1 || end < start) throw Error('请输入有效的起止口号');
  let count = 0, profit = 0n; eachState(book, (s, valid) => { if (valid && s.S >= start && s.S <= end) { count++; profit += s.D; } });
  return { start, end, count, profit, average: count ? Q.cents(profit).div(BigInt(count)) : null };
}
export function chartSeries(book, series, buckets = 500, from = null) {
  const yuan = (c) => Number(c) / 100;
  if (series === 'recent_settled_profit' || series === 'recent_settled_total' || series === 'recent_settled_history') {
    const ring = []; const last = eachState(book, (s, valid) => { if (valid && s.W !== '') { ring.push(s); if (ring.length > 30) ring.shift(); } });
    if (!last.S || (last.R === 1 && last.F !== 0)) return series === 'recent_settled_history' ? [[], []] : [];
    const a = ring.map((s) => [s.W, yuan(s.X)]), b = ring.map((s) => [s.W, yuan(s.AD)]);
    return series === 'recent_settled_history' ? [a, b] : series === 'recent_settled_profit' ? a : b;
  }
  const funds_ = series === 'funds', field = CHART_FIELD[series], start = from ?? (funds_ ? 0 : 1);
  let count = 0; eachState(book, (s) => { count = s.S; });
  if (count < start) return [];
  const width = Math.max(1, Math.floor((count - start + 1 + buckets - 1) / buckets)), out = []; let bucket = null, sel = [];
  const finish = () => { if (!sel.length) return; const mn = sel.reduce((a, p) => (p[1] < a[1] ? p : a)), mx = sel.reduce((a, p) => (p[1] > a[1] ? p : a));
    const set = [...new Set([sel[0], mn, mx, sel[sel.length - 1]])].sort((x, y) => x[2] - y[2]); for (const p of set) out.push([p[0], p[1]]); };
  let ord = 0; const last = eachState(book, (s, valid, ev) => {
    ord++; if (!(valid || (funds_ && ev.u != null && ev.u !== 0n))) return;
    let v; if (funds_) v = yuan(funds(s, book.initial)); else { const raw = s[field]; if (raw === '') return; v = MONEY.has(field) ? yuan(raw) : Number(raw);
      if (series === 'current_rate' || series === 'history_rate') { const den = series === 'current_rate' ? s.G : s.S; if (!den) return; v = v * 100 / den; } }
    const g = Math.floor((s.S - start) / width); if (g < 0) return; if (bucket !== g) { finish(); sel = []; bucket = g; }
    const p = [s.S, v, ord]; if (!sel.length) sel = [p]; else { const all = [...sel, p]; sel = [sel[0], all.reduce((a, q) => (q[1] < a[1] ? q : a)), all.reduce((a, q) => (q[1] > a[1] ? q : a)), p]; }
  });
  finish();
  if (funds_) { const live = [count, yuan(funds(last, book.initial))]; const e = out[out.length - 1]; if (!e || e[0] !== live[0] || e[1] !== live[1]) out.push(live); }
  return out;
}

// 220：本回合（当前回合号）资金曲线 —— 电脑版 controller.current_round_curve
export function currentRoundCurve(book) {
  const fin = eachState(book, () => {});
  if (!fin.S) { const pts = chartSeries(book, 'funds'); return { round: 1, ended: false, start: 0, base: pts.length ? pts[0][1] : Number(book.initial) / 100, points: pts }; }
  let prevS = null; eachState(book, (st, valid) => { if (valid && st.R !== fin.R) prevS = st.S; });
  const start = prevS ?? 0; let pts = chartSeries(book, 'funds', 500, start);
  if (prevS === null && (!pts.length || pts[0][0] !== 0)) pts = [[0, Number(funds(zero(), book.initial)) / 100], ...pts];
  return { round: fin.R, ended: fin.F === 0, start, base: pts.length ? pts[0][1] : Number(funds(fin, book.initial)) / 100, points: pts };
}

// ---------- 收盘日志（电脑版 daily_close_log_102）----------
const shownC = (c, sign = false) => { let t = money(c); if (t.includes('.')) t = t.replace(/0+$/, '').replace(/\.$/, ''); if (t === '-0') t = '0'; return (sign && c > 0n ? '+' : '') + t; };
export const windText = (d) => (d > 0 ? '上风' + d + '口' : d < 0 ? '下风' + (-d) + '口' : '平衡0口');
export function closeSnapshot(view, date, note = '') {
  const c = view.current, pad = (n) => String(n).padStart(2, '0');
  const day = `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
  return { day, closed_at: date.toISOString(), balance: view.funds.toString(), diff: view.state.F, money_round: c.money_number, weighted_average: c.average === null ? null : String(c.average), note };
}
export function describeClose(today, yesterday) {
  const r = { ...today, previous_day: null, previous_balance: null, previous_wind: null, balance_change: null, hand_change: null, per_hand: null, relation: '—', explanation: '第一次收盘，保存真实账户余额和当前口差作为对比基准。' };
  if (!yesterday) return r;
  r.previous_day = yesterday.day; r.previous_balance = yesterday.balance; r.previous_wind = windText(yesterday.diff);
  const change = BigInt(today.balance) - BigInt(yesterday.balance); r.balance_change = shownC(change, true);
  let words = (change > 0n ? '真实资产增加' : change < 0n ? '真实资产减少' : '真实资产未变') + shownC(change < 0n ? -change : change) + '元';
  if (today.money_round !== yesterday.money_round) { r.explanation = words + '；资金回合已经切换，口数变化及每口均额不作跨回合比较。'; return r; }
  const hands = today.diff - yesterday.diff; r.hand_change = hands;
  words += '；庄闲差' + (hands > 0 ? '改善' : hands < 0 ? '恶化' : '不变') + Math.abs(hands) + '口';
  if (hands === 0) { r.explanation = words + '；口差没有变化，无法计算每口平均资金变化。'; return r; }
  const perC = new Q(change, BigInt(Math.abs(hands))).roundTo(0); r.per_hand = perC ? (perC > 0n ? '+' : '') + money(perC) : '0.00';
  words += '；每净变化1口对应资金盈亏' + r.per_hand + '元';
  if (today.weighted_average !== null && today.weighted_average !== undefined) { const ref = new Q(BigInt(today.weighted_average) * 100n, 1n), mag = new Q(change < 0n ? -change : change, BigInt(Math.abs(hands)));
    const cmp = mag.n * ref.d - ref.n * mag.d; r.relation = cmp > 0n ? '高于' : cmp < 0n ? '低于' : '等于'; words += '，' + r.relation + '当天加权均负' + today.weighted_average + '元'; }
  else words += '；当前加权均负无有效数字，暂不比较';
  if ((hands > 0 && change < 0n) || (hands < 0 && change > 0n)) words += '；注意：资产变化与口差方向不一致';
  r.explanation = words + '。余额变化包括存取款影响，本日志不自动将其认定为下注净盈利。'; return r;
}

// ---------- 统计：历史回合（round_rows）、流水（turnover_report）----------
export function roundRows(book) { const out = []; eachState(book, (s, valid) => { if (valid && s.W !== '') out.push({ W: s.W, X: s.X, Y: s.Y, Z: s.Z, AB: s.AB, AC: s.AC, AD: s.AD }); }); return out.reverse(); }
export function turnover(book, fromDay = '', toDay = '') {
  const pad = (n) => String(n).padStart(2, '0'), dayOf = (t) => { if (!t) return '日期未知'; const d = new Date(t * 1000); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
  let total = 0n, roundTotal = 0n, round = null, count = 0, positive = 0, roundCount = 0, range = 0n; const daily = new Map();
  eachState(book, (s, valid, ev) => {
    if (!valid) return; if (s.R !== round) { round = s.R; roundTotal = 0n; roundCount = 0; }
    const v = ev.b > 0n ? ev.b : 0n; total += v; roundTotal += v; if (v > 0n) positive++; roundCount++; count++;
    const day = dayOf(ev.t); if ((!fromDay || day >= fromDay) && (!toDay || day <= toDay)) { daily.set(day, (daily.get(day) || 0n) + v); range += v; }
  });
  return { total, roundTotal, round: round || 0, count, positive, roundCount, range, daily: [...daily.entries()].sort((a, b) => (a[0] < b[0] ? 1 : -1)) };
}
// 抽水统计（电脑版 commission_stats_164）：只算庄赢那一口实际扣掉的部分（注额 − 实得），按日期、按时段（停2小时算新时段）
const dayOfSec = (t) => { const d = new Date(t * 1000), z = (n) => String(n).padStart(2, '0'); return `${d.getFullYear()}-${z(d.getMonth() + 1)}-${z(d.getDate())}`; };
class Totals { constructor() { this.count = 0; this.amount = 0n; } add(c) { if (c > 0n) { this.count++; this.amount += c; } }
  view() { return { count: this.count, amount: money(this.amount), average: money(this.count ? new Q(this.amount, BigInt(this.count)).roundTo(0) : 0n) }; } }
export function commissionStats(book, nowSec = Date.now() / 1000) {
  const total = new Totals(), undated = new Totals(), days = new Map(); let session = new Totals(), lastAt = null;
  eachState(book, (s, valid, ev) => {
    if (!valid) return;   // 电脑版 commission_stats_164：每个有效口都登记日期和时段，闲口／只打闲金额为0
    const stake = ev.b || 0n, profit = s.D || 0n, value = ev.a === 'B' && (book.direction !== 'P' || (BX568 && ev.bx)) && stake > 0n && profit > 0n && stake > profit ? stake - profit : 0n;
    total.add(value); if (!ev.t) { undated.add(value); return; }
    const day = dayOfSec(ev.t); if (!days.has(day)) days.set(day, new Totals()); days.get(day).add(value);
    if (lastAt === null || ev.t - lastAt >= 7200 || ev.t < lastAt) session = new Totals(); session.add(value); lastAt = ev.t;
  });
  const active = lastAt !== null && nowSec - lastAt < 7200;
  return { total: total.view(), undated: undated.view(), days: [...days.entries()].sort((a, b) => (a[0] < b[0] ? 1 : -1)).map(([d, v]) => [d, v.view()]), session: active ? session.view() : new Totals().view(), active, last_at: lastAt };
}
// 流水分期（电脑版 turnover_periods）：每一口按录入时间归入当时进行中的流水期；只统计注额，不参与任何计算
export function turnoverPeriods(book) { const ps = book.notes?.periods; return ps && ps.length ? ps : [{ id: 'p1', name: '第1期', start: 0, end: null }]; }
export function turnoverByPeriod(book, period = null, fromDay = '', toDay = '') {
  const periods = turnoverPeriods(book), totals = new Map(periods.map((p) => [p.id, 0n])); let total = 0n, selected = 0n, unknown = 0n, count = 0, first = null, last = null; const daily = new Map();
  const pidOf = (t) => { if (!t) return null; for (const p of periods) if (t >= p.start && (p.end === null || t < p.end)) return p.id; return periods[0].id; };
  eachState(book, (s, valid, ev) => {
    if (!valid) return; const v = ev.b > 0n ? ev.b : 0n, pid = pidOf(ev.t), day = ev.t ? dayOfSec(ev.t) : null;
    total += v; if (pid) totals.set(pid, totals.get(pid) + v); if (!day) unknown += v;
    if (period !== null && pid !== period) return; if ((fromDay || toDay) && !day) return; if (day && ((fromDay && day < fromDay) || (toDay && day > toDay))) return;
    selected += v; count++; if (day) { first = first === null || day < first ? day : first; last = last === null || day > last ? day : last; }
    const k = day || '日期未知'; daily.set(k, (daily.get(k) || 0n) + v);
  });
  const begin = fromDay || first, finish = toDay || last, days = begin && finish && begin <= finish ? Math.round((Date.parse(finish) - Date.parse(begin)) / 86400000) + 1 : 0;
  return { total, selected, unknown, count, periods: periods.map((p) => ({ ...p, total: totals.get(p.id) })), active: periods.find((p) => p.end === null)?.id,
    daily: [...daily.entries()].sort((a, b) => (a[0] < b[0] ? 1 : -1)), start: begin || '未知', end: finish || '未知', days };
}
// 自检（电脑版 health_check.check_database 的同类检查，只读、不修复）：逐口重算后核对
export function selfCheck(book, engine) {
  const t0 = Date.now(), st = book.store, out = [], dir = book.direction === 'P' ? 'P' : 'B';
  let ids = true; for (let i = 1; i < st.length; i++) if (!(st.id[i] > st.id[i - 1])) { ids = false; break; }
  out.push({ test: '账本记录完整、编号连续递增', passed: ids && st.length >= 0 });
  let valid = 0, banker = 0, total = 0n, cash = 0n, perHand = true, seq = true, cum = true;
  const fin = eachState(book, (s, ok, ev) => {
    if (ev.u != null) cash += big(ev.u);
    if (ok) { const a = String(ev.a).toUpperCase(), bet = ev.b > 0n ? ev.b : 0n, banked = dir === 'B' && ev.side !== 'P';
      const ob = dir === 'P' ? 'B' : 'P', bxh = BX568 && ev.bx;   // 568：买另一边那口按另一边算
      const expect = bxh ? (a === ob ? (dir === 'P' ? (bet * 95n + 50n) / 100n : bet) : -bet) : a === dir ? (banked ? (bet * 95n + 50n) / 100n : bet) : -bet; perHand = perHand && s.D === expect && s.E === a; total += s.D; valid++; banker += (bxh && !KS627 ? (a === ob ? dir : ob) : a) === 'B' ? 1 : 0; }
    seq = seq && s.S === valid; cum = cum && s.J === banker && s.K === 2 * banker - valid && s.L === total && s.V === cash;
  });
  out.push({ test: '当前容量与最终状态', passed: fin.S === valid && valid <= RECORD_LIMIT });
  out.push({ test: '有效记录数、庄闲数与逐口全局序号', passed: seq && fin.J === banker && fin.K === 2 * banker - valid });
  out.push({ test: '逐口累计资金与历史统计', passed: cum });
  out.push({ test: '逐口95%收益、100%亏损与累计盈亏', passed: perHand && total === fin.L });
  out.push({ test: '资金存取累计', passed: cash === fin.V });
  const last = Math.max(st.length ? st.lastId() : 0, (book.nextId || 1) - 1), okAnchor = (a) => Number.isInteger(a) && a >= 0 && a <= last;
  out.push({ test: '虚拟追加金额与挂靠位置', passed: (book.virtual || []).every((v) => v.amount !== 0n && okAnchor(v.anchor)) && (book.resets || []).every((r) => okAnchor(r.anchor)) && (book.closes || []).every((c) => okAnchor(c.anchor)) });
  if (engine) { const fresh = new Engine(book).catchUp().view(), cur = engine.view(), key = (v) => JSON.stringify([v.state, v.funds, v.current.average, v.current.money_rounds.length, v.virtual.combined_profit, v.max_assets], (k, x) => (typeof x === 'bigint' ? String(x) : x));
    out.push({ test: '逐口增量计算与整本重算一致', passed: key(fresh) === key(cur) }); }
  return { status: out.every((x) => x.passed) ? 'passed' : 'failed', checks: out, valid_count: fin.S, funds: funds(fin, book.initial), seconds: (Date.now() - t0) / 1000 };
}
// ---------- 盈亏整理（电脑版 pnl_organizer：只整理显示，不碰账本）----------
// rows：全部有效口 [{ id, count, profit（分） }]；st：{ hidden:[], order:[], overrides:{id:'金额'}, roundModes:{口号:模式} }
export const ORG_MODES = ['normal', 'win_top', 'loss_top'];
export function orgParse(raw) { const t = String(raw ?? '').trim().replace(/,/g, ''); const m = /^([+-]?)(\d*)(?:\.(\d*))?$/.exec(t); if (!m || (m[2] === '' && (m[3] ?? '') === '')) throw Error('请输入有效的数字，例如 +90 或 -50'); const f = m[3] || ''; const q = new Q(BigInt((m[1] === '-' ? '-' : '') + (m[2] || '0') + f), 10n ** BigInt(f.length)); return q; }
export function orgOrdered(rows, hidden = [], order = [], overrides = {}) {
  const hid = new Set(hidden.map(String)), seen = new Set(), eligible = [], tenth = new Q(1n, 10n);
  for (const r of rows) { const rid = String(r.id), ov = Object.prototype.hasOwnProperty.call(overrides, rid); const amt = ov ? orgParse(overrides[rid]) : Q.cents(r.profit);
    if ((amt.abs().le(tenth) && !ov && !r.mk) || hid.has(rid) || seen.has(rid)) continue;   /* 523：打0／0.1的口记成±0.1，要列出来 */ seen.add(rid); eligible.push([rid, amt]); }
  const by = new Map(eligible), kept = [], used = new Set();
  for (const x of order) { const rid = String(x); if (by.has(rid) && !used.has(rid)) { kept.push([rid, by.get(rid)]); used.add(rid); } }
  return kept.concat(eligible.filter(([rid]) => !used.has(rid)));
}
export function orgSort(entries, mode = 'normal') {
  if (!ORG_MODES.includes(mode)) throw Error('unknown organizer display mode: ' + mode); const cur = entries.slice(); if (mode === 'normal') return cur;
  const wins = cur.filter((e) => e[1].sign() > 0), losses = cur.filter((e) => e[1].sign() < 0), zeros = cur.filter((e) => e[1].sign() === 0);
  if (mode === 'win_top') return [...wins.slice().sort((a, b) => a[1].cmp(b[1])), ...losses.slice().sort((a, b) => b[1].abs().cmp(a[1].abs())), ...zeros];
  return [...zeros, ...losses.slice().sort((a, b) => a[1].abs().cmp(b[1].abs())), ...wins.slice().sort((a, b) => b[1].cmp(a[1]))];
}
export function orgSortSelected(entries, selected, mode = 'win_top') {
  const cur = entries.slice(), sel = new Set(selected.map(String)), slots = []; cur.forEach(([rid], i) => { if (sel.has(String(rid))) slots.push(i); });
  if (slots.length < 2) return cur; const picked = orgSort(slots.map((i) => cur[i]), mode); slots.forEach((i, k) => { cur[i] = picked[k]; }); return cur;
}
export function orgMoved(entries, dragged, target) {
  const e = entries.slice(), ids = e.map(([rid]) => rid); dragged = String(dragged); target = String(target);
  if (!ids.includes(dragged) || !ids.includes(target) || dragged === target) return e;
  const start = ids.indexOf(dragged), end = ids.indexOf(target), item = e.splice(start, 1)[0]; ids.splice(start, 1); e.splice(ids.indexOf(target) + (start < end ? 1 : 0), 0, item); return e;
}
// 329/331：盈亏整理自动消数。按时间顺序一口一口进来，每进一口就看整列：
// 在“有赢能消掉的输”里挑最大的那笔输，配上大于等于它、又最接近它的那笔赢，两笔一起删掉；直到没有能消的为止。
// 铁规矩：赢必须大于或等于输才消；512：取消赢额的两倍上限。331：打庄赢比大小按下注金额（打100赢实收95，当100比）；
// 消掉后因抽水少收的钱（输 − 实收）加到剩下输里最小的那笔；没有输就从剩下赢里最大的那笔减掉；都空了就不管。
// rows：[{ id, profit（实收，分）, bet（下注，分，可无）}]。返回 { paired: [被消掉的 id], adj: { id: 调整后金额 } }。
// 402：fixed = 点 × 删除那一刻已经消好的金额（抽水差额加过去的），当作原始金额继续参加配对；打庄赢照旧按下注金额比（减去已经扣掉的差额）。
// 439：结果跟原来逐口算完全一样，只是记住算到哪一口——新记一口时只接着算新的那一口（以前每次刷新从头算全部，口数多了很卡）
let ORG_PC = null;
export const ORGM614 = true;   // 614：盈亏整理删除合并同步（setNotes 里合并删除名单 + 新操作 orgPatch）。改 false 回到613
const orgRowSig = (h, r) => { const t = String(r.id) + ',' + String(r.profit) + ',' + String(r.bet ?? ''); for (let i = 0; i < t.length; i++) h = (Math.imul(h, 31) + t.charCodeAt(i)) | 0; return h; };
export function orgPair(rows, hidden = [], overrides = {}, fixed = {}, pref = {}) {   // 433：pref＝{赢的那口id: 要消的输额id}——消数那口赢了，优先消标着的那一笔（赢≥那笔就消），消不了再按原规则
  const has = (o, k) => Object.prototype.hasOwnProperty.call(o, k), key = JSON.stringify([hidden, overrides, fixed, pref]);
  let wins = [], losses = [], paired = [], touched = new Set(), start = 0, sig = 7;
  if (ORG_PC && ORG_PC.key === key && ORG_PC.n <= rows.length) { let h = 7; for (let i = 0; i < ORG_PC.n; i++) h = orgRowSig(h, rows[i]);
    if (h === ORG_PC.sig) { const c = ORG_PC.st; wins = c.wins.map((o) => ({ ...o })); losses = c.losses.map((o) => ({ ...o })); paired = c.paired.slice(); touched = new Set(c.touched); start = ORG_PC.n; sig = h; } }
  const hid = new Set(hidden.map(String));
  const pair = (bl, bw) => { const L = losses[bl], Wn = wins[bw], gap = L.net.sub(Wn.net); paired.push(L.id, Wn.id); losses.splice(bl, 1); wins.splice(bw, 1);
      if (gap.sign() > 0) {   // 523：真赢自动消输的差额照旧加到最小那笔真输上，不加到0.1上
        if (losses.some((x) => !x.mk)) { let k = -1; losses.forEach((x, i) => { if (!x.mk && (k < 0 || x.net.lt(losses[k].net))) k = i; }); losses[k].net = losses[k].net.add(gap); touched.add(losses[k].id); }
        else if (wins.some((x) => !x.mk)) { let k = -1; wins.forEach((x, i) => { if (!x.mk && (k < 0 || x.net.gt(wins[k].net))) k = i; }); const w = wins[k]; w.net = w.net.sub(gap); w.cmp = w.cmp.sub(gap); touched.add(w.id); if (w.net.sign() <= 0) { paired.push(w.id); wins.splice(k, 1); } }
      } };
  for (let ri = start; ri < rows.length; ri++) { const r = rows[ri]; sig = orgRowSig(sig, r); const rid = String(r.id); if (hid.has(rid)) continue; const ov = has(overrides, rid), fx = !ov && has(fixed, rid); const amt = ov ? orgParse(overrides[rid]) : fx ? orgParse(fixed[rid]) : Q.cents(r.profit);
    if (!amt.sign()) continue; const mk = !!r.mk && amt.abs().eq(new Q(1n, 10n));   // 523：还是0.1的那一笔只跟0.1互消
    if (amt.sign() > 0) { let bet = !ov && r.bet != null ? Q.cents(r.bet < 0n ? -r.bet : r.bet) : amt; if (fx && r.bet != null) bet = bet.sub(Q.cents(r.profit).sub(amt)); wins.push({ id: rid, net: amt, cmp: bet.gt(amt) ? bet : amt, mk });
      if (pref && has(pref, rid)) { const li = losses.findIndex((l) => l.id === String(pref[rid])); if (li >= 0 && !losses[li].mk && !mk && !wins[wins.length - 1].cmp.lt(losses[li].net)) pair(li, wins.length - 1); } } else losses.push({ id: rid, net: amt.abs(), mk });
    for (;;) { let bl = -1, bw = -1;
      losses.forEach((l, i) => { if (bl >= 0 && !l.net.gt(losses[bl].net)) return; let w = -1; wins.forEach((x, j) => { if (x.mk === l.mk && !x.cmp.lt(l.net) && (w < 0 || x.cmp.lt(wins[w].cmp))) w = j; }); if (w >= 0) { bl = i; bw = w; } });
      if (bl < 0) break; pair(bl, bw); } }
  ORG_PC = { key, n: rows.length, sig, st: { wins: wins.map((o) => ({ ...o })), losses: losses.map((o) => ({ ...o })), paired: paired.slice(), touched: [...touched] } };
  const adj = {}; for (const x of [...wins, ...losses.map((l) => ({ id: l.id, net: l.net.neg() }))]) if (touched.has(x.id)) adj[x.id] = decimalText(x.net);
  return { paired, adj };
}
// 电脑版 PnlOrganizer._recalculate：返回每一行（按行 id）显示哪一格、分隔线位置
export function orgLayout(rows, st = {}, sortMode = 'normal', natural = false) {
  const entries = orgOrdered(rows, st.hidden || [], natural ? [] : st.order || [], st.overrides || {});
  const rm = st.roundModes || {}, bounds = Object.keys(rm).map(Number).sort((a, b) => a - b), groups = new Map(), pos = new Map(), dividers = new Map(), successors = new Map();
  const bis = (c) => { let lo = 0, hi = bounds.length; while (lo < hi) { const m = (lo + hi) >> 1; if (bounds[m] < c) lo = m + 1; else hi = m; } return lo; };
  let prior = null;
  for (const r of rows) { const c = Number(r.count || 0), rid = String(r.id), g = bis(c); if (!groups.has(g)) groups.set(g, []); groups.get(g).push(rid); pos.set(rid, g);
    if (prior !== null && rm[prior] !== undefined) successors.set(prior, rid); if (rm[c] !== undefined) dividers.set(rid, [c, false]); prior = c; }
  const cells = new Map(), ids = rows.map((r) => String(r.id)); let display = [];
  if (sortMode !== 'normal') { display = orgSort(entries, sortMode); ids.slice(ids.length - display.length).forEach((id, k) => cells.set(id, display[k])); return { entries, display, cells, dividers, successors }; }
  const byGroup = new Map(); for (const e of entries) { const g = pos.get(e[0]); if (!byGroup.has(g)) byGroup.set(g, []); byGroup.get(g).push(e); }
  for (const [g, rids] of [...groups.entries()].sort((a, b) => a[0] - b[0])) {
    const boundary = g ? bounds[g - 1] : null, mode = g && !natural ? rm[boundary] : 'normal'; let es = byGroup.get(g) || [];
    if (mode === 'original') { const amt = new Map(es); es = rids.filter((x) => amt.has(x)).map((x) => [x, amt.get(x)]); } else es = orgSort(es, mode);
    display.push(...es);
  }
  ids.slice(ids.length - display.length).forEach((id, k) => cells.set(id, display[k]));
  const slots = [...cells.entries()];
  bounds.forEach((b, index) => { const first = slots.find(([, [rid]]) => (pos.get(rid) || 0) > index); if (!first) return; for (const [k, m] of [...dividers]) if (m[0] === b) dividers.delete(k); dividers.set(first[0], [b, true]); });
  return { entries, display, cells, dividers, successors };
}
// 流水导出（电脑版 turnover_report.report / turnover_periods.dated_report 的 CSV 列）
const csvCell = (v) => { const t = String(v); return /[",\r\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t; };
export function turnoverDetailCsv(book) {
  const lines = [['全局口数', '庄闲结果', '回合号', '本口流水', '本回合累计流水', '历史累计流水'].join(',')]; let total = 0n, rt = 0n, round = null;
  eachState(book, (s, valid, ev) => { if (!valid) return; if (s.R !== round) { round = s.R; rt = 0n; } const v = ev.b > 0n ? ev.b : 0n; total += v; rt += v; lines.push([s.S, String(ev.a).toUpperCase(), s.R, money(v), money(rt), money(total)].map(csvCell).join(',')); });
  return '\ufeff' + lines.join('\r\n') + '\r\n';
}
export function turnoverDatedCsv(book, period = null, fromDay = '', toDay = '') {
  const periods = turnoverPeriods(book), names = new Map(periods.map((p) => [p.id, p.name])); let selected = 0n;
  const pidOf = (t) => { if (!t) return null; for (const p of periods) if (t >= p.start && (p.end === null || t < p.end)) return p.id; return periods[0].id; };
  const lines = [['日期', '录入时间（UTC）', '流水期', '全局口数', '庄闲', '注额流水', '所选范围累计流水'].join(',')];
  eachState(book, (s, valid, ev) => {
    if (!valid) return; const v = ev.b > 0n ? ev.b : 0n, pid = pidOf(ev.t), day = ev.t ? dayOfSec(ev.t) : null;
    if (period !== null && pid !== period) return; if ((fromDay || toDay) && !day) return; if (day && ((fromDay && day < fromDay) || (toDay && day > toDay))) return;
    selected += v; lines.push([day || '日期未知', ev.t ? new Date(ev.t * 1000).toISOString() : '未知', pid ? names.get(pid) : '日期未知', s.S, String(ev.a).toUpperCase(), money(v), money(selected)].map(csvCell).join(','));
  });
  return '\ufeff' + lines.join('\r\n') + '\r\n';
}
// 227：B/P 表选中区间统计（电脑版 interval_selection.summarize / report，只读，不改账本）
// 金额显示照 Python f'{Decimal:,.2f}'：先按 28 位有效数字算，再四舍六入五成双到分，千位加逗号
export function money2(q) {
  if (q === null || q === undefined) return '—';
  q = dec28(Q.of(q)); const n = q.n * 100n, d = q.d, neg = n < 0n, a = neg ? -n : n; let i = a / d; const r = a - i * d;
  if (2n * r > d || (2n * r === d && i % 2n === 1n)) i += 1n;
  const s = (i / 100n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + String(i % 100n).padStart(2, '0');
  return (neg && i ? '-' : '') + s;
}
export function intervalSummary(rows) {   // rows：{ id, count, profit（分） }
  if (!rows.length) throw Error('请先在B/P表中选择至少一口');
  const unique = new Map(rows.map((r) => [r.id, r])), ordered = [...unique.values()].sort((a, b) => a.count - b.count);
  const values = ordered.map((r) => BigInt(r.profit)), wins = values.filter((v) => v > 0n), losses = values.filter((v) => v < 0n);
  const sum = (a) => a.reduce((x, y) => x + y, 0n), total = sum(values), avg = (a) => (a.length ? Q.cents(sum(a)).div(BigInt(a.length)) : null);
  return { start: ordered[0].count, end: ordered[ordered.length - 1].count, count: values.length, profit: total,
    win_count: wins.length, win_total: sum(wins), win_average: avg(wins), loss_count: losses.length, loss_total: sum(losses), loss_average: avg(losses),
    mean: Q.cents(total).div(BigInt(values.length)), other_count: values.length - wins.length - losses.length,
    is_contiguous: values.length === ordered[ordered.length - 1].count - ordered[0].count + 1, ids: ordered.map((r) => r.id) };
}
export function intervalReport(s) {
  const m = (v) => (v === null ? '—' : money2(typeof v === 'bigint' ? Q.cents(v) : v));
  return `选中口数：${s.count}（第${s.start}—${s.end}口）` + (s.is_contiguous ? '' : '\n含非连续选择：只统计蓝色选中记录') +
    `\n区间真实净盈亏：${m(s.profit)}\n盈利：${s.win_count}口　合计 +${m(s.win_total)}\n平均每赢一口：+${m(s.win_average)}` +
    `\n亏损：${s.loss_count}口　合计 ${m(s.loss_total)}\n平均每输一口：${m(s.loss_average)}\n所有选中每口平均净盈亏：${m(s.mean)}\n持平：${s.other_count}口`;
}
export function exportHistoryCsv(book) {   // 电脑版 export_history 同样的列
  const lines = [['事件序号', '全局有效口数', book.direction === 'P' ? '记号（B=闲赢，P=庄输）' : '庄闲（B=庄，P=闲）', '本口盈亏', '所属回合', '本回合差', '历史差', '历史盈亏', '累计资金存取'].join(',')];
  eachState(book, (s, valid, ev) => { if (!valid) return; const E = book.direction === 'P' ? (s.E === 'B' ? 'P' : 'B') : s.E, flip = book.direction === 'P' ? -1 : 1;
    lines.push([ev.id, s.S, E, money(s.D), s.R, s.F * flip, s.K * flip, money(s.L), money(s.V)].join(',')); });
  return '﻿' + lines.join('\r\n') + '\r\n';
}

// ---------- 导入电脑版（226）：把电脑版备份/历史表格里读出的数据生成网页版账本 ----------
export function bookFromImport(data, mode) {
  const b = newBook(mode); let order = 0;
  if (data.initial != null) b.initial = BigInt(data.initial);
  if (data.goal != null) b.goal = BigInt(data.goal);
  if (data.goalHis != null) b.goalHis = BigInt(data.goalHis);
  if (data.recoveryRate) b.recoveryRate = String(data.recoveryRate);
  if (data.clockRate) b.clockRate = String(data.clockRate); if (data.clockBounds?.length) b.clockBounds = data.clockBounds.map((x) => ({ end: Number(x.end), rate: String(x.rate) })); if (data.wageSegs?.length) b.wageSegs = data.wageSegs.map((x) => ({ after: Number(x.after), rate: String(x.rate) }));
  if (data.avgObserved && Object.keys(data.avgObserved).length) b.avgObserved = { ...data.avgObserved };
  if (data.tiers && data.tiers.current && data.tiers.history) b.tiers = { current: data.tiers.current.map(String), history: data.tiers.history.map(String) };
  const winSide = mode === 'P' ? 'P' : 'B';
  for (const e of data.events) {
    let amt = e.amt, k = e.k;
    if (amt == null) {   // 历史表格：按盈亏推回注额（庄赢×0.95四舍五入到分；闲赢×1；输＝注额）
      if (data.csvMirrored && mode === 'P') k = k === 'B' ? 'P' : 'B';
      const pnl = BigInt(e.pnl);
      if (pnl < 0n) amt = Number(-pnl);
      else if (k !== winSide || pnl === 0n) amt = Number(pnl < 0n ? -pnl : 0n);
      else if (winSide === 'P') amt = Number(pnl);
      else { let s = (pnl * 100n + 47n) / 95n; for (const c of [s - 1n, s, s + 1n]) if (c >= 0n && (c * 95n + 50n) / 100n === pnl) { s = c; break; } amt = Number(s); }
    }
    b.store.push({ id: e.id, k, amt, flag: e.flag, t: e.t || 0, src: e.src === undefined ? 0 : SRC_CODE(e.src) });
  }
  b.nextId = (b.store.length ? b.store.lastId() : 0) + 1;
  const ids = new Set(Array.from(b.store.id.subarray(0, b.store.length)));
  const sorted = Array.from(ids).sort((x, y) => x - y);
  const fix = (a) => { if (a === 0 || ids.has(a)) return a; let lo = 0, hi = sorted.length; while (lo < hi) { const m = (lo + hi) >> 1; if (sorted[m] < a) lo = m + 1; else hi = m; } return lo ? sorted[lo - 1] : 0; };
  const b9 = [];
  for (const it of data.timeline || []) {
    const anchor = fix(it.anchor); order++;
    if (it.kind === 'addition') b.virtual.push({ id: 'v' + order, anchor, amount: BigInt(it.value), t: 0, order });
    else if (it.kind === 'reset') b.resets.push({ anchor, order });
    else if (it.kind === 'money_close') b.closes.push({ anchor, at: anchor, order });
    else if (it.kind === 'auto_target') b.autoTargets.push({ anchor, amount: BigInt(it.value), order });
    else if (it.kind === 'reserve_budget') (b.reserves = b.reserves || []).push({ anchor, amount: BigInt(it.value), order });
    else if (it.kind === 'auto_switch') { if (!b._sw) { b._sw = 1; b.autoSwitch = []; } b.autoSwitch.push({ anchor, enabled: !!it.value, order }); }
    else if (it.kind === 'b9') b9.push({ anchor, enabled: it.value.enabled, stake: BigInt(it.value.stake), order });
  }
  if (b9.length) b.b9 = b9;
  if (b._sw) delete b._sw; else upgrade240(b, true);   // 221 及以前的电脑版备份：照电脑版240第一次打开时那样，从最后一口起关闭自动追加
  if (data.avgRealSince != null) b.avgRealSince = data.avgRealSince;
  b._order = order; b.notes = { ...(b.notes || {}), imported: { at: Math.floor(Date.now() / 1000), from: data.kind || 'desktop', version: data.version || '' } };
  return b;
}

// 235：电脑版 indicator_alerts_205（指标切换提醒、布林线上下轨提醒）与 strength_panel.fusion_watch_messages（连错提醒）
export function bollingerZone(tail) {   // 与K线图同样的20个收盘价、两倍总体标准差
  if (tail.length < 20) return 0; let close = 0; const closes = [];
  for (const r of tail.slice(-20)) { close += r === 'B' ? 1 : -1; closes.push(close); }
  let sum = 0, sq = 0; for (const v of closes) { sum += v; sq += v * v; } const average = sum / 20, deviation = Math.sqrt(Math.max(0, sq / 20 - average * average));
  if (close <= average - 2 * deviation) return -1; return close > average + 2 * deviation ? 1 : 0;
}
// 364：布林线超卖计数（与K线图同样的 BOLL(20,2)：收盘价 ≤ 下轨 = 超卖）。只提示，不进任何计算。
// 超卖那一口之后的下一口买庄：输（出闲）= 超卖未成功，次数＋1；赢（出庄）= 反弹成功，次数归零。symbols 用 klineSymbols（0.2 不算一口）。
export function oversoldTrack(symbols) {
  const n = symbols.length, os = new Uint8Array(n), marks = new Map(), closes = new Float64Array(n); let close = 0, bs = 0, bq = 0;
  for (let i = 0; i < n; i++) {
    close += symbols[i] === 'B' ? 1 : -1; closes[i] = close;
    if (i >= 20) { const o = closes[i - 20]; bs -= o; bq -= o * o; } bs += close; bq += close * close;
    if (i >= 19) { const m = bs / 20, sg = Math.sqrt(Math.max(0, bq / 20 - m * m)); if (close <= m - 2 * sg + 1e-9) os[i] = 1; }
  }
  // 436：超卖时先等，不马上买；出庄那一口的上一口（闲）还在超卖 → 出庄这一口就是买点，下一口买庄。出庄前超卖已经消失就作废，等下一次。
  const sig = new Uint8Array(n), sb = new Uint8Array(n); { const st = new StrengthTracker(); for (let i = 0; i < n; i++) { st.consume(symbols[i]); if (i >= 1 && symbols[i] === 'B' && symbols[i - 1] === 'P' && os[i - 1]) { sig[i] = 1; sb[i] = st.count >= 20 && st.double_signal === 1 ? 1 : 0; } } }   // 509：sb＝那一口双六庄强（买庄），否则买闲
  let count = 0, lastIdx = -1, lastOk = false;
  for (let i = 1; i < n; i++) { if (!sig[i - 1]) continue; lastIdx = i; if (symbols[i] === (sb[i - 1] ? 'B' : 'P')) {   /* 509：庄强买庄出庄＝成功，其他买闲出闲＝成功 */ count = 0; lastOk = true; marks.set(i, 0); } else { count++; lastOk = false; marks.set(i, count); } }
  return { n, os, sig, sb, marks, count, now: n > 0 && !!sig[n - 1], wait: n > 0 && !!os[n - 1] && symbols[n - 1] === 'P', lastIdx, lastOk };
}
export const ALERT_NAMES = ['庄闲强弱', 'LSI60', 'CHOP', '翻牌率', '布林线下轨', '布林线上轨'];
const ALERT_LABELS = [['庄强', '闲强'], ['偏庄', '偏闲'], ['长路', '短路'], ['长路', '短路']], BOLL_NOTICES = ['下轨超卖｜等出庄，庄强买庄、闲强买闲', '强势突破上轨｜下一口买第二个庄'];
// 393：布林线上轨强势突破只认闲后第一口庄（前面几口闲都可以，和局不算）；第二口、第三口及以上连庄才突破的一律过滤，不提示、不响
export function upperFirstBanker(tail) { const t = String(tail || ''); return t.length >= 2 && t[t.length - 1] === 'B' && t[t.length - 2] === 'P'; }
export class TransitionTracker {   // road 用 (口数, 滚动校验, 最后21口) 代替整条字符串，判断规则相同
  constructor() { this.road = null; this.mode = null; this.last = [0, 0, 0, 0]; this.zone = 0; }
  update(road, mode, states, boll = [false, false]) {
    const zone = boll[0] || boll[1] ? bollingerZone(road.tail) : 0, old = this.road; let events = [];
    const same = old && road.count === old.count && road.rh === old.rh, next = old && road.count === old.count + 1 && road.rh === ((Math.imul(old.rh, 31) + road.tail.charCodeAt(road.tail.length - 1)) >>> 0);
    if (old === null || this.mode !== mode || !(same || next)) this.last = [...states];
    else if (same) return [];
    else {
      states.forEach((st, i) => { if (!st) return; const o = this.last[i]; if (o && o !== st) { const nm = ALERT_LABELS[i]; events.push([i, nm[o === 1 ? 0 : 1] + ' → ' + nm[st === 1 ? 0 : 1], st]); } this.last[i] = st; });
      if (zone !== this.zone && zone) { const k = zone === -1 ? 0 : 1; if (boll[k] && road.tail.slice(-1) === (k === 0 ? 'P' : 'B') && (k === 0 || upperFirstBanker(road.tail))) events.push([4 + k, BOLL_NOTICES[k], zone]); }
    }
    this.zone = zone; this.road = { count: road.count, rh: road.rh, tail: road.tail }; this.mode = mode; return events;
  }
}
export function fusionWatch(sv) {   // 只看85融合：庄强、闲强各自连错5次以上
  const out = [], nw = sv.fusion_new_signal || 0;
  for (const [side, name] of [[1, '庄强'], [-1, '闲强']]) { const m = sv.fusion_cycles[side].consecutive_wrong; if (m < 5) continue; out.push(`${name}连错${m}次${nw === side ? '｜新信号已出现，下一有效口待验证' : '｜等待下次新信号'}`); }
  return out;
}

// ---------- 235：电脑版 stock_kline_engine 其余只读指标（只画图，不进任何计算）----------
// boll_double60_90 买卖信号箭头、auto_wave_fib_96 小浪/大浪、rebound_channel_97 支撑压力、CHOP/LSI 副图、双六庄闲强弱、拍拍连
export class ZigZag {
  constructor(reversal) { this.reversal = reversal; this.pivots = []; this.times = []; this.direction = 0; this.hp = 0; this.lp = 0; this.hi = -1; this.li = -1; }
  _rec(index, price, at, kind) { const l = this.pivots[this.pivots.length - 1]; if (l && l.index === index) return; this.pivots.push({ index, price, confirmed_at: at, kind }); this.times.push(at); }
  append(price, index) {
    const d = this.reversal;
    if (this.direction === 0) {
      if (price >= this.lp + d) { this._rec(this.li, this.lp, index, 'low'); this.direction = 1; this.hp = price; this.hi = index; }
      else if (price <= this.hp - d) { this._rec(this.hi, this.hp, index, 'high'); this.direction = -1; this.lp = price; this.li = index; }
      else { if (price > this.hp) { this.hp = price; this.hi = index; } if (price < this.lp) { this.lp = price; this.li = index; } }
    } else if (this.direction === 1) {
      if (price > this.hp) { this.hp = price; this.hi = index; } else if (this.hp - price >= d) { this._rec(this.hi, this.hp, index, 'high'); this.direction = -1; this.lp = price; this.li = index; }
    } else if (price < this.lp) { this.lp = price; this.li = index; } else if (price - this.lp >= d) { this._rec(this.li, this.lp, index, 'low'); this.direction = 1; this.hp = price; this.hi = index; }
  }
  segmentAt(i) { let lo = 0, hi = this.times.length; while (lo < hi) { const m = (lo + hi) >> 1; if (this.times[m] <= i) lo = m + 1; else hi = m; } return lo >= 2 ? [this.pivots[lo - 2], this.pivots[lo - 1]] : null; }
}
class ReboundChannel {
  constructor() { this.closes = []; this.events = { support: [], resistance: [] }; this.last = { support: null, resistance: null }; }
  append(close) {
    const i = this.closes.length, o = 3; this.closes.push(close); const pi = i - o; if (pi < o) return;
    let mn = Infinity, mx = -Infinity; for (let j = pi - o; j <= pi + o; j++) { const v = this.closes[j]; if (v < mn) mn = v; if (v > mx) mx = v; } const c = this.closes[pi];
    for (const [kind, cond] of [['support', c === mn], ['resistance', c === mx]]) { if (!cond) continue; const pv = this.last[kind]; this.last[kind] = [pi, c]; if (pv && pv[0] === pi - 1 && pv[1] === c) continue; this.events[kind].push([i, c]); }
  }
  levelsAt(ci) {
    if (!(ci >= 0 && ci < this.closes.length)) return { support: [], resistance: [] }; const cur = this.closes[ci];
    const counts = (kind) => { const m = new Map(); for (const [t, v] of this.events[kind]) { if (t > ci) break; m.set(v, (m.get(v) || 0) + 1); } return m; };
    const cluster = (m) => { const out = []; let g = []; const flush = () => { const t = g.reduce((a, x) => a + x[1], 0); out.push([g.reduce((a, x) => a + x[0] * x[1], 0) / t, t]); };
      for (const [pr, q] of [...m.entries()].sort((a, b) => a[0] - b[0])) { if (!q) continue; if (g.length && pr - g[0][0] > 1) { flush(); g = []; } g.push([pr, q]); } if (g.length) flush(); return out; };
    const low = cluster(counts('support')).filter((x) => x[0] < cur), high = cluster(counts('resistance')).filter((x) => x[0] > cur);
    low.sort((a, b) => (cur - a[0]) - (cur - b[0]) || b[1] - a[1]); high.sort((a, b) => (a[0] - cur) - (b[0] - cur) || b[1] - a[1]);
    return { support: low.slice(0, 2), resistance: high.slice(0, 2) };
  }
}
function klineExtras(k) {
  const n = k.count, st = new StrengthTracker(), pm = new PatternModels();
  Object.assign(k, { chop: new Float64Array(n), lsi: new Float64Array(n), lsiS: new Int8Array(n), lsi60: new Float64Array(n), lsi60S: new Int8Array(n), pat: new Int8Array(n), conf: new Int8Array(n), dmark: null,
    major: new ZigZag(5), minor: new ZigZag(3), rebound: new ReboundChannel() });
  const near = (j, up) => { if (j < 19) return false; const mid = k.bbMid[j], edge = up ? k.bbUp[j] : k.bbLow[j]; if (!(Number.isFinite(mid) && Number.isFinite(edge))) return false; const dist = Math.abs(edge - mid); if (dist < 1e-9) return false; return up ? k.highs[j] >= edge - 0.25 * dist : k.lows[j] <= edge + 0.25 * dist; };
  const walking = (i, up) => { if (i < 23) return false; if (k.symbols[i] !== (up ? 'B' : 'P')) return false; const mid = k.bbMid[i]; if (up && k.closes[i] < mid) return false; if (!up && k.closes[i] > mid) return false; let c = 0; for (let j = i - 4; j <= i; j++) c += near(j, up) ? 1 : 0; return c >= 3; };
  const zig = (i) => { if (i < 23) return false; const signs = []; let nr = 0; for (let j = i - 4; j <= i; j++) { const mid = k.bbMid[j], u = k.bbUp[j], l = k.bbLow[j]; if (![mid, u, l].every(Number.isFinite)) return false; const span = Math.max((u - l) / 2, 1e-9), dp = k.closes[j] - mid; if (Math.abs(dp) <= span / 3) nr++; signs.push(dp > 0 ? 1 : dp < 0 ? -1 : 0); }
    let cr = 0; for (let j = 0; j < 4; j++) if (signs[j] !== signs[j + 1] && signs[j] && signs[j + 1]) cr++; return nr >= 4 && cr >= 2; };
  let lu = -1, ll = -1, active = 0;
  for (let i = 0; i < n; i++) {
    const sym = k.symbols[i]; pm.consume(sym); k.pat[i] = pm.pat() ? 1 : 0; st.consume(sym);
    k.chop[i] = chop20(st.tail); k.lsi[i] = st.lsi120; k.lsiS[i] = st.long_state; k.lsi60[i] = st.lsi60; k.lsi60S[i] = st.medium_state;
    k.major.append(k.closes[i], i); k.minor.append(k.closes[i], i); k.rebound.append(k.closes[i]);
    let marker = 0;
    if (i >= 23) {
      const uw = walking(i, true), dw = walking(i, false); if (uw) lu = i; if (dw) ll = i;
      const side = st.double_signal; let cand = 0;
      if (side && !zig(i)) {
        const td = k.symbols[i] === 'P' && k.symbols[i - 1] === 'P', tu = k.symbols[i] === 'B' && k.symbols[i - 1] === 'B';
        const bu = lu >= 0 && i - lu > 0 && i - lu <= 20 && td && k.closes[i] < k.bbUp[i] && k.closes[i - 1] < k.bbUp[i - 1];
        const bl = ll >= 0 && i - ll > 0 && i - ll <= 20 && tu && k.closes[i] > k.bbLow[i] && k.closes[i - 1] > k.bbLow[i - 1];
        if (side === -1 && bu) cand = -1; else if (side === 1 && bl) cand = 1; else if (side === 1 && uw) cand = 1; else if (side === -1 && dw) cand = -1;
      }
      marker = cand !== active ? cand : 0; active = cand;
    } else active = 0;
    k.conf[i] = marker;
  }
  k.dmark = st.double_markers.view ? Int8Array.from(st.double_markers.view()) : new Int8Array(n);
}
// 斐波那契比例（fibonacci_extensions_98）
export const FIB_BASE = [0, .236, .382, .5, .618, .786, .833, 1, 1.272, 1.382, 1.618, 1.786, 1.833];
export function fibRatioLevels(pos) { if (!Number.isFinite(pos) || pos <= 1.618) return FIB_BASE; const last = Math.max(2, Math.ceil(pos) + 1), out = [...FIB_BASE]; for (let m = 2; m <= last; m++) { out.push(m); for (const f of [.236, .272, .382, .5, .618, .786, .833]) out.push(Math.round((m + f) * 1000) / 1000); } return out; }
const pyRound9 = (x) => Math.round(x * 1e9) / 1e9;
const bisectL = (a, x) => { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] < x) lo = m + 1; else hi = m; } return lo; };
const bisectR = (a, x) => { let lo = 0, hi = a.length; while (lo < hi) { const m = (lo + hi) >> 1; if (a[m] <= x) lo = m + 1; else hi = m; } return lo; };
export function fibNearestTwo(pos, forward = false, negative = false) {
  if (!Number.isFinite(pos)) return []; let lv = fibRatioLevels(pos); if (pos >= lv[lv.length - 1]) lv = fibRatioLevels(pos + 2);
  const idx = negative && !forward ? bisectR(lv, pyRound9(pos)) : bisectL(lv, pyRound9(pos)); const left = forward ? Math.min(Math.max(idx, 0), lv.length - 2) : Math.min(Math.max(idx - 1, 0), lv.length - 2); return lv.slice(left, left + 2);
}
export function fibNearestThree(pos) { if (!Number.isFinite(pos)) return []; let lv = fibRatioLevels(pos); if (pos >= lv[lv.length - 1]) lv = fibRatioLevels(pos + 2); const m = Math.min(Math.max(bisectL(lv, pyRound9(pos)), 1), lv.length - 2); return lv.slice(m - 1, m + 2); }
export function waveNearby(seg, cur, all = false) { const [a, b] = seg, span = a.price - b.price; if (!span) return []; const pos = (cur - b.price) / span; return (all ? fibRatioLevels(pos) : fibNearestTwo(pos, false, span < 0)).map((r) => [r, b.price + span * r]); }
// Python 的 f"{x:.Nf}"：恰好一半时取偶数（JS toFixed 取大的）
export function pyFixed(x, d) { if (!Number.isFinite(x)) return String(x); const t = Math.abs(x).toFixed(100), dot = t.indexOf('.'), rest = t.slice(dot + 1 + d); if (/^50*$/.test(rest)) { const last = Number(t[dot + d] === '.' ? t[dot - 1] : t[dot + d]); if (last % 2 === 0) { const keep = t.slice(0, dot + 1 + d).replace(/\.$/, ''); return (x < 0 ? '-' : '') + keep; } } return x.toFixed(d); }   // toFixed(100) 是精确值：只有恰好一半时按偶数舍
export function waveDetail(k, th, end) {
  const title = th === 3 ? '3格小浪' : '5格大浪'; if (!(end >= 0 && end < k.count)) return `${title}：尚无已完成庄闲记录。`;
  const seg = (th === 3 ? k.minor : k.major).segmentAt(end); if (!seg) return `${title}：还没有两处已确认的高低点，暂不能计算完整波段。`;
  const [a, b] = seg, cur = k.closes[end], dist = b.price - a.price, dir = dist > 0 ? '上涨' : '下跌', scen = dist > 0 ? '上升后的下调，观察下方支撑参考位' : '下降后的反弹，观察上方阻力参考位';
  const lv = waveNearby(seg, cur, true), below = lv.filter(([, p]) => p <= cur).map(([r, p]) => [p, r]).sort((x, y) => y[0] - x[0]), above = lv.filter(([, p]) => p >= cur).map(([r, p]) => [p, r]).sort((x, y) => x[0] - y[0]);
  const g = (r) => String(Number(r.toPrecision(6))), fl = (ps) => (ps.length ? ps.slice(0, 2).map(([p, r]) => `${pyFixed(p, 2)}（${g(r)}）`).join('、') : '暂无对应参考位'), sg = (v) => (v >= 0 ? '+' : '') + v, nm = (p) => (p.kind === 'high' ? '高点' : '低点');
  const ref = dist ? (cur - b.price) / (a.price - b.price) : 0;
  return `${title}｜${dir}${Math.abs(dist)}格，经历${b.index - a.index}口\n起点：${a.index >= 0 ? `第${a.index + 1}口` : '第0口起始点'}，${nm(a)} ${sg(a.price)}格；终点：第${b.index + 1}口，${nm(b)} ${sg(b.price)}格\n转折在第${b.confirmed_at + 1}口才确认（反向至少${th}格）；当前观察到第${end + 1}口，收盘 ${sg(cur)}格，回撤/延伸比例 ${pyFixed(ref, 3)}\n方向说明：${scen}\n下方支撑参考：${fl(below)}；上方阻力参考：${fl(above)}`;
}
export function bollPositionHint(cur, prev = NaN) {
  if (!Number.isFinite(cur)) return '数据不足'; const w = cur > 0.75 ? '已向上越过横盘上限' : cur < 0.25 ? '已向下越过横盘下限' : cur >= 0.5 ? '横盘框内偏上' : '横盘框内偏下'; if (!Number.isFinite(prev)) return w;
  const c = cur - prev; return w + '｜' + (c > 0.0005 ? '本口向上移动' : c < -0.0005 ? '本口向下移动' : '本口基本持平');
}
// 画线用的黄金分割（fibonacci_wave_92 / boll_double60_90）
export function retracementMeasure(pts) {
  if (pts.length !== 3) throw Error('波段对比必须选择前波起点、前波终点、后波终点三个点'); const [a, b, c] = pts.map((p) => Number(p[1]));
  if (a === b) throw Error('前一波的高低点不能相同');
  return { previous_points: Math.abs(a - b), following_points: Math.abs(c - b), ratio: (c - b) / (a - b), previous_direction: b < a ? '下跌' : '上涨', following_direction: (c - b) * (b - a) < 0 ? '反弹' : '延续' };
}
export function levelsForWave(pts, all = false) { const m = retracementMeasure(pts), a = pts[0][1], b = pts[1][1]; return (all ? fibRatioLevels(m.ratio) : fibNearestTwo(m.ratio, true)).map((r) => [r, b + (a - b) * r]); }
export function nearestFibLevels(first, second, cur) { const span = first - second; if (Math.abs(span) < 1e-12) return []; return fibNearestTwo((cur - second) / span, true); }
export function visibleWaveReference(pts, highs, lows, [first, last], selected = null) {
  const fp = pts[0][1], sp = pts[1][1]; if (fp === sp) return sp; const count = Math.min(highs.length, lows.length), start = Math.max(0, Math.trunc(pts[1][0]) + 1); let end = Math.min(count, last);
  if (selected !== null && first <= selected && selected < last && selected >= start) end = Math.min(end, selected + 1); if (start >= end) return sp;
  let v = fp > sp ? -Infinity : Infinity; for (let i = start; i < end; i++) v = fp > sp ? Math.max(v, highs[i]) : Math.min(v, lows[i]); return fp > sp ? Math.max(sp, v) : Math.min(sp, v);
}
// 电脑版 Python 的 f"{x:g}"
export function pyG(x) { if (!Number.isFinite(x)) return String(x); if (x === 0) return '0'; const e = Math.floor(Math.log10(Math.abs(x))); if (e < -4 || e >= 6) { return x.toExponential(5).replace(/\.?0+e/, 'e').replace(/e([+-])(\d)$/, 'e$10$2'); } return String(Number(x.toPrecision(6))); }
