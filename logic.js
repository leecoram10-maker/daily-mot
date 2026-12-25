// Pure rules: no DOM, no storage. Shared by the app and the tests.
const Logic = (() => {
  const pad = n => String(n).padStart(2, '0');
  // A day runs 4am to 4am, so ticking something off at 1am still counts for the day you are in.
  const dayKey = (d = new Date()) => { const x = new Date(d.getTime()); x.setHours(x.getHours() - 4); return `${x.getFullYear()}-${pad(x.getMonth() + 1)}-${pad(x.getDate())}`; };
  const toUTC = k => { const [y, m, d] = k.split('-').map(Number); return Date.UTC(y, m - 1, d); };
  const daysBetween = (a, b) => Math.round((toUTC(b) - toUTC(a)) / 864e5);
  const addDays = (k, n) => new Date(toUTC(k) + n * 864e5).toISOString().slice(0, 10);
  const weekday = k => new Date(toUTC(k)).getUTCDay();
  const round = n => Math.round(n * 100) / 100;

  function checkPlan(p) {
    if (!p || typeof p !== 'object' || p.app !== 'daily-mot') return 'That isn’t a Daily MOT plan. Copy the whole file, from the first { to the last }.';
    if (!Array.isArray(p.goals) || !p.goals.length) return 'The plan has no goals in it.';
    if (!/^\d{4}-\d\d-\d\d$/.test(p.start) || !/^\d{4}-\d\d-\d\d$/.test(p.end)) return 'The plan is missing its start or end date.';
    if (!p.money || !['cash', 'keep', 'floor', 'stakePct', 'minProfitPct'].every(k => Number.isFinite(p.money[k]))) return 'The plan is missing its money rules.';
    const ids = new Set();
    for (const g of p.goals) {
      if (!g.id || !g.title) return 'One of the goals has no name.';
      for (const t of [...(g.tasks || []), ...(g.repeat || [])]) { if (!t.id || !t.title || ids.has(t.id)) return `A job in “${g.title}” is missing its name or is listed twice.`; ids.add(t.id); }
    }
    for (const t of p.routine || []) { if (!t.id || !t.title || ids.has(t.id)) return 'A routine job is missing its name or is listed twice.'; ids.add(t.id); }
    return '';
  }

  const cash = s => round(s.plan.money.cash + s.ledger.reduce((n, l) => n + l.amount, 0));
  const monthIncome = (s, month) => round(s.ledger.filter(l => l.kind === 'income' && l.day.startsWith(month)).reduce((n, l) => n + l.amount, 0));

  const affordable = (s, t) => !t.cost || cash(s) - t.cost >= s.plan.money.keep;
  // One-off jobs first. Once they are gone, repeating jobs come back round every so many days.
  const nextTasks = (s, g, key) => {
    const once = (g.tasks || []).filter(t => !s.done[t.id]);
    const age = t => s.done[t.id] ? daysBetween(s.done[t.id], key) : Infinity;
    const again = (g.repeat || []).filter(t => age(t) >= t.every).sort((a, b) => (age(b) === age(a) ? 0 : age(b) - age(a)));
    return [...once, ...again];
  };
  const asTask = (t, goal) => ({ id: t.id, title: t.title, how: t.how || '', minutes: t.minutes || 0, cost: t.cost || 0, goal, done: false });

  // One next job per goal, most important goal first. Jobs that would drain cash wait.
  function candidates(s, key = dayKey()) {
    const out = [];
    for (const g of s.plan.goals) { if ((s.sorted || {})[g.id]) continue; const t = nextTasks(s, g, key).find(t => affordable(s, t)); if (t) out.push(asTask(t, g.title)); }
    return out;
  }
  const routineFor = (s, key) => (s.plan.routine || []).filter(t => !t.days || t.days.includes(weekday(key))).map(t => asTask(t, t.goal || 'Every day'));

  function pickDay(s, key, hours) {
    const c = candidates(s, key), y = s.days[addDays(key, -1)];
    const yesterday = new Set((y ? y.tasks : []).map(t => t.goal));
    const picks = c.slice(0, 1);
    const rest = c.slice(1);
    const second = rest.slice(0, 3).find(t => !yesterday.has(t.goal)) || rest[0];
    if (hours >= 2 && second) picks.push(second);
    return [...picks, ...routineFor(s, key)];
  }

  function result(day) {
    if (!day || !day.tasks.length) return '';
    const d = day.tasks.filter(t => t.done).length;
    return d === day.tasks.length ? 'pass' : d * 2 >= day.tasks.length ? 'advisory' : 'fail';
  }

  function checkBuy(s, b) {
    const m = s.plan.money, c = cash(s), total = round(b.price + b.extras), sold = b.sold.filter(n => n > 0);
    const low = sold.length ? Math.min(...sold) : 0, profit = round(low - b.sellCosts - total), cap = round(c * m.stakePct / 100);
    const no = [];
    if (c < m.floor) no.push(`You have £${c}. No buying stock until you have £${m.floor}.`);
    if (total > cap) no.push(`It costs £${total} all in. Your limit for one item is £${cap}, which is ${m.stakePct}% of your cash.`);
    if (sold.length < 3) no.push('You need 3 real sold prices. Asking prices don’t count.');
    if (sold.length && profit < total * m.minProfitPct / 100) no.push(profit <= 0 ? `At the lowest sold price you lose £${Math.abs(profit)}.` : `At the lowest sold price you make £${profit}. That’s too thin for the risk.`);
    const open = s.flips.filter(f => f.status === 'bought').length;
    if (open >= 3) no.push(`You already have ${open} unsold items. Sell one first.`);
    return { ok: !no.length, reasons: no, total, profit, cap };
  }

  // Free models often wrap JSON in chatter or code fences, so take the outermost object.
  function parseDay(text) {
    const a = text.indexOf('{'), b = text.lastIndexOf('}');
    if (a < 0 || b <= a) return null;
    let o; try { o = JSON.parse(text.slice(a, b + 1)); } catch { return null; }
    const str = (v, n) => typeof v === 'string' ? v.trim().slice(0, n) : '';
    const tasks = (Array.isArray(o.tasks) ? o.tasks : []).map(t => t && ({ id: str(t.id, 40), title: str(t.title, 140), how: str(t.how, 700), goal: str(t.goal, 60), minutes: Math.max(0, Math.min(600, Number(t.minutes) || 0)) })).filter(t => t && t.title).slice(0, 5);
    return tasks.length ? { message: str(o.message, 600), tasks } : null;
  }
  return { dayKey, daysBetween, addDays, weekday, checkPlan, cash, monthIncome, candidates, routineFor, pickDay, result, checkBuy, parseDay, round };
})();
if (typeof module !== 'undefined') module.exports = Logic;
