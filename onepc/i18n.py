LANGS = ["uz", "ru", "en"]

T = {
    "btn_shop": ("🛍 Do'konni ochish", "🛍 Открыть магазин", "🛍 Open shop"),
    "btn_help": ("☎️ Yordam", "☎️ Помощь", "☎️ Help"),
    "btn_lang": ("🌐 Til", "🌐 Язык", "🌐 Language"),
    "btn_cancel": ("❌ Bekor qilish", "❌ Отмена", "❌ Cancel"),
    "btn_loc": ("📍 Lokatsiyani yuborish", "📍 Отправить локацию", "📍 Send location"),
    "btn_map": ("🗺 Xaritadan belgilash", "🗺 Выбрать на карте", "🗺 Pick on map"),
    "welcome": (
        "Assalomu alaykum, <b>{name}</b>! 👋\n\n❄️ <b>{shop}</b> ga xush kelibsiz!\nDo'konni ochish uchun pastdagi tugmani bosing.",
        "Здравствуйте, <b>{name}</b>! 👋\n\n❄️ Добро пожаловать в <b>{shop}</b>!\nЧтобы открыть магазин, нажмите кнопку ниже.",
        "Hello, <b>{name}</b>! 👋\n\n❄️ Welcome to <b>{shop}</b>!\nPress the button below to open the shop."),
    "help": (
        "☎️ <b>Yordam</b>\n\nSavollar bo'lsa: {support}",
        "☎️ <b>Помощь</b>\n\nЕсли есть вопросы: {support}",
        "☎️ <b>Help</b>\n\nQuestions? Contact: {support}"),
    "cancelled": ("❌ Bekor qilindi.", "❌ Отменено.", "❌ Cancelled."),
    "loc_ask": (
        "📍 <b>Buyurtma #{oid}</b>: yetkazib berish manzilini yuboring.\n\n• Telefonda: «📍 Lokatsiyani yuborish»\n• Kompyuterda: «🗺 Xaritadan belgilash»",
        "📍 <b>Заказ #{oid}</b>: отправьте адрес доставки.\n\n• С телефона: «📍 Отправить локацию»\n• С компьютера: «🗺 Выбрать на карте»",
        "📍 <b>Order #{oid}</b>: send the delivery location.\n\n• On phone: «📍 Send location»\n• On desktop: «🗺 Pick on map»"),
    "loc_ok": (
        "✅ Lokatsiya qabul qilindi. Admin tez orada siz bilan bog'lanadi.",
        "✅ Локация принята. Админ скоро свяжется с вами.",
        "✅ Location received. The admin will contact you soon."),
    "loc_none": (
        "Buyurtma topilmadi yoki lokatsiya allaqachon yuborilgan.",
        "Заказ не найден или локация уже отправлена.",
        "Order not found or location already sent."),
    "loc_hint": (
        "📍 Lokatsiya yuboring yoki xaritadan belgilang.",
        "📍 Отправьте локацию или выберите на карте.",
        "📍 Send a location or pick it on the map."),
    "go_msg": (
        "🚚 <b>Buyurtma #{oid}</b> yo'lga chiqdi! Ilovada «Profil → Tarix» bo'limida qabul qilganingizni tasdiqlang.",
        "🚚 <b>Заказ #{oid}</b> в пути! Подтвердите получение в приложении: «Профиль → История».",
        "🚚 <b>Order #{oid}</b> is on its way! Confirm receipt in the app: «Profile → History»."),
    "picked_msg": (
        "✅ <b>Buyurtma #{oid}</b> topshirildi. Xaridingiz uchun rahmat! 🎄",
        "✅ <b>Заказ #{oid}</b> выдан. Спасибо за покупку! 🎄",
        "✅ <b>Order #{oid}</b> handed over. Thank you for your purchase! 🎄"),
    "admin_welcome": (
        "\n\n🔑 Siz <b>adminsiz</b>: ilovada ＋ tugmasi bilan menyu va mahsulot qo'sha olasiz.",
        "\n\n🔑 Вы <b>админ</b>: можете добавлять меню и товары в приложении с помощью кнопки ＋.",
        "\n\n🔑 You are an <b>admin</b>: you can add menus and products in the app with the ＋ button."),

    "btn_done_photos": ("✅ Rasmlar tayyor", "✅ Фото готовы", "✅ Photos ready"),
    "btn_yes": ("✅ Tamom", "✅ Готово", "✅ Done"),
    "btn_no": ("❌ Bekor", "❌ Отмена", "❌ Cancel"),
    "admin_menu_new": ("📂 Yangi menyu", "📂 Новое меню", "📂 New menu"),
    "admin_prod_cat": ("Menyu: {name}", "Меню: {name}", "Menu: {name}"),
    "admin_photos_ask": (
        "📸 Mahsulot rasmlarini yuboring (kamida {n}, ko'pi bilan {m} ta).\nTayyor bo'lgach «{done}» ni bosing.",
        "📸 Отправьте фото товара (минимум {n}, максимум {m}).\nКогда закончите, нажмите «{done}».",
        "📸 Send product photos (min {n}, max {m}).\nWhen done, press «{done}»."),
    "admin_photos_cnt": ("📸 Rasmlar: {n}", "📸 Фото: {n}", "📸 Photos: {n}"),
    "admin_photos_need": ("⚠️ Kamida {n} ta rasm kerak. Hozir: {c}", "⚠️ Нужно минимум {n} фото. Сейчас: {c}",
                          "⚠️ Need at least {n} photos. Now: {c}"),
    "admin_photos_hint": ("📸 Rasm yuboring yoki «{done}» ni bosing.", "📸 Отправьте фото или нажмите «{done}».",
                          "📸 Send a photo or press «{done}»."),
    "admin_price_err": ("⚠️ Narxni raqamda yozing. Masalan: 5500000", "⚠️ Введите цену цифрами. Пример: 5500000",
                        "⚠️ Enter the price in digits. Example: 5500000"),
    "admin_desc_err": ("⚠️ Izoh kamida {n} ta so'z bo'lsin. Hozir: {c}.",
                       "⚠️ Описание должно быть минимум {n} слов. Сейчас: {c}.",
                       "⚠️ Description needs at least {n} words. Now: {c}."),
    "admin_name_err": ("⚠️ Nom 1–80 belgi bo'lsin.", "⚠️ Название 1-80 символов.", "⚠️ Name 1-80 chars."),
    "admin_check": (
        "🔎 <b>Tekshiring:</b>\n\n📦 🇺🇿 {uz}\n📦 🇷🇺 {ru}\n📦 🇬🇧 {en}\n💰 {price} so'm\n📸 Rasmlar: {cnt}\n\n📝 {desc}\n\nQo'shamizmi?",
        "🔎 <b>Проверьте:</b>\n\n📦 🇺🇿 {uz}\n📦 🇷🇺 {ru}\n📦 🇬🇧 {en}\n💰 {price} сум\n📸 Фото: {cnt}\n\n📝 {desc}\n\nДобавляем?",
        "🔎 <b>Check:</b>\n\n📦 🇺🇿 {uz}\n📦 🇷🇺 {ru}\n📦 🇬🇧 {en}\n💰 {price} UZS\n📸 Photos: {cnt}\n\n📝 {desc}\n\nAdd?"),
    "admin_added": ("✅ <b>Mahsulot qo'shildi!</b>", "✅ <b>Товар добавлен!</b>", "✅ <b>Product added!</b>"),
    "admin_view_shop": ("Do'konda ko'rish uchun 👇", "Посмотреть в магазине 👇", "View in shop 👇"),
    "admin_cat_added": ("✅ Menyu qo'shildi: <b>{name}</b>", "✅ Меню добавлено: <b>{name}</b>",
                        "✅ Menu added: <b>{name}</b>"),
    "admin_cat_open": ("🛍 Menyuni ochish", "🛍 Открыть меню", "🛍 Open menu"),

"picked_msg": (
    "✅ <b>Buyurtma #{oid}</b> topshirildi. Xaridingiz uchun rahmat! 🎄",
    "✅ <b>Заказ #{oid}</b> выдан. Спасибо за покупку! 🎄",
    "✅ <b>Order #{oid}</b> handed over. Thank you for your purchase! 🎄"),
}


def t(key: str, lang: str, **kw) -> str:
    lang = lang if lang in LANGS else "uz"
    return T[key][LANGS.index(lang)].format(**kw)


def all_t(key: str) -> set:
    return set(T[key])