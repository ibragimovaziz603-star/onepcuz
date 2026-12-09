const tg = window.Telegram?.WebApp;
if (tg) { tg.ready(); tg.expand(); tg.setHeaderColor?.('#0b0f17'); tg.setBackgroundColor?.('#0b0f17'); }

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');

async function api(path, body = {}) {
  try {
    const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ initData: tg?.initData || '', ...body }) });
    return await r.json();
  } catch (e) { toast('Server bilan aloqa yo‘q'); return { ok: false, error: 'net' }; }
}
function toast(m) {
  const t = $('toast'); t.textContent = m; t.classList.add('on');
  clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove('on'), 2800);
}
const ERR = { phone: 'Telefon raqam noto‘g‘ri', name: 'Ismni kiriting', empty: 'Mahsulot topilmadi', net: '', auth: 'Telegram ichida oching' };
const errMsg = e => ERR[e] ?? 'Xatolik, qayta urinib ko‘ring';

let S = { admin: false, bot: '', me: {}, cats: [], cartN: 0, shop: '', pickup: '' };
let CAT = null, current = { name: 'home' }, stack = [], lastTab = 'home', RT = 0, CART = [], P = null, KIND = 'delivery';

function badge() { const b = $('badge'); b.hidden = !S.cartN; b.textContent = S.cartN; }
function tab(name) { stack = []; lastTab = name; current = { name }; render(); }
function go(name, p = {}) { stack.push(current); current = { name, ...p }; render(); }
function back() { if (stack.length) { current = stack.pop(); render(); } }
function openBot(param) {
  tg?.openTelegramLink(`https://t.me/${S.bot}?start=${param}`);
  setTimeout(() => tg?.close(), 400);
}
function ask(msg, cb) { tg?.showConfirm ? tg.showConfirm(msg, ok => ok && cb()) : (confirm(msg) && cb()); }

function render() {
  RT++;
  const n = current.name;
  $('nav').classList.toggle('hide', n === 'product' || n === 'checkout');
  document.querySelectorAll('nav button').forEach(b => b.classList.toggle('on', b.dataset.t === lastTab));
  if (tg?.BackButton) stack.length ? tg.BackButton.show() : tg.BackButton.hide();
  badge();
  ({ home: rHome, cart: rCart, profile: rProfile, saved: rSaved, history: rHistory,
     product: rProduct, checkout: rCheckout, done: rDone })[n]();
  window.scrollTo(0, 0);
}

function carousel(slides, cls = '') {
  return `<div class="carwrap ${cls}"><div class="car">${slides.join('')}</div>
    <div class="dots">${slides.map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')}</div></div>`;
}
document.addEventListener('scroll', e => {
  const c = e.target; if (!c.classList?.contains('car')) return;
  const i = Math.round(c.scrollLeft / c.clientWidth);
  c.nextElementSibling?.querySelectorAll('i').forEach((d, k) => d.classList.toggle('on', k === i));
}, true);
setInterval(() => {
  document.querySelectorAll('.car').forEach(c => {
    if (c.scrollWidth <= c.clientWidth + 2) return;
    const w = c.clientWidth, next = Math.round(c.scrollLeft / w) + 1;
    c.scrollTo({ left: next * w >= c.scrollWidth - 2 ? 0 : next * w, behavior: 'smooth' });
  });
}, 3000);

const stars = a => '★'.repeat(Math.round(a)) + '☆'.repeat(5 - Math.round(a));
const card = p => `<div class="card" onclick="openP(${p.id})">
  <div class="im"><img loading="lazy" src="${p.photos[0]}" alt=""></div>
  <div class="meta"><div class="nm">${esc(p.name)}</div><div class="rt">${p.cnt ? '★ ' + p.avg + ' (' + p.cnt + ')' : '☆ baho yo‘q'}</div></div>
  <div class="pr">${fmt(p.price)} so‘m</div></div>`;
const openP = id => go('product', { id });

function header() {
  const ch = (S.me.name || 'A').trim()[0]?.toUpperCase() || 'A';
  return `<div class="top"><b class="logo">${esc(S.shop)}</b><button class="ava" onclick="tab('profile')">${esc(ch)}</button></div>`;
}
function menuBar() {
  return `<div class="chips">${S.admin ? '<button class="chip plus" onclick="addCat()">＋</button>' : ''}
    ${S.cats.map(c => `<button class="chip ${CAT === c.id ? 'on' : ''}" onclick="setCat(${c.id})">${esc(c.name)}</button>`).join('')}</div>`;
}
function setCat(id) { CAT = CAT === id ? null : id; current = { name: 'home' }; render(); }

async function rHome() {
  const tk = RT;
  if (CAT !== null && !S.cats.some(c => c.id === CAT)) CAT = null;
  $('view').innerHTML = header() + menuBar() + '<div id="body"><div class="skel"></div></div>';
  let html = '';
  if (CAT === null) {
    const r = await api('/api/home'); if (tk !== RT) return;
    if (r.featured?.length) {
      html += carousel(r.featured.map(p => `<div class="slide" onclick="openP(${p.id})"><img src="${p.photos[0]}" alt="">
        <div class="cap"><b>${esc(p.name)}</b><span>${fmt(p.price)} so‘m</span></div></div>`));
    }
    if (r.latest?.length) html += `<h3>Yangi mahsulotlar</h3><div class="grid">${r.latest.map(card).join('')}</div>`;
    else html += `<p class="empty">${S.admin ? 'Yuqoridagi ＋ tugmasi bilan birinchi menyuni qo‘shing.' : 'Do‘kon tez orada to‘ldiriladi.'}</p>`;
  } else {
    const r = await api('/api/products', { cat: CAT }); if (tk !== RT) return;
    html += `<div class="grid">${S.admin ? '<div class="card add" onclick="addProduct()">＋</div>' : ''}${(r.items || []).map(card).join('')}</div>`;
    if (!r.items?.length && !S.admin) html += '<p class="empty">Bu menyuda hozircha mahsulot yo‘q.</p>';
    if (S.admin) html += '<button class="danger" onclick="delCat()">🗑 Bu menyuni o‘chirish</button>';
  }
  $('body').innerHTML = html;
}

function addCat() {
  $('modal').innerHTML = `<div class="mbox"><h3>Yangi menyu</h3><input id="catn" maxlength="30" placeholder="Masalan: Komputer">
    <div class="mrow"><button class="ghost" onclick="closeM()">Bekor</button><button class="cta" onclick="saveCat()">Qo‘shish</button></div></div>`;
  $('modal').classList.add('on'); setTimeout(() => $('catn').focus(), 50);
}
function closeM() { $('modal').classList.remove('on'); }
async function saveCat() {
  const name = $('catn').value.trim(); if (!name) return;
  const r = await api('/api/cat/add', { name });
  if (r.ok) { S.cats.push({ id: r.id, name }); CAT = r.id; closeM(); current = { name: 'home' }; render(); }
  else toast(errMsg(r.error));
}
function delCat() {
  ask('Menyu va undagi barcha mahsulotlar o‘chiriladi. Davom etasizmi?', async () => {
    const r = await api('/api/cat/del', { id: CAT });
    if (r.ok) { S.cats = S.cats.filter(c => c.id !== CAT); CAT = null; render(); }
  });
}
function addProduct() { openBot('add_' + CAT); }
function delProduct(id) {
  ask('Mahsulot o‘chirilsinmi?', async () => {
    const r = await api('/api/product/del', { id });
    if (r.ok) { toast('O‘chirildi'); back(); }
  });
}

async function rProduct() {
  const tk = RT;
  $('view').innerHTML = '<div class="skel"></div>';
  const r = await api('/api/product', { id: current.id }); if (tk !== RT) return;
  if (!r.ok) { $('view').innerHTML = '<button class="bk" onclick="back()">←</button><p class="empty">Mahsulot topilmadi</p>'; return; }
  P = r; const p = r.p;
  $('view').innerHTML = `<button class="bk" onclick="back()">←</button>
    ${carousel(p.photos.map(u => `<div class="slide"><img src="${u}" alt=""></div>`), 'big')}
    <div class="pbody">
      <h2>${esc(p.name)}</h2>
      <div class="rate"><span id="stars">${stars(p.avg)}</span><b id="avg">${p.cnt ? p.avg : '—'}</b><small id="cnt">(${p.cnt} ta baho)</small></div>
      <div class="bigprice">${fmt(p.price)} <small>so‘m</small></div>
      <p class="desc">${esc(p.desc)}</p>
      <div class="myrate"><small>Baholang:</small><span id="myr">${[1,2,3,4,5].map(n => `<button class="st ${n <= r.mine ? 'on' : ''}" onclick="rate(${n})">★</button>`).join('')}</span></div>
      ${S.admin ? `<button class="danger" onclick="delProduct(${p.id})">🗑 Mahsulotni o‘chirish</button>` : ''}
    </div>
    <div class="buybar"><div class="bp">${fmt(p.price)} so‘m</div>
      <button class="ico ${r.fav ? 'on' : ''}" id="favb" onclick="toggleFav(${p.id})">${r.fav ? '♥' : '♡'}</button>
      <button class="cta" id="cartb" onclick="cartClick(${p.id})">${r.incart ? 'Savatda ✓' : '🛒 Savatga'}</button></div>`;
}
async function rate(n) {
  const r = await api('/api/rate', { id: P.p.id, stars: n }); if (!r.ok) return;
  $('stars').textContent = stars(r.avg); $('avg').textContent = r.avg; $('cnt').textContent = `(${r.cnt} ta baho)`;
  document.querySelectorAll('#myr .st').forEach((b, i) => b.classList.toggle('on', i < n));
  toast('Rahmat! Bahoyingiz qabul qilindi');
}
async function toggleFav(id) {
  const r = await api('/api/fav', { id }); if (!r.ok) return;
  const b = $('favb'); b.textContent = r.fav ? '♥' : '♡'; b.classList.toggle('on', r.fav);
  toast(r.fav ? 'Saqlandi' : 'Saqlanganlardan olindi');
}
async function cartClick(id) {
  if (P.incart) { tab('cart'); return; }
  const r = await api('/api/cart/add', { id }); if (!r.ok) return;
  P.incart = true; S.cartN = r.cartN; badge();
  const b = $('cartb'); b.textContent = 'Savatda ✓'; toast('Savatga qo‘shildi');
}

const crow = i => `<div class="crow"><div class="ct"><img src="${i.photo}" onclick="openP(${i.id})" alt="">
  <div class="ci"><div class="nm">${esc(i.name)}</div><div class="pr">${fmt(i.price)} so‘m</div>
    <div class="qty"><button onclick="qty(${i.id},${i.qty - 1})">−</button><b>${i.qty}</b><button onclick="qty(${i.id},${i.qty + 1})">+</button></div></div>
  <button class="x" onclick="qty(${i.id},0)">✕</button></div>
  <button class="mini" onclick="checkout([${i.id}])">Rasmiylashtirish</button></div>`;

async function rCart() {
  const tk = RT;
  $('view').innerHTML = '<h1>Savat</h1><div id="body"><div class="skel"></div></div>';
  const r = await api('/api/cart'); if (tk !== RT) return;
  CART = r.items || []; S.cartN = CART.reduce((a, i) => a + i.qty, 0); badge();
  $('body').innerHTML = CART.length
    ? CART.map(crow).join('') + `<div class="sumbar"><button class="cta wide" onclick="checkout(null)">Hammasi · ${fmt(r.total)} so‘m — Rasmiylashtirish</button></div>`
    : '<p class="empty">Savatingiz bo‘sh 🛒</p>';
}
async function qty(id, q) { await api('/api/cart/set', { id, qty: q }); render(); }
function checkout(ids) { go('checkout', { items: ids ? CART.filter(i => ids.includes(i.id)) : CART }); }

function rCheckout() {
  const items = current.items, total = items.reduce((a, i) => a + i.price * i.qty, 0);
  $('view').innerHTML = `<button class="bk" onclick="back()">←</button><h1 style="margin-top:46px">Rasmiylashtirish</h1>
    <div class="box">${items.map(i => `<div class="li"><span>${esc(i.name)} × ${i.qty}</span><b>${fmt(i.price * i.qty)}</b></div>`).join('')}
      <div class="li tot"><span>Jami</span><b>${fmt(total)} so‘m</b></div></div>
    <label>Ism</label><input id="cn" value="${esc(S.me.name)}">
    <label>Telefon raqam</label><input id="cp" type="tel" inputmode="tel" value="${esc(S.me.phone || '+998')}">
    <div class="seg"><button id="k1" onclick="setKind('delivery')">🚚 Dastavka</button><button id="k2" onclick="setKind('pickup')">🏪 O‘zim olaman</button></div>
    <p class="hint" id="kh"></p>
    <button class="cta wide" id="go" onclick="placeOrder()">Buyurtma berish</button>`;
  setKind('delivery');
}
function setKind(k) {
  KIND = k; $('k1').classList.toggle('on', k === 'delivery'); $('k2').classList.toggle('on', k === 'pickup');
  $('kh').textContent = k === 'delivery' ? 'Buyurtmadan so‘ng bot sizdan lokatsiyani so‘raydi. Admin siz bilan bog‘lanadi.' : 'Olib ketish manzili: ' + S.pickup;
}
async function placeOrder() {
  const b = $('go'); if (b.disabled) return; b.disabled = true;
  const r = await api('/api/checkout', { ids: current.items.map(i => i.id), kind: KIND, name: $('cn').value, phone: $('cp').value });
  if (!r.ok) { toast(errMsg(r.error)); b.disabled = false; return; }
  S.me.name = r.name; S.me.phone = r.phone; S.cartN = r.cartN;
  stack = []; current = { name: 'done', id: r.id, needLoc: r.need_loc }; render();
  if (r.need_loc) setTimeout(() => openBot('loc_' + r.id), 700);
}
function rDone() {
  const d = current;
  $('view').innerHTML = `<div class="donebox"><div class="okmark">✓</div><h2>Buyurtma #${d.id} qabul qilindi</h2>
    <p class="hint">${d.needLoc ? 'Endi botga o‘tib lokatsiyangizni yuboring. Shundan so‘ng buyurtma adminga boradi.' : 'Admin tez orada siz bilan bog‘lanadi. Olib ketish manzili: ' + esc(S.pickup)}</p>
    ${d.needLoc ? `<button class="cta wide" onclick="openBot('loc_${d.id}')">📍 Lokatsiya yuborish</button>` : ''}
    <button class="ghost" style="margin-top:10px;width:100%" onclick="tab('home')">Bosh sahifa</button></div>`;
}

function rProfile() {
  const m = S.me, ch = (m.name || 'A').trim()[0]?.toUpperCase();
  $('view').innerHTML = `<div class="prof"><div class="bigava">${esc(ch)}</div>${m.username ? '<small style="color:var(--mut)">@' + esc(m.username) + '</small>' : ''}${S.admin ? '<div class="hint">🔑 Admin</div>' : ''}</div>
    <div class="prow"><small>Ism familya</small><div id="f-name"><b>${esc(m.name)}</b><button class="pen" onclick="edit('name')">✏️</button></div></div>
    <div class="prow"><small>Telefon raqam</small><div id="f-phone"><b>${esc(m.phone || 'Kiritilmagan')}</b><button class="pen" onclick="edit('phone')">✏️</button></div></div>
    <div class="tiles"><button class="tile" onclick="go('history')"><span>🕘</span>Tarix</button>
      <button class="tile" onclick="go('saved')"><span>❤️</span>Saqlanganlar</button></div>`;
}
function edit(f) {
  $('f-' + f).innerHTML = `<input id="in-${f}" value="${esc(S.me[f] || (f === 'phone' ? '+998' : ''))}" ${f === 'phone' ? 'type="tel"' : ''}><button class="pen" onclick="saveField('${f}')">✔️</button>`;
  $('in-' + f).focus();
}
async function saveField(f) {
  const body = { name: S.me.name, phone: S.me.phone, [f]: $('in-' + f).value.trim() };
  const r = await api('/api/profile/save', body);
  if (r.ok) { S.me.name = r.name; S.me.phone = r.phone; toast('Saqlandi'); rProfile(); } else toast(errMsg(r.error));
}

let FAV = [];
async function rSaved() {
  const tk = RT;
  $('view').innerHTML = '<button class="bk" onclick="back()">←</button><h1 style="margin-top:46px">Saqlanganlar</h1><div id="body"><div class="skel"></div></div>';
  const r = await api('/api/favs'); if (tk !== RT) return;
  FAV = r.items || [];
  $('body').innerHTML = FAV.length ? FAV.map(i => `<div class="crow"><div class="ct"><img src="${i.photo}" onclick="openP(${i.id})" alt="">
      <div class="ci"><div class="nm">${esc(i.name)}</div><div class="pr">${fmt(i.price)} so‘m</div></div>
      <button class="x" onclick="unfav(${i.id})">✕</button></div>
      <button class="mini" onclick="addToCart(${i.id})">🛒 Savatga</button></div>`).join('')
    + `<div class="sumbar"><button class="cta wide" onclick="go('checkout',{items:FAV})">Rasmiylashtirish</button></div>`
    : '<p class="empty">Saqlangan mahsulotlar yo‘q ❤️</p>';
}
async function unfav(id) { await api('/api/fav', { id }); render(); }
async function addToCart(id) { const r = await api('/api/cart/add', { id }); if (r.ok) { S.cartN = r.cartN; badge(); toast('Savatga qo‘shildi'); } }

const ST = { need_loc: '📍 Lokatsiya kutilmoqda', new: '🆕 Qabul qilindi', delivering: '🚚 Yo‘lda', received: '✅ Qabul qilingan', not_received: '❌ Kelmadi' };
async function rHistory() {
  const tk = RT;
  $('view').innerHTML = '<button class="bk" onclick="back()">←</button><h1 style="margin-top:46px">Tarix</h1><div id="body"><div class="skel"></div></div>';
  const r = await api('/api/orders'); if (tk !== RT) return;
  $('body').innerHTML = (r.items || []).length ? r.items.map(o => `<div class="ord">
    <div class="oh"><b>#${o.id}</b><span class="stt ${o.status}">${ST[o.status] || o.status}</span></div>
    <small>${o.date} · ${o.kind === 'delivery' ? '🚚 Dastavka' : '🏪 O‘zi olib ketadi'}</small>
    <div style="margin-top:6px">${o.items.map(i => `<div class="li"><span>${esc(i.name)} × ${i.qty}</span><span>${fmt(i.price * i.qty)}</span></div>`).join('')}</div>
    <b>Jami: ${fmt(o.total)} so‘m</b>
    ${['new', 'delivering'].includes(o.status) ? `<div class="acts"><button class="ok" onclick="confirmOrder(${o.id},true)">✅ Qabul qildim</button><button class="no" onclick="confirmOrder(${o.id},false)">❌ Kelmadi</button></div>` : ''}
    ${o.status === 'need_loc' ? `<div class="acts"><button class="blue" onclick="openBot('loc_${o.id}')">📍 Lokatsiya yuborish</button></div>` : ''}
  </div>`).join('') : '<p class="empty">Hozircha buyurtmalar yo‘q 🕘</p>';
}
function confirmOrder(id, ok) {
  ask(ok ? 'Mahsulotni qabul qildingizmi?' : 'Mahsulot kelmadimi? Admin sizga bog‘lanadi.', async () => {
    const r = await api('/api/order/confirm', { id, ok });
    toast(r.ok ? 'Adminga yuborildi' : 'Xatolik'); render();
  });
}

(async function init() {
  $('view').innerHTML = '<div class="skel"></div>';
  const r = await api('/api/state');
  if (!r.ok) { $('view').innerHTML = '<p class="empty">Ilovani Telegram ichida oching.</p>'; $('nav').classList.add('hide'); return; }
  Object.assign(S, r);
  const c = new URLSearchParams(location.search).get('cat');
  if (c && /^\d+$/.test(c) && S.cats.some(x => x.id === +c)) CAT = +c;
  tg?.BackButton?.onClick(back);
  tab('home');
})();
