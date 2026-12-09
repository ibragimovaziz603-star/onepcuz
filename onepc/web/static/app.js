const tg = window.Telegram?.WebApp;
if (tg) { tg.ready(); tg.expand(); tg.setHeaderColor?.('#0a1220'); tg.setBackgroundColor?.('#0a1220'); }

const $ = id => document.getElementById(id);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

// ---------- tillar ----------
let L = 'uz';
const I = {
uz: { home:'Bosh sahifa', saved:'Saqlangan', cart:'Savat', profile:'Profil', all:'Hammasi', items:'Mahsulotlar', no_rate:'baho yo‘q',
  empty_admin:'Yuqoridagi ＋ tugmasi bilan birinchi menyuni qo‘shing.', empty_user:'Do‘kon tez orada to‘ldiriladi.', empty_cat:'Bu menyuda hozircha mahsulot yo‘q.',
  del_cat:'🗑 Bu menyuni o‘chirish', del_cat_q:'Menyu va undagi barcha mahsulotlar o‘chiriladi. Davom etasizmi?', del_prod:'🗑 Mahsulotni o‘chirish', del_prod_q:'Mahsulot o‘chirilsinmi?', deleted:'O‘chirildi',
  ratings:'{n} ta baho', rate_label:'Baholang:', rate_thanks:'Rahmat! Bahoyingiz qabul qilindi', to_cart:'🛒 Savatga', in_cart:'Savatda ✓', added:'Savatga qo‘shildi',
  fav_on:'Saqlandi', fav_off:'Saqlanganlardan olindi', cart_empty:'Savatingiz bo‘sh 🛒', checkout:'Rasmiylashtirish', all_btn:'Hammasi', total:'Jami', currency:'so‘m',
  name:'Ism', phone:'Telefon raqam', delivery:'🚚 Dastavka', pickup:'🏪 O‘zim olaman',
  d_hint:'Buyurtmadan so‘ng bot sizdan lokatsiyani so‘raydi. Admin siz bilan bog‘lanadi.', p_hint:'Olib ketish manzili: {a}. Admin faqat tayyorlaydi, siz o‘zingiz olib ketasiz.',
  place:'Buyurtma berish', order_ok:'Buyurtma #{id} qabul qilindi', done_loc:'Endi botga o‘tib lokatsiyangizni yuboring. Shundan so‘ng buyurtma adminga boradi.', done_pick:'Admin buyurtmani tayyorlaydi. Olib ketish manzili: {a}',
  send_loc:'📍 Lokatsiya yuborish', home_btn:'Bosh sahifa', saved_empty:'Saqlangan mahsulotlar yo‘q ❤️', fullname:'Ism familya', not_set:'Kiritilmagan', history:'Tarix', language:'Til',
  hist_empty:'Hozircha buyurtmalar yo‘q 🕘', got_it:'✅ Qabul qildim', not_came:'❌ Kelmadi', q_got:'Mahsulotni qabul qildingizmi?', q_not:'Mahsulot kelmadimi? Admin sizga bog‘lanadi.',
  sent_admin:'Adminga yuborildi', saved_ok:'Saqlandi', choose_lang:'Tilni tanlang', open_tg:'Ilovani Telegram ichida oching.', admin:'🔑 Admin', cancel:'Bekor',
  e_phone:'Telefon raqam noto‘g‘ri', e_name:'Ismni kiriting', e_empty:'Mahsulot topilmadi', e_gen:'Xatolik, qayta urinib ko‘ring', net:'Server bilan aloqa yo‘q',
  st_need_loc:'📍 Lokatsiya kutilmoqda', st_new:'🆕 Qabul qilindi', st_new_pickup:'🏪 Tayyorlanmoqda', st_delivering:'🚚 Yo‘lda', st_received:'✅ Qabul qilingan', st_not_received:'❌ Kelmadi', st_picked_up:'✅ Olib ketilgan' },
ru: { home:'Главная', saved:'Избранное', cart:'Корзина', profile:'Профиль', all:'Все', items:'Товары', no_rate:'нет оценок',
  empty_admin:'Добавьте первое меню кнопкой ＋ сверху.', empty_user:'Магазин скоро наполнится.', empty_cat:'В этом меню пока нет товаров.',
  del_cat:'🗑 Удалить это меню', del_cat_q:'Меню и все товары в нём будут удалены. Продолжить?', del_prod:'🗑 Удалить товар', del_prod_q:'Удалить товар?', deleted:'Удалено',
  ratings:'оценок: {n}', rate_label:'Оцените:', rate_thanks:'Спасибо! Оценка принята', to_cart:'🛒 В корзину', in_cart:'В корзине ✓', added:'Добавлено в корзину',
  fav_on:'Сохранено', fav_off:'Убрано из избранного', cart_empty:'Корзина пуста 🛒', checkout:'Оформить', all_btn:'Всё', total:'Итого', currency:'сум',
  name:'Имя', phone:'Номер телефона', delivery:'🚚 Доставка', pickup:'🏪 Самовывоз',
  d_hint:'После заказа бот запросит вашу локацию. Админ свяжется с вами.', p_hint:'Адрес самовывоза: {a}. Админ подготовит заказ, вы заберёте его сами.',
  place:'Заказать', order_ok:'Заказ #{id} принят', done_loc:'Теперь перейдите в бот и отправьте локацию. После этого заказ уйдёт админу.', done_pick:'Админ подготовит заказ. Адрес самовывоза: {a}',
  send_loc:'📍 Отправить локацию', home_btn:'На главную', saved_empty:'Нет избранных товаров ❤️', fullname:'Имя фамилия', not_set:'Не указано', history:'История', language:'Язык',
  hist_empty:'Заказов пока нет 🕘', got_it:'✅ Получил', not_came:'❌ Не пришло', q_got:'Вы получили товар?', q_not:'Товар не пришёл? Админ свяжется с вами.',
  sent_admin:'Отправлено админу', saved_ok:'Сохранено', choose_lang:'Выберите язык', open_tg:'Откройте приложение внутри Telegram.', admin:'🔑 Админ', cancel:'Отмена',
  e_phone:'Неверный номер телефона', e_name:'Введите имя', e_empty:'Товар не найден', e_gen:'Ошибка, попробуйте ещё раз', net:'Нет связи с сервером',
  st_need_loc:'📍 Ждём локацию', st_new:'🆕 Принят', st_new_pickup:'🏪 Готовится', st_delivering:'🚚 В пути', st_received:'✅ Получен', st_not_received:'❌ Не пришёл', st_picked_up:'✅ Забран' },
en: { home:'Home', saved:'Saved', cart:'Cart', profile:'Profile', all:'All', items:'Products', no_rate:'no ratings',
  empty_admin:'Add the first menu with the ＋ button above.', empty_user:'The shop will be filled soon.', empty_cat:'No products in this menu yet.',
  del_cat:'🗑 Delete this menu', del_cat_q:'The menu and all its products will be deleted. Continue?', del_prod:'🗑 Delete product', del_prod_q:'Delete this product?', deleted:'Deleted',
  ratings:'{n} ratings', rate_label:'Rate:', rate_thanks:'Thanks! Your rating was saved', to_cart:'🛒 Add to cart', in_cart:'In cart ✓', added:'Added to cart',
  fav_on:'Saved', fav_off:'Removed from saved', cart_empty:'Your cart is empty 🛒', checkout:'Checkout', all_btn:'All', total:'Total', currency:'UZS',
  name:'Name', phone:'Phone number', delivery:'🚚 Delivery', pickup:'🏪 Pickup',
  d_hint:'After ordering, the bot will ask for your location. The admin will contact you.', p_hint:'Pickup address: {a}. The admin will prepare it and you collect it yourself.',
  place:'Place order', order_ok:'Order #{id} received', done_loc:'Now go to the bot and send your location. After that the order goes to the admin.', done_pick:'The admin will prepare your order. Pickup address: {a}',
  send_loc:'📍 Send location', home_btn:'Home', saved_empty:'No saved products ❤️', fullname:'Full name', not_set:'Not set', history:'History', language:'Language',
  hist_empty:'No orders yet 🕘', got_it:'✅ Received', not_came:'❌ Not arrived', q_got:'Did you receive the product?', q_not:'Product did not arrive? The admin will contact you.',
  sent_admin:'Sent to admin', saved_ok:'Saved', choose_lang:'Choose language', open_tg:'Open the app inside Telegram.', admin:'🔑 Admin', cancel:'Cancel',
  e_phone:'Invalid phone number', e_name:'Enter your name', e_empty:'Product not found', e_gen:'Error, please try again', net:'No connection to server',
  st_need_loc:'📍 Waiting for location', st_new:'🆕 Accepted', st_new_pickup:'🏪 Being prepared', st_delivering:'🚚 On the way', st_received:'✅ Received', st_not_received:'❌ Not arrived', st_picked_up:'✅ Picked up' },
};
const t = (k, p = {}) => (I[L][k] ?? I.uz[k] ?? k).replace(/\{(\w+)\}/g, (_, x) => p[x]);
const nm = o => o.n?.[L] || o.n?.uz || '';
const ds = o => o.d?.[L] || o.d?.uz || '';
const ERR = { phone: 'e_phone', name: 'e_name', empty: 'e_empty' };
const errMsg = e => e === 'net' ? '' : t(ERR[e] || 'e_gen');

// ---------- tarmoq ----------
async function api(path, body = {}) {
  try {
    const r = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ initData: tg?.initData || '', ...body }) });
    return await r.json();
  } catch (e) { toast(t('net')); return { ok: false, error: 'net' }; }
}
function toast(m) {
  if (!m) return;
  const x = $('toast'); x.textContent = m; x.classList.add('on');
  clearTimeout(toast.t); toast.t = setTimeout(() => x.classList.remove('on'), 2800);
}

// ---------- qish ----------
$('gl').innerHTML = '<i></i>'.repeat(18);
(function snow() {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const c = $('snow'), x = c.getContext('2d'); let W, H;
  const size = () => { W = c.width = innerWidth; H = c.height = innerHeight; };
  size(); addEventListener('resize', size);
  const N = Math.min(70, Math.floor(innerWidth / 7));
  const fl = Array.from({ length: N }, () => ({ x: Math.random() * innerWidth, y: Math.random() * innerHeight,
    r: Math.random() * 2.4 + .8, s: Math.random() * .8 + .4, d: Math.random() * 6.28 }));
  (function loop() {
    x.clearRect(0, 0, W, H); x.fillStyle = 'rgba(255,255,255,.85)'; x.beginPath();
    for (const f of fl) {
      f.y += f.s; f.d += .012; f.x += Math.sin(f.d) * .5;
      if (f.y > H + 5) { f.y = -5; f.x = Math.random() * W; }
      x.moveTo(f.x + f.r, f.y); x.arc(f.x, f.y, f.r, 0, 6.3);
    }
    x.fill(); requestAnimationFrame(loop);
  })();
})();

// ---------- holat ----------
let S = { admin: false, bot: '', me: {}, cats: [], cartN: 0, shop: 'OnePC', pickup: {}, favs: new Set() };
let CAT = null, current = { name: 'home' }, stack = [], lastTab = 'home', RT = 0, CART = [], FAV = [], P = null, KIND = 'delivery';

function badge() { const b = $('badge'); b.hidden = !S.cartN; b.textContent = S.cartN; }
function tab(name) { if (name === 'home') CAT = null; stack = []; lastTab = name; current = { name }; render(); }
function go(name, p = {}) { stack.push(current); current = { name, ...p }; render(); }
function back() { if (stack.length) { current = stack.pop(); render(); } }
function openBot(param) { tg?.openTelegramLink(`https://t.me/${S.bot}?start=${param}`); setTimeout(() => tg?.close(), 400); }
function ask(msg, cb) { tg?.showConfirm ? tg.showConfirm(msg, ok => ok && cb()) : (confirm(msg) && cb()); }

function render() {
  RT++;
  const n = current.name;
  $('nav').classList.toggle('hide', ['product', 'checkout', 'lang'].includes(n));
  document.querySelectorAll('nav button').forEach(b => {
    b.classList.toggle('on', b.dataset.t === lastTab); b.querySelector('em').textContent = t(b.dataset.t);
  });
  if (tg?.BackButton) stack.length ? tg.BackButton.show() : tg.BackButton.hide();
  badge();
  ({ home: rHome, cart: rCart, profile: rProfile, saved: rSaved, history: rHistory,
     product: rProduct, checkout: rCheckout, done: rDone, lang: rLang })[n]();
  window.scrollTo(0, 0);
}

// ---------- karusel ----------
function carousel(slides, cls = '') {
  const dots = slides.length <= 8
    ? slides.map((_, i) => `<i class="${i ? '' : 'on'}"></i>`).join('')
    : '';
  return `<div class="carwrap ${cls}">
    <div class="car">${slides.join('')}</div>
    <div class="dots ${dots ? '' : 'num'}">${dots || (1 + ' / ' + slides.length)}</div>
  </div>`;
}

document.addEventListener('scroll', e => {
  const c = e.target; if (!c.classList?.contains('car')) return;
  const i = Math.round(c.scrollLeft / c.clientWidth);
  const d = c.nextElementSibling; if (!d) return;
  const ds_ = d.querySelectorAll('i');
  if (ds_.length) ds_.forEach((x, k) => x.classList.toggle('on', k === i));
  else d.textContent = (i + 1) + ' / ' + c.children.length;
}, true);

document.addEventListener('pointerdown', e => {
  const c = e.target.closest?.('.car');
  if (c) c.dataset.hold = Date.now();
}, true);

setInterval(() => {
  document.querySelectorAll('.car').forEach(c => {
    if (c.scrollWidth <= c.clientWidth + 2 || Date.now() - (+c.dataset.hold || 0) < 6000) return;
    const w = c.clientWidth;
    const next = Math.round(c.scrollLeft / w) + 1;
    c.scrollTo({ left: next * w >= c.scrollWidth - 2 ? 0 : next * w, behavior: 'smooth' });
  });
}, 3200);

// ---------- bosh sahifa ----------
const stars = a => '★'.repeat(Math.round(a)) + '☆'.repeat(5 - Math.round(a));
const heart = p => `<button class="hrt ${S.favs.has(p.id) ? 'on' : ''}" onclick="event.stopPropagation();favCard(${p.id},this)">${S.favs.has(p.id) ? '♥' : '♡'}</button>`;

const card = p => {
  const photos = (p.photos && p.photos.length) ? p.photos : [''];
  const slides = photos.map(src => `<div class="slide"><img loading="lazy" src="${src}" alt=""></div>`).join('');
  return `<div class="card" onclick="openP(${p.id})">
    ${heart(p)}
    <div class="im"><div class="car">${slides}</div></div>
    <div class="meta">
      <div class="nm">${esc(nm(p))}</div>
      <div class="rt">${p.cnt ? '★ ' + p.avg + ' (' + p.cnt + ')' : '☆ ' + t('no_rate')}</div>
    </div>
    <div class="pr">${fmt(p.price)} ${t('currency')}</div>
  </div>`;
};

const openP = id => go('product', { id });

async function favCard(id, b) {
  const r = await api('/api/fav', { id }); if (!r.ok) return;
  r.fav ? S.favs.add(id) : S.favs.delete(id);
  b.textContent = r.fav ? '♥' : '♡'; b.classList.toggle('on', r.fav);
}

function header() {
  const ch = (S.me.name || 'A').trim()[0]?.toUpperCase() || 'A';
  return `<div class="top"><b class="logo">❄ ${esc(S.shop)}</b><button class="ava" onclick="tab('profile')">${esc(ch)}</button></div>`;
}

function menuBar() {
  return `<div class="chips">
    ${S.admin ? '<button class="chip plus" onclick="openBot(\'cat\')">＋</button>' : ''}
    <button class="chip ${CAT === null ? 'on' : ''}" onclick="setCat(null)">${t('all')}</button>
    ${S.cats.map(c => `<button class="chip ${CAT === c.id ? 'on' : ''}" onclick="setCat(${c.id})">${esc(nm(c))}</button>`).join('')}
  </div>`;
}

function setCat(id) {
  const chips = document.querySelector('.chips');
  const oldScroll = chips ? chips.scrollLeft : 0;
  CAT = id;
  current = { name: 'home' };
  render();
  requestAnimationFrame(() => {
    const chips2 = document.querySelector('.chips');
    if (!chips2) return;
    chips2.scrollLeft = oldScroll;
    const active = chips2.querySelector('.chip.on');
    if (active) active.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
  });
}

async function rHome() {
  const tk = RT;
  if (CAT !== null && !S.cats.some(c => c.id === CAT)) CAT = null;
  $('view').innerHTML = header() + menuBar() + '<div id="body"><div class="skel"></div></div>';
  const r = await api('/api/home'); if (tk !== RT) return;
  const all = r.items || [];
  let html = '';
  if (CAT === null) {
    if (all.length) {
      const pool = shuffle(all.slice()).slice(0, 24);
      html += carousel(pool.map(p =>
        `<div class="slide" onclick="openP(${p.id})">
          <img src="${p.photos[0]}" alt="">
          <div class="cap"><b>${esc(nm(p))}</b><span>${fmt(p.price)} ${t('currency')}</span></div>
        </div>`
      ));
      html += `<h3>${t('items')}</h3><div class="grid">${all.map(card).join('')}</div>`;
    } else {
      html += `<p class="empty">${S.admin ? t('empty_admin') : t('empty_user')}</p>`;
    }
  } else {
    const items = all.filter(p => p.cat === CAT);
    html += `<div class="grid">${S.admin ? '<div class="card add" onclick="addProduct()">＋</div>' : ''}${items.map(card).join('')}</div>`;
    if (!items.length && !S.admin) html += `<p class="empty">${t('empty_cat')}</p>`;
    if (S.admin) html += `<button class="danger" onclick="delCat()">${t('del_cat')}</button>`;
  }
  $('body').innerHTML = html;
}

function addProduct() { openBot('add_' + CAT); }
function delCat() {
  ask(t('del_cat_q'), async () => {
    const r = await api('/api/cat/del', { id: CAT });
    if (r.ok) { S.cats = S.cats.filter(c => c.id !== CAT); CAT = null; render(); }
  });
}
function delProduct(id) {
  ask(t('del_prod_q'), async () => {
    const r = await api('/api/product/del', { id });
    if (r.ok) { toast(t('deleted')); back(); }
  });
}

// ---------- mahsulot ----------
async function rProduct() {
  const tk = RT;
  $('view').innerHTML = '<div class="skel"></div>';
  const r = await api('/api/product', { id: current.id }); if (tk !== RT) return;
  if (!r.ok) {
    $('view').innerHTML = `<button class="bk" onclick="back()">←</button><p class="empty">${t('e_empty')}</p>`;
    return;
  }
  P = r; const p = r.p;
  $('view').innerHTML = `
    <button class="bk" onclick="back()">←</button>
    ${carousel(p.photos.map(u => `<div class="slide"><img src="${u}" alt=""></div>`), 'big')}
    <div class="pbody">
      <h2>${esc(nm(p))}</h2>
      <div class="rate">
        <span id="stars">${stars(p.avg)}</span>
        <b id="avg">${p.cnt ? p.avg : '—'}</b>
        <small id="cnt">(${t('ratings', { n: p.cnt })})</small>
      </div>
      <div class="bigprice">${fmt(p.price)} <small>${t('currency')}</small></div>
      <p class="desc">${esc(ds(p))}</p>
      <div class="myrate">
        <small>${t('rate_label')}</small>
        <span id="myr">${[1,2,3,4,5].map(n => `<button class="st ${n <= r.mine ? 'on' : ''}" onclick="rate(${n})">★</button>`).join('')}</span>
      </div>
      ${S.admin ? `<button class="danger" onclick="delProduct(${p.id})">${t('del_prod')}</button>` : ''}
    </div>
    <div class="buybar">
      <div class="bp">${fmt(p.price)} ${t('currency')}</div>
      <button class="ico ${r.fav ? 'on' : ''}" id="favb" onclick="toggleFav(${p.id})">${r.fav ? '♥' : '♡'}</button>
      <button class="cta" id="cartb" onclick="cartClick(${p.id})">${r.incart ? t('in_cart') : t('to_cart')}</button>
    </div>`;
}

async function rate(n) {
  const r = await api('/api/rate', { id: P.p.id, stars: n }); if (!r.ok) return;
  $('stars').textContent = stars(r.avg);
  $('avg').textContent = r.avg;
  $('cnt').textContent = `(${t('ratings', { n: r.cnt })})`;
  document.querySelectorAll('#myr .st').forEach((b, i) => b.classList.toggle('on', i < n));
  toast(t('rate_thanks'));
}

async function toggleFav(id) {
  const r = await api('/api/fav', { id }); if (!r.ok) return;
  r.fav ? S.favs.add(id) : S.favs.delete(id);
  const b = $('favb');
  b.textContent = r.fav ? '♥' : '♡';
  b.classList.toggle('on', r.fav);
  toast(t(r.fav ? 'fav_on' : 'fav_off'));
}

async function cartClick(id) {
  if (P.incart) { stack = []; tab('cart'); return; }
  const r = await api('/api/cart/add', { id }); if (!r.ok) return;
  P.incart = true;
  S.cartN = r.cartN;
  badge();
  $('cartb').textContent = t('in_cart');
  toast(t('added'));
}

// ---------- savat ----------
const crow = i => {
  const photo = (i.photos && i.photos[0]) || i.photo || '';
  return `<div class="crow">
    <div class="ct">
      <img src="${photo}" onclick="openP(${i.id})" alt="">
      <div class="ci">
        <div class="nm">${esc(nm(i))}</div>
        <div class="pr">${fmt(i.price)} ${t('currency')}</div>
        <div class="qty">
          <button onclick="qty(${i.id},${i.qty - 1})">−</button>
          <b>${i.qty}</b>
          <button onclick="qty(${i.id},${i.qty + 1})">+</button>
        </div>
      </div>
      <button class="x" onclick="qty(${i.id},0)">✕</button>
    </div>
    <button class="mini" onclick="checkout([${i.id}])">${t('checkout')}</button>
  </div>`;
};

async function rCart() {
  const tk = RT;
  $('view').innerHTML = `<h1>${t('cart')}</h1><div id="body"><div class="skel"></div></div>`;
  const r = await api('/api/cart'); if (tk !== RT) return;
  CART = r.items || [];
  S.cartN = CART.reduce((a, i) => a + i.qty, 0);
  badge();
  $('body').innerHTML = CART.length
    ? CART.map(crow).join('') + `<div class="sumbar"><button class="cta wide" onclick="checkout(null)">${t('all_btn')} · ${fmt(r.total)} ${t('currency')} — ${t('checkout')}</button></div>`
    : `<p class="empty">${t('cart_empty')}</p>`;
}

async function qty(id, q) { await api('/api/cart/set', { id, qty: q }); render(); }
function checkout(ids) { go('checkout', { items: ids ? CART.filter(i => ids.includes(i.id)) : CART }); }

// ---------- rasmiylashtirish ----------
function rCheckout() {
  const items = current.items;
  const total = items.reduce((a, i) => a + i.price * i.qty, 0);
  $('view').innerHTML = `
    <button class="bk" onclick="back()">←</button>
    <h1 style="margin-top:50px">${t('checkout')}</h1>
    <div class="box">
      ${items.map(i => `<div class="li"><span>${esc(nm(i))} × ${i.qty}</span><b>${fmt(i.price * i.qty)}</b></div>`).join('')}
      <div class="li tot"><span>${t('total')}</span><b>${fmt(total)} ${t('currency')}</b></div>
    </div>
    <label>${t('name')}</label>
    <input id="cn" value="${esc(S.me.name)}">
    <label>${t('phone')}</label>
    <input id="cp" type="tel" inputmode="tel" value="${esc(S.me.phone || '+998')}">
    <div class="seg">
      <button id="k1" onclick="setKind('delivery')">${t('delivery')}</button>
      <button id="k2" onclick="setKind('pickup')">${t('pickup')}</button>
    </div>
    <p class="hint" id="kh"></p>
    <button class="cta wide" id="go" onclick="placeOrder()">${t('place')}</button>`;
  setKind('delivery');
}

const pickupAddr = () => S.pickup[L] || S.pickup.uz || '';
function setKind(k) {
  KIND = k;
  $('k1').classList.toggle('on', k === 'delivery');
  $('k2').classList.toggle('on', k === 'pickup');
  $('kh').textContent = k === 'delivery' ? t('d_hint') : t('p_hint', { a: pickupAddr() });
}

async function placeOrder() {
  const b = $('go'); if (b.disabled) return; b.disabled = true;
  const r = await api('/api/checkout', {
    ids: current.items.map(i => i.id),
    kind: KIND,
    name: $('cn').value,
    phone: $('cp').value
  });
  if (!r.ok) { toast(errMsg(r.error)); b.disabled = false; return; }
  S.me.name = r.name;
  S.me.phone = r.phone;
  S.cartN = r.cartN;
  stack = [];
  lastTab = 'home';
  current = { name: 'done', id: r.id, needLoc: r.need_loc };
  render();
  if (r.need_loc) setTimeout(() => openBot('loc_' + r.id), 900);
}

function rDone() {
  const d = current;
  $('view').innerHTML = `
    <div class="donebox" style="padding-top:70px">
      <div class="okmark">✓</div>
      <h2>${t('order_ok', { id: d.id })}</h2>
      <p class="hint">${d.needLoc ? t('done_loc') : esc(t('done_pick', { a: pickupAddr() }))}</p>
      ${d.needLoc ? `<button class="cta wide" onclick="openBot('loc_${d.id}')">${t('send_loc')}</button>` : ''}
      <button class="ghost" style="margin-top:10px;width:100%" onclick="tab('home')">${t('home_btn')}</button>
    </div>`;
}

// ---------- profil ----------
function rProfile() {
  const m = S.me;
  const ch = (m.name || 'A').trim()[0]?.toUpperCase() || 'A';
  $('view').innerHTML = `
    <div class="prof">
      <div class="bigava">${esc(ch)}</div>
      ${m.username ? '<small style="color:var(--mut)">@' + esc(m.username) + '</small>' : ''}
      ${S.admin ? '<div class="hint">' + t('admin') + '</div>' : ''}
    </div>
    <div class="prow">
      <small>${t('fullname')}</small>
      <div id="f-name"><b>${esc(m.name)}</b><button class="pen" onclick="edit('name')">✏️</button></div>
    </div>
    <div class="prow">
      <small>${t('phone')}</small>
      <div id="f-phone"><b>${esc(m.phone || t('not_set'))}</b><button class="pen" onclick="edit('phone')">✏️</button></div>
    </div>
    <div class="tiles">
      <button class="tile" onclick="go('history')"><span>🕘</span>${t('history')}</button>
      <button class="tile" onclick="go('lang')"><span>🌐</span>${t('language')}</button>
    </div>`;
}

function edit(f) {
  $('f-' + f).innerHTML = `<input id="in-${f}" value="${esc(S.me[f] || (f === 'phone' ? '+998' : ''))}" ${f === 'phone' ? 'type="tel"' : ''}><button class="pen" onclick="saveField('${f}')">✔️</button>`;
  $('in-' + f).focus();
}

async function saveField(f) {
  const r = await api('/api/profile/save', {
    name: S.me.name,
    phone: S.me.phone,
    [f]: $('in-' + f).value.trim()
  });
  if (r.ok) {
    S.me.name = r.name;
    S.me.phone = r.phone;
    toast(t('saved_ok'));
    rProfile();
  } else toast(errMsg(r.error));
}

// ---------- saqlanganlar ----------
async function rSaved() {
  const tk = RT;
  $('view').innerHTML = `<h1>${t('saved')}</h1><div id="body"><div class="skel"></div></div>`;
  const r = await api('/api/favs'); if (tk !== RT) return;
  FAV = r.items || [];
  $('body').innerHTML = FAV.length
    ? FAV.map(i => `
        <div class="crow">
          <div class="ct">
            <img src="${i.photo}" onclick="openP(${i.id})" alt="">
            <div class="ci">
              <div class="nm">${esc(nm(i))}</div>
              <div class="pr">${fmt(i.price)} ${t('currency')}</div>
            </div>
            <button class="x" onclick="unfav(${i.id})">✕</button>
          </div>
          <button class="mini" onclick="addToCart(${i.id})">${t('to_cart')}</button>
        </div>`).join('') +
      `<div class="sumbar"><button class="cta wide" onclick="go('checkout',{items:FAV})">${t('checkout')}</button></div>`
    : `<p class="empty">${t('saved_empty')}</p>`;
}

async function unfav(id) {
  await api('/api/fav', { id });
  S.favs.delete(id);
  render();
}

async function addToCart(id) {
  const r = await api('/api/cart/add', { id });
  if (r.ok) {
    S.cartN = r.cartN;
    badge();
    toast(t('added'));
  }
}

// ---------- tarix ----------
const stLabel = o => o.status === 'new' && o.kind === 'pickup' ? t('st_new_pickup') : t('st_' + o.status);

async function rHistory() {
  const tk = RT;
  $('view').innerHTML = `<button class="bk" onclick="back()">←</button><h1 style="margin-top:50px">${t('history')}</h1><div id="body"><div class="skel"></div></div>`;
  const r = await api('/api/orders'); if (tk !== RT) return;
  $('body').innerHTML = (r.items || []).length
    ? r.items.map(o => `
        <div class="ord">
          <div class="oh">
            <b>#${o.id}</b>
            <span class="stt ${o.status}">${stLabel(o)}</span>
          </div>
          <small>${o.date} · ${o.kind === 'delivery' ? t('delivery') : t('pickup')}</small>
          <div style="margin-top:6px">
            ${o.items.map(i => `<div class="li"><span>${esc(nm(i))} × ${i.qty}</span><span>${fmt(i.price * i.qty)}</span></div>`).join('')}
          </div>
          <b>${t('total')}: ${fmt(o.total)} ${t('currency')}</b>
          ${o.kind === 'delivery' && ['new', 'delivering'].includes(o.status) ? `
            <div class="acts">
              <button class="ok" onclick="confirmOrder(${o.id},true)">${t('got_it')}</button>
              <button class="no" onclick="confirmOrder(${o.id},false)">${t('not_came')}</button>
            </div>` : ''}
          ${o.status === 'need_loc' ? `
            <div class="acts">
              <button class="blue" onclick="openBot('loc_${o.id}')">${t('send_loc')}</button>
            </div>` : ''}
        </div>`).join('')
    : `<p class="empty">${t('hist_empty')}</p>`;
}

function confirmOrder(id, ok) {
  ask(ok ? t('q_got') : t('q_not'), async () => {
    const r = await api('/api/order/confirm', { id, ok });
    toast(r.ok ? t('sent_admin') : t('e_gen'));
    render();
  });
}

// ---------- til ----------
function rLang() {
  $('view').innerHTML = `
    <div class="donebox" style="padding-top:90px">
      <h2>🌐 Tilni tanlang / Выберите язык / Choose language</h2>
      <div class="tiles" style="grid-template-columns:1fr">
        <button class="tile" onclick="setLang('uz')">🇺🇿 O‘zbekcha</button>
        <button class="tile" onclick="setLang('ru')">🇷🇺 Русский</button>
        <button class="tile" onclick="setLang('en')">🇬🇧 English</button>
      </div>
    </div>`;
}

async function setLang(l) {
  const r = await api('/api/lang', { lang: l });
  if (r.ok) location.reload();
  else toast(t('e_gen'));
}

// ---------- boshlash ----------
(async function init() {
  $('view').innerHTML = '<div class="skel"></div>';
  const r = await api('/api/state');
  if (!r.ok) {
    $('view').innerHTML = `<p class="empty">${t('open_tg')}</p>`;
    $('nav').classList.add('hide');
    return;
  }
  Object.assign(S, r);
  S.favs = new Set(r.favs);
  tg?.BackButton?.onClick(back);
  if (!r.me.lang) {
    current = { name: 'lang' };
    render();
    return;
  }
  L = r.me.lang;
  const c = new URLSearchParams(location.search).get('cat');
  if (c && /^\d+$/.test(c) && S.cats.some(x => x.id === +c)) CAT = +c;
  current = { name: 'home' };
  render();
})();

