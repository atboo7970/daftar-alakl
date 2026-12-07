const chat = document.getElementById('chat');
const daybar = document.getElementById('daybar');
const todayEl = document.getElementById('today');
const form = document.getElementById('composer');
const input = document.getElementById('text');

const MEALS = ['فطار', 'غدا', 'عشا', 'سناك'];
let lastDraft = null;
let lastText = '';

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text !== undefined) n.textContent = text;
  return n;
}

function scroll() { chat.scrollTop = chat.scrollHeight; }

function bubble(who, text) {
  const row = el('div', 'row ' + who);
  row.appendChild(el('div', 'bubble', text));
  chat.appendChild(row);
  scroll();
  return row;
}

function botCard() {
  const row = el('div', 'row bot');
  const card = el('div', 'bubble card');
  row.appendChild(card);
  chat.appendChild(row);
  scroll();
  return card;
}

function errCard(text) {
  const c = botCard();
  c.classList.add('err');
  c.textContent = text;
  scroll();
}

async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: 'POST',
    headers: {'content-type': 'application/json'},
    body: JSON.stringify(body)
  };
  const r = await fetch(path, opts);
  let j = {};
  try { j = await r.json(); } catch (e) { j = {error: 'رد غير مفهوم من السيرفر.'}; }
  return j;
}

function num(n) { return Number(n || 0).toLocaleString('ar-EG'); }

async function loadDay() {
  const j = await api('/api/day');
  if (!j.ok) { location.href = '/login.html'; return; }
  daybar.innerHTML = '';
  const p1 = el('div', 'pill');
  p1.innerHTML = 'أكلت النهارده <b>' + num(j.total) + '</b>';
  const p2 = el('div', 'pill');
  p2.innerHTML = 'الهدف <b>' + num(j.goal) + '</b>';
  const p3 = el('div', 'pill');
  p3.innerHTML = (j.remaining >= 0 ? 'فاضل ' : 'زيادة ') + '<b>' + num(Math.abs(j.remaining)) + '</b>';
  daybar.appendChild(p1); daybar.appendChild(p2); daybar.appendChild(p3);
  todayEl.textContent = j.day;
}

function metaLine(d) {
  const bits = [];
  if (d.meal) bits.push(d.meal);
  if (d.day) bits.push(d.day);
  return bits.join(' • ');
}

function renderAdd(d) {
  const card = botCard();
  const items = d.items || [];
  if (!items.length) {
    card.appendChild(el('div', 'lead', 'مفهمتش أكل في الجملة دي.'));
    const q = el('div', 'ask', 'اكتب اسم الأكلة زي ما بتقولها في البيت.');
    card.appendChild(q);
    return;
  }
  card.appendChild(el('div', 'lead', 'فهمت إنك أكلت:'));
  let total = 0;
  items.forEach((it) => {
    const row = el('div', 'item');
    const nm = el('div', 'nm', it.name);
    const house = (it.src === 'بيت' || !it.src);
    const tag = el('span', 'badge', house ? 'تقديري' : ('المصدر: USDA ' + it.sid));
    if (!house) tag.classList.add('badge-src');
    nm.appendChild(document.createTextNode(' '));
    nm.appendChild(tag);
    if (it.add_label) {
      const ak = Number(it.add_kcal) || 0;
      const sign = ak >= 0 ? ' + ' : ' − ';
      const addEl = el('span', 'add', sign + it.add_label + ' ' + num(Math.abs(ak)) + ' (مفترض)');
      nm.appendChild(addEl);
    }
    row.appendChild(nm);
    const q = el('div', 'qt', num(it.portions) + ' × ' + it.unit + (it.assumed ? (house ? ' (تقديري)' : ' (مفترض)') : ''));
    row.appendChild(q);
    row.appendChild(el('div', 'kc', num(it.kcal)));
    card.appendChild(row);
    total += Number(it.kcal || 0);
  });
  const tot = el('div', 'total');
  tot.appendChild(el('span', '', 'المجموع'));
  tot.appendChild(el('span', '', num(total) + ' سعرة'));
  card.appendChild(tot);
  card.appendChild(el('div', 'meta', 'هتتسجل على ' + (d.meal || '') + ' يوم ' + (d.day || '')));

  const asks = d.asks || [];
  if (asks.length) {
    const a = asks[0];
    card.appendChild(el('div', 'ask', a.q ? a.q : ('مش متأكد من «' + a.word + '». تقصد إيه؟')));
    const chips = el('div', 'chips');
    (a.options || []).forEach((o) => {
      const nm = o.name || o.n || '';
      const lbl = nm + (o.kcal ? ' · ' + num(o.kcal) + ' سعرة' : '');
      const b = el('button', 'chip', lbl);
      b.addEventListener('click', () => correctWith(a.word, nm, card));
      chips.appendChild(b);
    });
    if (!(a.options || []).length) {
      const b = el('button', 'chip', 'مش عارف، سيبها');
      b.addEventListener('click', () => card.remove());
      chips.appendChild(b);
    }
    card.appendChild(chips);
  }

  const actions = el('div', 'actions');
  const yes = el('button', 'btn btn-primary', 'أيوه، سجّلها');
  yes.addEventListener('click', () => confirmDraft(d, card));
  const fix = el('button', 'btn btn-secondary', 'لأ، صحّح');
  fix.addEventListener('click', () => startFix(d, card));
  actions.appendChild(yes);
  actions.appendChild(fix);
  card.appendChild(actions);
  lastDraft = d;
  scroll();
}

function renderRemove(d) {
  const card = botCard();
  const names = (d.items || []).map((i) => i.name).join('، ');
  card.appendChild(el('div', 'lead', names ? ('هشيل من دفتر النهارده: ' + names) : 'هشيل آخر حاجة سجلتها.'));
  const actions = el('div', 'actions');
  const yes = el('button', 'btn btn-primary', 'أيوه، امسح');
  yes.addEventListener('click', async () => {
    const j = await api('/api/undo', {id: ''});
    card.remove();
    if (j.ok) { bubble('bot', 'مسحت آخر سطر.'); } else { errCard(j.error || 'مش قادر أمسح.'); }
    loadDay();
  });
  actions.appendChild(yes);
  card.appendChild(actions);
  scroll();
}

async function confirmDraft(d, card) {
  const j = await api('/api/confirm', {day: d.day, meal: d.meal, items: d.items});
  card.remove();
  if (!j.ok) { errCard(j.error || 'مش قادر أسجل.'); return; }
  bubble('bot', 'سجّلت ' + num((d.items || []).length) + ' أكل (' + num(j.kcal) + ' سعرة) على ' + d.meal + '.');
  loadDay();
}

async function correctWith(phrase, name, card) {
  const j = await api('/api/correct', {phrase: phrase, name: name});
  if (!j.ok) { errCard(j.error || 'مش قادر أحفظ التصحيح.'); return; }
  if (card) card.remove();
  bubble('bot', 'تمام، «' + phrase + '» = ' + name + '. هفهمها كده من المرة الجاية.');
  if (lastText) { input.value = lastText; form.requestSubmit(); }
}

function startFix(d, card) {
  const unknown = (d.asks || []).map((a) => a.word);
  const names = (d.items || []).map((i) => i.name);
  const words = unknown.length ? unknown : names;
  card.remove();
  const c = botCard();
  c.appendChild(el('div', 'lead', 'أنهي كلمة غلط؟'));
  const chips = el('div', 'chips');
  words.forEach((w) => {
    const b = el('button', 'chip', w);
    b.addEventListener('click', () => searchFor(w, c));
    chips.appendChild(b);
  });
  c.appendChild(chips);
}

function variants(w) {
  const out = [w];
  ['بال', 'وال', 'ال', 'و'].forEach((p) => {
    if (w.startsWith(p) && w.length > p.length + 2 && out.indexOf(w.slice(p.length)) < 0) out.push(w.slice(p.length));
  });
  return out;
}

async function searchFor(word, card) {
  let j = {items: []};
  for (const v of variants(word)) {
    j = await api('/api/search?q=' + encodeURIComponent(v));
    if ((j.items || []).length) break;
  }
  card.remove();
  const c = botCard();
  c.appendChild(el('div', 'lead', '«' + word + '» تقصد أنهي واحدة؟'));
  const chips = el('div', 'chips');
  (j.items || []).slice(0, 8).forEach((o) => {
    const nm = o.name || o.n || '';
    const kc = (o.kcal !== undefined ? o.kcal : o.k);
    const b = el('button', 'chip', nm + ' · ' + num(kc));
    b.addEventListener('click', () => correctWith(word, nm, c));
    chips.appendChild(b);
  });
  if (!(j.items || []).length) {
    c.appendChild(el('div', 'ask', 'مفيش أكل بالاسم ده في الجدول.'));
  }
  c.appendChild(chips);
}

function renderReply(d) {
  if (d.error) { errCard(d.error); return; }
  if (d.intent === 'remove') { renderRemove(d); return; }
  if (d.intent === 'negate') {
    bubble('bot', 'تمام، مش هسجل حاجة.');
    return;
  }
  if (d.intent === 'query') {
    loadDay();
    bubble('bot', 'شوف تحت مجموع النهارده.');
    return;
  }
  renderAdd(d);
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  input.value = '';
  bubble('me', text);
  lastText = text;
  const j = await api('/api/chat', {text: text});
  renderReply(j);
});

(async () => {
  const me = await api('/api/me');
  if (!me.ok) { location.href = '/login.html'; return; }
  loadDay();
  bubble('bot', 'أهلاً ' + me.username + '. اكتب اللي أكلته زي ما بتحكي: «اكلت نص كيلو فراخ وطبقين رز» وأنا أفهم وأحسب.');
})();
