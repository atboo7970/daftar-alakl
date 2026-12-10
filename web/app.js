const chat = document.getElementById('chat');
const daybar = document.getElementById('daybar');
const form = document.getElementById('composer');
const input = document.getElementById('text');

const MEALS = ['فطار', 'غدا', 'عشا', 'سناك'];
const MEAL_AR = {'فطار': 'الفطار', 'غدا': 'الغدا', 'عشا': 'العشا', 'سناك': 'سناك'};
const MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر'];
let lastDraft = null;
let lastText = '';

// المساحة الظاهرة بس، مش ١٠٠vh: شريط العنوان والكيبورد بيقصّوا منها.
function fitViewport() {
  const vv = window.visualViewport;
  const h = Math.round(vv ? vv.height : window.innerHeight);
  if (h > 0) document.documentElement.style.setProperty('--app-h', h + 'px');
}
fitViewport();
window.addEventListener('resize', fitViewport);
window.addEventListener('orientationchange', fitViewport);
if (window.visualViewport) {
  window.visualViewport.addEventListener('resize', fitViewport);
}

function bare(n) {
  // أرقام من غير فاصل آلاف: السنة ٢٠٢٦ مش ٢٬٠٢٦
  return Number(n || 0).toLocaleString('ar-EG', {useGrouping: false});
}

function fmtDay(iso) {
  const p = String(iso || '').split('-');
  if (p.length < 3) return String(iso || '');
  const m = Number(p[1]) - 1;
  return bare(Number(p[2])) + ' ' + (MONTHS[m] || '') + ' ' + bare(Number(p[0]));
}

function fmtMeal(m) {
  return MEAL_AR[m] || m || '';
}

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

function errCard(text, retry) {
  const c = botCard();
  c.classList.add('err');
  c.textContent = text;
  if (retry) {
    const actions = el('div', 'actions');
    const b = el('button', 'btn btn-secondary', 'جرّب تاني');
    b.addEventListener('click', () => { c.remove(); retry(); });
    actions.appendChild(b);
    c.appendChild(actions);
  }
  scroll();
}

// زرار مشغول: مقفول وباين عليه إنه شغال
function setBusy(btn, on) {
  if (!btn) return;
  btn.disabled = !!on;
  btn.classList.toggle('is-busy', !!on);
}

// أول ما الصفحة تفتح: هيكل بيفضح إن فيه حاجة بتحصل، مش شاشة فاضية
function skeletonChat() {
  const row = el('div', 'row bot');
  const card = el('div', 'bubble card skel-card');
  card.appendChild(el('div', 'skel skel-line w60'));
  card.appendChild(el('div', 'skel skel-line w90'));
  card.appendChild(el('div', 'skel skel-line w75'));
  row.appendChild(card);
  chat.appendChild(row);
  return row;
}

function skeletonDay() {
  daybar.innerHTML = '';
  for (let i = 0; i < 3; i++) {
    const p = el('div', 'pill skel-pill');
    daybar.appendChild(p);
  }
}

async function api(path, body) {
  const opts = body === undefined ? {} : {
    method: 'POST',
    headers: {'content-type': 'application/json'},
    body: JSON.stringify(body)
  };
  // من غير مهلة، أي طلب بيتعلّق بيسيب الشاشة سايبة للأبد.
  const ctl = new AbortController();
  opts.signal = ctl.signal;
  const timer = setTimeout(() => ctl.abort(), 20000);
  let r;
  try {
    r = await fetch(path, opts);
  } catch (e) {
    clearTimeout(timer);
    return {error: 'خد وقت أطول من اللازم ومفيش رد. جرّب تاني.', net: true};
  }
  clearTimeout(timer);
  let j = {};
  try { j = await r.json(); } catch (e) { j = {error: 'رد غير مفهوم من السيرفر.'}; }
  if (r.status === 401 && path !== '/api/me') { j.ok = false; j.auth = true; }
  return j;
}

function num(n) { return Number(n || 0).toLocaleString('ar-EG'); }

async function loadDay() {
  skeletonDay();
  const j = await api('/api/day');
  if (!j.ok) { location.href = '/login.html'; return; }
  daybar.innerHTML = '';
  const p0 = el('div', 'pill pill-day');
  p0.textContent = fmtDay(j.day);
  daybar.appendChild(p0);
  const p1 = el('div', 'pill');
  p1.innerHTML = 'أكلت <b>' + num(j.total) + '</b>';
  const p2 = el('div', 'pill');
  p2.innerHTML = 'الهدف <b>' + num(j.goal) + '</b>';
  const p3 = el('div', 'pill');
  p3.innerHTML = (j.remaining >= 0 ? 'فاضل ' : 'زيادة ') + '<b>' + num(Math.abs(j.remaining)) + '</b>';
  daybar.appendChild(p1); daybar.appendChild(p2); daybar.appendChild(p3);
}

function metaLine(d) {
  const bits = [];
  if (d.meal) bits.push(d.meal);
  if (d.day) bits.push(d.day);
  return bits.join(' • ');
}

function scaleItem(d, it, f, card) {
  it.portions = Math.round(Number(it.portions) * f * 100) / 100;
  it.grams = Math.round(Number(it.grams) * f);
  it.kcal = Math.round(Number(it.kcal) * f);
  it.assumed = false;
  card.remove();
  renderAdd(d);
}

function renderAdd(d) {
  const card = botCard();
  const items = d.items || [];
  if (!items.length) {
    // الأكلة مش في الجدول: سؤال، ومفيش رقم مخترع يتسجل.
    const asks0 = d.asks || [];
    if (asks0.length) {
      const a0 = asks0[0];
      card.appendChild(el('div', 'lead', 'الأكلة دي مش في الجدول، ومش هسجل رقم من عندي.'));
      card.appendChild(el('div', 'ask', a0.q ? a0.q : ('مش متأكد من «' + a0.word + '». تقصد إيه؟')));
      const chips0 = el('div', 'chips');
      (a0.options || []).forEach((o) => {
        const nm0 = o.name || o.n || '';
        const lbl0 = nm0 + (o.kcal ? ' · ' + num(o.kcal) + ' سعرة' : '');
        const b0 = el('button', 'chip', lbl0);
        b0.addEventListener('click', () => correctWith(a0.word, nm0, card));
        chips0.appendChild(b0);
      });
      card.appendChild(chips0);
      if (a0.needs_kcal) {
        // مفيش مرشح في الجدول: بناخد الرقم منه هو، وبنحفظه عشان المرة الجاية تبقى معروفة.
        const box = el('div', 'chips');
        const inp = el('input');
        inp.type = 'text';
        inp.inputMode = 'numeric';
        inp.placeholder = 'كام سعرة تقريبًا؟';
        inp.className = 'kcalin';
        const save = el('button', 'chip', 'احفظها');
        save.addEventListener('click', async () => {
          const n = parseInt(String(inp.value).replace(/[^0-9]/g, ''), 10);
          if (!n) { inp.focus(); return; }
          setBusy(save, true);
          const j = await api('/api/correct', {phrase: a0.word, name: a0.word, kcal: n, unit: 'حصة'});
          setBusy(save, false);
          if (!j.ok) { errCard(j.error || 'مش قادر أحفظها.'); return; }
          card.remove();
          bubble('bot', 'تمام، «' + a0.word + '» = ' + num(n) + ' سعرة. هعرفها من المرة الجاية.');
        });
        box.appendChild(inp);
        box.appendChild(save);
        card.appendChild(box);
      }
      card.appendChild(el('div', 'meta', 'مش لاقيها؟ اكتب اسمها في الشات وأنا هحفظها ليك.'));
      return;
    }
    card.appendChild(el('div', 'lead', 'مش لاقي أكل في الكلام ده.'));
    const q = el('div', 'ask', 'اكتب اسم الأكلة زي ما بتقولها في البيت، زي: اكلت طبق كشري.');
    card.appendChild(q);
    return;
  }
  const anyEstimate = items.some((x) => x.estimated);
  card.appendChild(el('div', 'lead', anyEstimate ? 'الأكلة دي مش في الجدول، فده تقدير — تقدر تعدّله:' : 'فهمت إنك أكلت:'));
  let total = 0;
  items.forEach((it) => {
    const row = el('div', 'item');
    const nm = el('div', 'nm', it.name);
    const house = (it.src === 'بيت' || !it.src);
    let tagText = 'تقديري';
    if (it.estimated) tagText = 'تقدير';
    else if (it.src === 'من عندك') tagText = 'من عندك';
    else if (!house) tagText = 'المصدر: USDA ' + it.sid;
    const tag = el('span', 'badge', tagText);
    if (!house || it.estimated) tag.classList.add('badge-src');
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
    if (it.estimated) {
      const er = el('div', 'guessrow');
      er.appendChild(el('span', 'guesslbl', 'مش في الجدول — تقدير من غير رقم موثّق'));
      card.appendChild(er);
    }
    // كمية مفترضة: بنقول افترضنا إيه جنب الرقم، وبنخليه يعدّلها بضغطة
    if (it.assumed) {
      const ar = el('div', 'guessrow');
      ar.appendChild(el('span', 'guesslbl', 'افترضنا ' + num(it.portions) + ' × ' + it.unit + ' ≈ ' + num(it.grams) + ' جم'));
      const half = el('button', 'chip guess', 'نص');
      half.addEventListener('click', () => scaleItem(d, it, 0.5, card));
      const dbl = el('button', 'chip guess', 'ضعف');
      dbl.addEventListener('click', () => scaleItem(d, it, 2, card));
      ar.appendChild(half);
      ar.appendChild(dbl);
      card.appendChild(ar);
    }
    // مطابقة مش متأكد منها: بنوريها كتخمين وبنخلي التصحيح على طول
    if (it.conf !== undefined && Number(it.conf) < 75) {
      const gr = el('div', 'guessrow');
      gr.appendChild(el('span', 'guesslbl', 'تخميني'));
      const b = el('button', 'chip guess', 'مش ده؟');
      b.addEventListener('click', () => searchFor(it.base || it.name, card));
      gr.appendChild(b);
      card.appendChild(gr);
    }
    total += Number(it.kcal || 0);
  });
  const tot = el('div', 'total');
  tot.appendChild(el('span', '', 'المجموع'));
  tot.appendChild(el('span', '', num(total) + ' سعرة'));
  card.appendChild(tot);
  card.appendChild(el('div', 'meta', 'هتتسجل على وجبة ' + fmtMeal(d.meal) + ' يوم ' + fmtDay(d.day)));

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
  yes.addEventListener('click', () => confirmDraft(d, card, yes));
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

async function confirmDraft(d, card, btn) {
  setBusy(btn, true);
  const items = (d.items || []).map((x) => ({name: x.name, unit: x.unit, portions: x.portions, kcal: x.kcal, est: x.estimated ? 1 : 0}));
  const j = await api('/api/confirm', {day: d.day, meal: d.meal, items: items});
  setBusy(btn, false);
  card.classList.add('leaving');
  setTimeout(() => card.remove(), 180);
  if (!j.ok) {
    errCard(j.error || 'مش قادر أسجل.', () => {});
    return;
  }
  bubble('bot', 'سجّلت ' + num((d.items || []).length) + ' أكل (' + num(j.kcal) + ' سعرة) على ' + fmtMeal(d.meal) + '.');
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

function renderReply(d, retry) {
  if (d.error) { errCard(d.error, retry); return; }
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

function thinking() {
  const row = el('div', 'row bot');
  const card = el('div', 'bubble');
  card.setAttribute('aria-label', 'بفهم الجملة');
  const dots = el('span', 'typing');
  dots.appendChild(el('i'));
  dots.appendChild(el('i'));
  dots.appendChild(el('i'));
  card.appendChild(dots);
  row.appendChild(card);
  chat.appendChild(row);
  scroll();
  return row;
}

let sending = false;

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  if (sending) return;
  const text = input.value.trim();
  if (!text) return;
  sending = true;
  const sendBtn = document.getElementById('send');
  setBusy(sendBtn, true);
  input.value = '';
  bubble('me', text);
  lastText = text;
  const waitRow = thinking();
  const j = await api('/api/chat', {text: text});
  waitRow.remove();
  sending = false;
  setBusy(sendBtn, false);
  if (j.auth) { location.href = '/login.html'; return; }
  renderReply(j, () => {
    const again = lastText;
    if (!again) return;
    input.value = again;
    form.requestSubmit();
  });
  scroll();
});

(async () => {
  const boot = skeletonChat();
  const me = await api('/api/me');
  boot.remove();
  if (!me.ok) { location.href = '/login.html'; return; }
  loadDay();
  bubble('bot', 'أهلاً ' + me.username + '. اكتب اللي أكلته زي ما بتحكي: «اكلت نص كيلو فراخ وطبقين رز» وأنا أفهم وأحسب.');
})();
