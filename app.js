(() => {
const L = Logic, STORE = 'daily-mot', KEYSTORE = 'daily-mot-key';
const $ = id => document.getElementById(id);
const blank = () => ({ v: 1, plan: null, days: {}, done: {}, ledger: [], flips: [], progress: {}, sorted: {}, chat: [], model: 'openrouter/free', savedAt: '' });
let S = blank(), tab = 'today', busy = '', error = '', buy = null, draft = '';
try { const raw = localStorage.getItem(STORE); if (raw) S = Object.assign(blank(), JSON.parse(raw)); } catch { /* start clean */ }
const getKey = () => localStorage.getItem(KEYSTORE) || '';
const save = () => { try { localStorage.setItem(STORE, JSON.stringify(S)); } catch { toast('Couldn’t save. Your phone’s storage is full.'); } };

// Text always goes in as text nodes, so nothing the AI writes can run as code.
function h(tag, props = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v === false || v == null) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'class') e.className = v;
    else if (k === 'value' || k === 'checked' || k === 'disabled' || k === 'open') e[k] = v;
    else e.setAttribute(k, v);
  }
  for (const c of kids.flat(9)) if (c != null && c !== false && c !== '') e.append(c);
  return e;
}
const field = (label, hint, input) => h('label', { class: 'field' }, label, hint && h('span', {}, hint), input);
const num = (id, v = '', ph = '') => h('input', { id, type: 'number', inputmode: 'decimal', step: 'any', min: '0', value: v, placeholder: ph });
const val = id => { const n = parseFloat($(id).value); return Number.isFinite(n) && n >= 0 ? n : 0; };
const gbp = n => (n < 0 ? '−£' : '£') + Math.abs(n).toLocaleString('en-GB', { maximumFractionDigits: 2 });
const niceDay = k => new Date(k + 'T12:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
let toastT; function toast(m) { const t = $('toast'); t.textContent = m; t.classList.add('on'); clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('on'), 3200); }
const today = () => L.dayKey();
const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 6);

/* ---------- AI ---------- */
function facts() {
  const p = S.plan, t = today(), lines = [];
  lines.push(`Today: ${niceDay(t)}. Day ${L.daysBetween(p.start, t) + 1}. ${L.daysBetween(t, p.end)} days until ${p.end}.`);
  lines.push(`About the user: ${p.coach.context}`);
  lines.push(`Cash now: £${L.cash(S)}. Earned this month: £${L.monthIncome(S, t.slice(0, 7))}. Unsold stock: ${S.flips.filter(f => f.status === 'bought').map(f => `${f.name} (paid £${f.total})`).join(', ') || 'none'}.`);
  lines.push('Goals, most important first:');
  p.goals.forEach((g, i) => { const now = S.progress[g.id] ?? g.now; lines.push(`${i + 1}. ${g.title}${S.sorted[g.id] ? ' [sorted, leave alone]' : ''}${g.target != null ? ` (now ${now}${g.unit || ''}, target ${g.target}${g.unit || ''})` : ''}`); });
  lines.push(`Parked, do not work on yet: ${(p.parked || []).join('; ')}.`);
  lines.push(`Rules: ${(p.rules || []).join(' ')}`);
  const past = Object.keys(S.days).filter(k => k < t).sort().slice(-7).map(k => { const d = S.days[k]; return `${k}: ${L.result(d) || 'no jobs'}; missed: ${d.tasks.filter(x => !x.done).map(x => x.title).join(', ') || 'nothing'}${d.note ? `; note: ${d.note}` : ''}`; });
  if (past.length) lines.push('Last days:\n' + past.join('\n'));
  return lines.join('\n');
}
const system = () => `You are a personal coach. Style: ${S.plan.coach.tone}
Limits that always apply:
- Be harsh about choices and excuses, never about the person's worth, looks or mental health.
- Give specific steps the person can do today with the money, time and kit they have. UK English, short sentences, no markdown.
- Never suggest gambling, crypto, trading, borrowing, paid courses, anything illegal, or risking money needed to live. Never tell them to break the money rules.
- Do not invent prices, job vacancies, laws, statistics or links. If a fact matters and you are not sure, tell them where to check it.
- No crash diets, dehydration, steroids or training through an injury. Send medical problems to a GP or NHS 111.
- If they sound at risk of harming themselves, drop the tough style, be kind, and give Samaritans 116 123 and 999 for emergencies.

${facts()}`;

async function ask(messages, maxTokens = 1800) {
  const key = getKey(); if (!key) throw new Error('No AI key saved. Add one in Setup.');
  const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), 75000);
  try {
    const r = await fetch('https://openrouter.ai/api/v1/chat/completions', { method: 'POST', signal: ctl.signal, headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + key }, body: JSON.stringify({ model: S.model, messages, max_tokens: maxTokens }) });
    const j = await r.json().catch(() => null);
    const code = r.ok ? j?.error?.code : r.status;
    if (code) {
      if (code === 401) throw new Error('The AI key was rejected. Check it in Setup.');
      if (code === 402) throw new Error('OpenRouter wants credit for that model. Set the model back to openrouter/free in Setup.');
      if (code === 404) throw new Error('No free model is available to you. On openrouter.ai, open Settings, then Privacy, and check free models are allowed.');
      if (code === 429) throw new Error('You’ve hit the free limit, or the free models are busy. Try again in a few minutes.');
      throw new Error(`The AI service had a problem (${code}). Try again in a minute.`);
    }
    const text = j?.choices?.[0]?.message?.content;
    if (typeof text !== 'string' || !text.trim()) throw new Error('The AI sent back an empty answer. Try again.');
    return text.replace(/\*\*|^#+ /gm, '').trim();
  } catch (e) {
    if (e.name === 'AbortError') throw new Error('The AI took too long. Try again.');
    if (e instanceof TypeError) throw new Error('Couldn’t reach the AI. Check your internet.');
    throw e;
  } finally { clearTimeout(timer); }
}
async function work(name, fn) {
  if (busy) return; busy = name; error = ''; render();
  try { await fn(); } catch (e) { error = e.message; } finally { busy = ''; save(); render(); }
}

/* ---------- Today ---------- */
function startDay() {
  const k = today(), check = { bed: $('bed').value, up: $('up').value, hours: val('hours') || 2, note: $('mood').value.trim() };
  const day = S.days[k] = { check, tasks: L.pickDay(S, k, check.hours), message: '', note: '', closed: false };
  save(); if (!getKey()) return render();
  work('day', async () => {
    const cands = [...L.candidates(S), ...L.routineFor(S, k)].map(t => ({ id: t.id, goal: t.goal, title: t.title, how: t.how, minutes: t.minutes }));
    const prompt = `Check-in: asleep ${check.bed || 'not given'}, up ${check.up || 'not given'}, ${check.hours} free hours today. They said: "${check.note || 'nothing'}".
Pick 3 to 5 jobs for today that fit in those hours. Choose mostly from this list and keep each id. Sharpen "how" for today. You may add one job of your own with id "". Always include any routine jobs.
${JSON.stringify(cands)}
Reply with JSON only: {"message":"2 or 3 blunt sentences about today","tasks":[{"id":"","goal":"","title":"","how":"","minutes":30}]}`;
    const got = L.parseDay(await ask([{ role: 'system', content: system() }, { role: 'user', content: prompt }]));
    if (!got) throw new Error('The AI’s answer came back garbled, so these jobs are straight from your plan.');
    if (S.days[k] !== day) return;
    const known = new Map(cands.map(c => [c.id, c])), ticked = new Set(day.tasks.filter(t => t.done).map(t => t.id)), seen = new Set();
    day.tasks = got.tasks.map(t => { const id = known.has(t.id) && !seen.has(t.id) ? t.id : 'ai-' + uid(); seen.add(id); return { ...t, id, cost: 0, done: ticked.has(id) }; });
    day.message = got.message;
  });
}
function tick(t, on) {
  t.done = on;
  if (S.plan.goals.some(g => [...(g.tasks || []), ...(g.repeat || [])].some(x => x.id === t.id))) { if (on) S.done[t.id] = today(); else delete S.done[t.id]; }
  save(); render();
}
function swap(day, t) {
  const used = new Set(day.tasks.map(x => x.id)), next = L.candidates(S).find(c => !used.has(c.id));
  if (!next) return toast('Nothing left to swap in. Do this one.');
  day.tasks[day.tasks.indexOf(t)] = next; save(); render();
}
function stuck(t) {
  const q = `I'm stuck on this job: "${t.title}". ${t.how} Break it into the smallest first step I can do in 5 minutes, then the next two.`;
  tab = 'coach'; if (getKey()) sendChat(q); else { draft = q; render(); }
}
function closeDay(day) {
  day.note = $('daynote').value.trim(); day.closed = true;
  const r = L.result(day), lines = S.plan.coach.lines || {}; day.message = lines[r] || ''; save();
  if (!getKey()) return render();
  work('close', async () => { day.message = (await ask([{ role: 'system', content: system() }, { role: 'user', content: `End of day. Done: ${day.tasks.filter(t => t.done).map(t => t.title).join('; ') || 'nothing'}. Missed: ${day.tasks.filter(t => !t.done).map(t => t.title).join('; ') || 'nothing'}. Their note: "${day.note || 'none'}". In 3 sentences at most: an honest verdict, and the one thing to sort tomorrow.` }], 1200)).slice(0, 900); });
}
const WORD = { pass: 'Pass', advisory: 'Pass with advisories', fail: 'Fail' }, MARK = { pass: '✓', advisory: '!', fail: '✕' };
function strip() {
  const t = today(), out = [];
  for (let i = 13; i >= 0; i--) { const k = L.addDays(t, -i), d = S.days[k], r = d && (k < t || d.closed) ? L.result(d) : ''; out.push(h('li', { class: r, 'aria-label': `${niceDay(k)}: ${WORD[r] || 'no result'}` }, MARK[r] || '')); }
  return h('ul', { class: 'strip', 'aria-label': 'Last 14 days' }, out);
}
function viewToday() {
  const k = today(), day = S.days[k], n = L.daysBetween(S.plan.start, k) + 1, left = L.daysBetween(k, S.plan.end), out = [];
  out.push(h('h1', { class: 'plate', 'aria-label': n > 0 ? `Day ${n}` : 'Not started' }, h('span', { class: 'band' }), h('span', { class: 'reg' }, n > 0 ? `DAY ${n}` : 'WARM UP')));
  out.push(h('p', { class: 'under small soft' }, h('span', {}, niceDay(k)), h('span', {}, left >= 0 ? `${left} days left` : 'Time’s up')), strip());
  if (!day) {
    out.push(h('h2', {}, 'Morning check'),
      h('div', { class: 'two' }, field('Fell asleep', '', h('input', { id: 'bed', type: 'time' })), field('Got up', '', h('input', { id: 'up', type: 'time' }))),
      field('Free hours today', '', num('hours', '', '4')), field('Anything I should know?', 'Tired, injured, skint, got plans', h('textarea', { id: 'mood' })),
      h('button', { class: 'wide', onclick: startDay }, 'Get today’s jobs'));
    return out;
  }
  if (busy === 'day' || busy === 'close') out.push(h('p', { class: 'coach', role: 'status' }, busy === 'day' ? 'Your coach is going over today. These jobs are from your plan for now.' : 'Your coach is marking the day.'));
  else if (day.message) out.push(h('p', { class: 'coach' }, day.message));
  if (error) out.push(h('p', { class: 'err', role: 'alert' }, error));
  out.push(h('h2', {}, day.closed ? WORD[L.result(day)] || 'Signed off' : 'Today’s jobs'));
  const lock = !!day.closed || busy === 'day';
  out.push(h('ul', { class: 'sheet' }, day.tasks.map(t => h('li', { class: 'job' + (t.done ? ' done' : '') },
    h('input', { type: 'checkbox', id: 'c' + t.id, checked: t.done, disabled: lock, onchange: e => tick(t, e.target.checked) }), h('label', { for: 'c' + t.id }, t.title),
    h('div', { class: 'body' }, !t.done && t.how && h('p', {}, t.how), h('p', { class: 'small soft' }, [t.goal, t.minutes ? `${t.minutes} min` : '', t.cost ? `costs about £${t.cost}` : ''].filter(Boolean).join(', ')),
      !t.done && !lock && h('div', {}, h('button', { class: 'link', onclick: () => stuck(t) }, 'I’m stuck'), h('button', { class: 'link', onclick: () => swap(day, t) }, 'Swap it')))))));
  if (!day.closed) out.push(field('How did it go?', 'Fill this in tonight', h('textarea', { id: 'daynote' })), h('button', { class: 'wide', disabled: !!busy, onclick: () => closeDay(day) }, 'Sign off the day'));
  else out.push(h('button', { class: 'plain wide', disabled: !!busy, onclick: () => { day.closed = false; save(); render(); } }, 'Reopen today'));
  return out;
}

/* ---------- Money ---------- */
function addMoney(sign) {
  const a = val('amt'), what = $('what').value.trim(); if (!a || !what) return toast('Add an amount and what it was for.');
  S.ledger.push({ id: uid(), day: today(), amount: L.round(a * sign), kind: sign > 0 ? 'income' : 'spend', what }); save(); render(); toast('Logged');
}
function runCheck() {
  const b = { name: $('bname').value.trim() || 'This item', price: val('bprice'), extras: val('bextra'), sellCosts: val('bsell'), sold: ['s1', 's2', 's3'].map(val) };
  if (!b.price) return toast('Add the price you’d pay.');
  buy = { ...b, ...L.checkBuy(S, b) };
  if (buy.ok) { S.flips.push({ id: uid(), name: b.name, total: buy.total, status: 'waiting', from: Date.now() + 864e5 }); save(); }
  render(); document.querySelector('.verdict').scrollIntoView({ block: 'center' });
}
function setFlip(f, status) {
  if (status === 'bought') {
    if (f.total > L.cash(S) * S.plan.money.stakePct / 100 || L.cash(S) < S.plan.money.floor) return toast('Your cash has dropped since you checked. It’s over your limit now.');
    S.ledger.push({ id: uid(), day: today(), amount: -f.total, kind: 'stock', what: f.name });
  }
  if (status === 'sold') {
    const got = parseFloat(prompt(`What did you get for ${f.name}, after fees and postage? (£)`)); if (!Number.isFinite(got) || got < 0) return;
    f.got = got; if (got >= f.total) { S.ledger.push({ id: uid(), day: today(), amount: f.total, kind: 'stock', what: `${f.name} money back` }); if (got > f.total) S.ledger.push({ id: uid(), day: today(), amount: L.round(got - f.total), kind: 'income', what: `${f.name} profit` }); }
    else S.ledger.push({ id: uid(), day: today(), amount: got, kind: 'stock', what: `${f.name} sold at a loss` });
  }
  f.status = status; save(); render();
}
function viewMoney() {
  const m = S.plan.money, c = L.cash(S), inc = L.monthIncome(S, today().slice(0, 7)), out = [h('h1', {}, 'Money')];
  out.push(h('p', { class: 'cash' }, gbp(c)), h('p', { class: 'soft' }, 'Cash you have now'));
  if (m.monthTarget) out.push(h('div', { class: 'bar gap', 'aria-hidden': 'true' }, bar(inc / m.monthTarget)), h('p', { class: 'small' }, `${gbp(inc)} earned this month. Target ${gbp(m.monthTarget)}.`));
  out.push(h('h2', {}, 'Log money'), h('div', { class: 'two' }, field('Amount (£)', '', num('amt')), field('What for', '', h('input', { id: 'what', type: 'text', maxlength: '60' }))),
    h('div', { class: 'row' }, h('button', { onclick: () => addMoney(1) }, 'Money in'), h('button', { class: 'plain', onclick: () => addMoney(-1) }, 'Money out')));
  out.push(h('h2', {}, 'Before you buy to resell'), h('p', { class: 'soft' }, `Run every item through this first. The most you can risk on one item is ${m.stakePct}% of your cash, and only once you have ${gbp(m.floor)}.`));
  const b = buy || { sold: [] }, v = x => x || '';
  out.push(field('What is it?', '', h('input', { id: 'bname', type: 'text', maxlength: '60', value: v(b.name) })),
    h('div', { class: 'three' }, field('Price (£)', '', num('bprice', v(b.price))), field('Repairs (£)', '', num('bextra', v(b.extras))), field('Fees, post (£)', '', num('bsell', v(b.sellCosts)))),
    h('p', { class: 'field' }, 'Last 3 sold prices (£)', h('span', {}, 'On eBay, filter by Sold items. Same model, same condition.')),
    h('div', { class: 'three' }, [0, 1, 2].map(i => { const e = num('s' + (i + 1), v(b.sold[i])); e.setAttribute('aria-label', `Sold price ${i + 1}`); return e; })),
    h('button', { class: 'wide', onclick: runCheck }, 'Check it'));
  if (buy) out.push(h('div', { class: 'verdict' + (buy.ok ? ' ok' : ''), role: 'status' }, h('strong', {}, buy.ok ? 'Sleep on it' : 'Don’t buy it'),
    buy.ok ? h('p', {}, `The numbers work: £${buy.profit} profit at the lowest sold price. Wait 24 hours, then decide below. If it’s gone by then, let it go.`) : h('ul', {}, buy.reasons.map(r => h('li', {}, r)))));
  const live = S.flips.filter(f => f.status === 'waiting' || f.status === 'bought');
  if (live.length) out.push(h('h2', {}, 'Your items'), h('ul', { class: 'sheet' }, live.map(f => { const wait = f.status === 'waiting' && Date.now() < f.from;
    return h('li', {}, h('p', { class: 'line' }, h('span', {}, f.name), h('b', {}, gbp(f.total))), h('p', { class: 'small soft' }, f.status === 'bought' ? 'Bought, not sold yet' : wait ? `Decide after ${new Date(f.from).toLocaleString('en-GB', { weekday: 'short', hour: '2-digit', minute: '2-digit' })}` : 'You can decide now'),
      h('div', { class: 'row' }, f.status === 'bought' ? h('button', { onclick: () => setFlip(f, 'sold') }, 'Sold it') : [h('button', { disabled: wait, onclick: () => setFlip(f, 'bought') }, 'Bought it'), h('button', { class: 'plain', onclick: () => setFlip(f, 'binned') }, 'Leave it')])); })));
  const sold = S.flips.filter(f => f.status === 'sold');
  if (sold.length) out.push(h('p', { class: 'gap' }, `Reselling so far: ${sold.length} sold, ${gbp(L.round(sold.reduce((n, f) => n + f.got - f.total, 0)))} profit.`));
  const log = S.ledger.slice(-12).reverse();
  if (log.length) out.push(h('h2', {}, 'Recent'), h('ul', { class: 'sheet' }, log.map(l => h('li', {}, h('p', { class: 'line' }, h('span', {}, l.what), h('b', {}, (l.amount > 0 ? '+' : '') + gbp(l.amount))), h('button', { class: 'link', 'aria-label': `Remove ${l.what}`, onclick: () => { S.ledger = S.ledger.filter(x => x !== l); save(); render(); } }, 'Remove')))));
  return out;
}
const bar = f => { const i = h('i'); i.style.width = Math.max(0, Math.min(1, f || 0)) * 100 + '%'; return i; };

/* ---------- Goals ---------- */
function viewGoals() {
  const out = [h('h1', {}, 'Goals'), h('p', { class: 'soft' }, 'In order. The top ones get your time first.')];
  out.push(h('div', { class: 'sheet gap' }, S.plan.goals.map(g => {
    const now = S.progress[g.id] ?? g.now, all = g.tasks || [], d = all.filter(t => S.done[t.id]).length, meas = g.target != null, inp = meas && num('g' + g.id, now);
    const f = meas ? (now - g.now) / (g.target - g.now) : all.length ? d / all.length : 0;
    return h('details', {}, h('summary', {}, g.title + (S.sorted[g.id] ? ' (sorted)' : '')), h('div', { class: 'bar', 'aria-hidden': 'true' }, bar(f)),
      h('p', { class: 'small soft' }, meas ? `${now.toLocaleString('en-GB')}${g.unit || ''} now, aiming for ${g.target.toLocaleString('en-GB')}${g.unit || ''}` : `${d} of ${all.length} jobs done`),
      h('div', { class: 'inner' }, g.why && h('p', {}, g.why),
        meas && [field('Where are you now?', '', inp), h('button', { class: 'plain wide', onclick: () => { const n = parseFloat(inp.value); if (!Number.isFinite(n) || n < 0) return toast('Add a number.'); S.progress[g.id] = n; save(); render(); toast('Updated'); } }, 'Update')],
        all.length > 0 && h('ul', { class: 'gap' }, all.map(t => h('li', { class: S.done[t.id] ? 'soft' : '' }, `${S.done[t.id] ? 'Done: ' : ''}${t.title}`))),
        h('button', { class: 'link', onclick: () => { if (S.sorted[g.id]) delete S.sorted[g.id]; else S.sorted[g.id] = today(); save(); render(); } }, S.sorted[g.id] ? 'Bring this goal back' : 'Mark as sorted, stop giving me jobs for it')));
  })));
  out.push(h('h2', {}, 'Rules'), h('ul', { class: 'sheet' }, (S.plan.rules || []).map(r => h('li', {}, r))));
  if ((S.plan.parked || []).length) out.push(h('h2', {}, 'Parked for later'), h('p', { class: 'soft' }, 'Off limits until the list above is moving.'), h('ul', { class: 'sheet gap' }, S.plan.parked.map(r => h('li', {}, r))));
  return out;
}

/* ---------- Coach ---------- */
function sendChat(text) {
  text = text.trim(); if (!text || busy) return;
  S.chat.push({ role: 'user', content: text }); S.chat = S.chat.slice(-40); draft = '';
  work('chat', async () => { try { const a = await ask([{ role: 'system', content: system() }, ...S.chat.slice(-10)]); S.chat.push({ role: 'assistant', content: a }); } catch (e) { S.chat.pop(); draft = text; throw e; } });
}
async function copyPrompt() {
  const q = $('say').value.trim() || 'What should I do next, and why?';
  try { await navigator.clipboard.writeText(`${system()}\n\nMy question: ${q}`); toast('Copied. Paste it into any AI chat app.'); } catch { toast('Your phone blocked copying. Tap the button again.'); }
}
function viewCoach() {
  const key = getKey(), out = [h('h1', {}, 'Coach')];
  out.push(h('div', { class: 'msgs' }, S.chat.map(m => h('p', { class: 'msg ' + (m.role === 'user' ? 'me' : 'ai') }, m.content)), busy === 'chat' && h('p', { class: 'msg ai soft', role: 'status' }, 'Thinking')));
  if (!S.chat.length && !busy) out.push(h('p', { class: 'soft' }, key ? 'Ask before you spend, quit or skip. It already knows your goals, cash and last 7 days.' : 'No AI key yet. Add one in Setup, or write your question and copy it into any AI chat app.'));
  if (error) out.push(h('p', { class: 'err', role: 'alert' }, error));
  out.push(field(key ? 'Message' : 'Your question', '', h('textarea', { id: 'say', value: draft, oninput: e => { draft = e.target.value; } })));
  if (key) out.push(h('button', { class: 'wide', disabled: !!busy, onclick: () => sendChat($('say').value) }, 'Send'));
  out.push(h('button', { class: (key ? 'plain ' : '') + 'wide', onclick: copyPrompt }, 'Copy for another AI app'));
  if (S.chat.length) out.push(h('button', { class: 'link', onclick: () => { S.chat = []; error = ''; save(); render(); } }, 'Clear chat'));
  return out;
}

/* ---------- Setup ---------- */
function loadPlan(text) {
  let p; try { p = JSON.parse(text.slice(text.indexOf('{'), text.lastIndexOf('}') + 1)); } catch { error = 'Some of it is missing. Copy the whole file, from the first { to the last }.'; return render(); }
  if (p.backup === 'daily-mot' && p.state) {
    const bad = L.checkPlan(p.state.plan); if (bad) { error = bad; return render(); }
    if (S.plan && !confirm('Replace everything in the app with this backup?')) return;
    S = Object.assign(blank(), p.state);
  } else {
    const bad = L.checkPlan(p); if (bad) { error = bad; return render(); }
    if (S.plan) { if (!confirm('Replace your plan? Your days, money log and ticks stay.')) return; p.money.cash = S.plan.money.cash; }
    S.plan = p;
  }
  error = ''; save(); navigator.storage?.persist?.(); tab = 'today'; render(); toast('Plan loaded');
}
const planInputs = () => [field('Paste your plan or a backup', '', h('textarea', { id: 'plan', autocapitalize: 'off', autocorrect: 'off', spellcheck: 'false' })), h('button', { class: 'wide', onclick: () => loadPlan($('plan').value) }, 'Load it'),
  field('Or pick the file', '', h('input', { type: 'file', accept: '.json,.txt,application/json,text/plain', onchange: e => { const f = e.target.files[0]; if (f) f.text().then(loadPlan); } }))];
async function backup() {
  S.savedAt = today(); save();
  const f = new File([JSON.stringify({ backup: 'daily-mot', state: S })], `daily-mot-backup-${today()}.json`, { type: 'application/json' });
  if (navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); } catch (e) { if (e.name !== 'AbortError') toast('Sharing failed. Try again.'); } }
  else { const u = URL.createObjectURL(f), a = h('a', { href: u, download: f.name }); a.click(); setTimeout(() => URL.revokeObjectURL(u), 5000); }
  render();
}
function viewSetup() {
  const key = getKey(), out = [h('h1', {}, 'Setup')];
  if (error) out.push(h('p', { class: 'err', role: 'alert' }, error));
  out.push(h('h2', {}, 'AI coach'), h('p', { class: 'soft' }, 'Make a free account at openrouter.ai, create a key and paste it here. Don’t add any credit. The key stays on this phone and only goes to OpenRouter.'),
    field('OpenRouter key', key ? 'Saved. Paste a new one to replace it.' : '', h('input', { id: 'key', type: 'password', autocomplete: 'off', placeholder: key ? '••••••••' : 'sk-or-…' })),
    field('Model', 'openrouter/free picks a free one for you', h('input', { id: 'model', type: 'text', value: S.model, autocapitalize: 'off', autocorrect: 'off', spellcheck: 'false' })),
    h('div', { class: 'row' }, h('button', { disabled: !!busy, onclick: () => { const k = $('key').value.trim(); if (k) localStorage.setItem(KEYSTORE, k); S.model = $('model').value.trim() || 'openrouter/free'; save(); work('test', async () => { await ask([{ role: 'user', content: 'Reply with the word: ready' }], 400); toast('AI is working'); }); } }, busy === 'test' ? 'Testing' : 'Save and test'),
      key && h('button', { class: 'plain', onclick: () => { localStorage.removeItem(KEYSTORE); render(); toast('Key removed'); } }, 'Remove key')),
    h('p', { class: 'small soft gap' }, 'Free AI companies may keep or learn from what you send. Don’t type in bank details, passwords or anything you’d hate to see leaked.'));
  out.push(h('h2', {}, 'Backup'), h('p', { class: 'soft' }, `Everything lives on this phone only. ${S.savedAt ? `Last backup ${niceDay(S.savedAt)}.` : 'You haven’t backed up yet.'} Your AI key isn’t included.`), h('button', { class: 'wide', onclick: backup }, 'Save a backup'));
  out.push(h('h2', {}, 'Change plan'), planInputs());
  out.push(h('h2', {}, 'Start again'), h('button', { class: 'danger wide', onclick: () => { if (confirm('Delete your plan, money log, history and AI key from this phone? This can’t be undone.')) { localStorage.removeItem(STORE); localStorage.removeItem(KEYSTORE); S = blank(); tab = 'today'; render(); } } }, 'Delete everything'));
  return out;
}
function viewWelcome() {
  // iOS keeps home screen apps' storage apart from Safari's, so set-up has to happen inside the installed app.
  const installed = navigator.standalone || matchMedia('(display-mode: standalone)').matches, ios = /iPhone|iPad/.test(navigator.userAgent);
  const out = [h('p', { class: 'plate', 'aria-hidden': 'true' }, h('span', { class: 'band' }), h('span', { class: 'reg' }, 'DAILY MOT')), h('h2', {}, ios && !installed ? 'Put it on your Home Screen first' : 'Load your plan')];
  if (ios && !installed) return [...out, h('p', {}, 'In Safari, tap Share, then Add to Home Screen. Open Daily MOT from there and load your plan. Anything you set up in Safari won’t carry over.')];
  if (error) out.push(h('p', { class: 'err', role: 'alert' }, error));
  return [...out, h('p', {}, 'Your plan stays on this phone.'), planInputs()];
}

/* ---------- Render ---------- */
const TABS = { today: ['Today', viewToday], money: ['Money', viewMoney], goals: ['Goals', viewGoals], coach: ['Coach', viewCoach], setup: ['Setup', viewSetup] };
function render() {
  const keep = ['daynote', 'say', 'amt', 'what'].map(id => [id, $(id)?.value]).filter(x => x[1]);
  if (!S.plan) { $('tabs').replaceChildren(); $('view').replaceChildren(...viewWelcome().flat(9)); return; }
  $('view').replaceChildren(...TABS[tab][1]().flat(9).filter(Boolean));
  if (busy || tab === 'today') for (const [id, v] of keep) if ($(id) && !$(id).value) $(id).value = v;
  $('tabs').replaceChildren(...Object.entries(TABS).map(([k, [name]]) => h('button', { 'aria-current': k === tab ? 'page' : null, onclick: () => { tab = k; error = ''; buy = null; render(); scrollTo(0, 0); } }, name)));
}
let seenDay = today();
document.addEventListener('visibilitychange', () => { if (!document.hidden && today() !== seenDay) { seenDay = today(); render(); } });
render();
if ('serviceWorker' in navigator && location.protocol === 'https:' || location.hostname === 'localhost') navigator.serviceWorker?.register('sw.js');
})();
