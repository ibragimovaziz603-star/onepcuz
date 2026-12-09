import asyncio
import html
import re
from collections import defaultdict

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import database as db
from config import ADMINS, WEB_URL, MIN_PHOTOS, MAX_PHOTOS, MIN_WORDS, fmt
from i18n import t, all_t
from keyboards import photos_kb, cancel_kb, confirm_kb, main_menu, webapp_kb

router = Router()
locks = defaultdict(asyncio.Lock)


class Add(StatesGroup):
    photos = State()
    text = State()
    confirm = State()


class Cat(StatesGroup):
    text = State()


CAT_FIELDS = {
    "uz": [("name_uz", "✏️ Menyu nomini <b>o'zbekcha 🇺🇿</b> yozing:"), ("name_ru", "✏️ Menyu nomini <b>ruscha 🇷🇺</b> yozing:"), ("name_en", "✏️ Menyu nomini <b>inglizcha 🇬🇧</b> yozing:")],
    "ru": [("name_uz", "✏️ Введите название меню на <b>узбекском 🇺🇿</b>:"), ("name_ru", "✏️ Введите название меню на <b>русском 🇷🇺</b>:"), ("name_en", "✏️ Введите название меню на <b>английском 🇬🇧</b>:")],
    "en": [("name_uz", "✏️ Enter the menu name in <b>Uzbek 🇺🇿</b>:"), ("name_ru", "✏️ Enter the menu name in <b>Russian 🇷🇺</b>:"), ("name_en", "✏️ Enter the menu name in <b>English 🇬🇧</b>:")]
}

FIELDS = {
    "uz": [("name_uz", "✏️ Mahsulot nomini <b>o'zbekcha 🇺🇿</b> yozing:"), ("name_ru", "✏️ Nomini <b>ruscha 🇷🇺</b> yozing:"), ("name_en", "✏️ Nomini <b>inglizcha 🇬🇧</b> yozing:"), ("price", "💰 <b>Narxni</b> yozing (so'mda, faqat raqam). Masalan: 5500000"), ("desc_uz", f"📝 Izohni <b>o'zbekcha 🇺🇿</b> yozing (kamida {MIN_WORDS} ta so'z):"), ("desc_ru", f"📝 Izohni <b>ruscha 🇷🇺</b> yozing (kamida {MIN_WORDS} ta so'z):"), ("desc_en", f"📝 Izohni <b>inglizcha 🇬🇧</b> yozing (kamida {MIN_WORDS} ta so'z):")],
    "ru": [("name_uz", "✏️ Введите название на <b>узбекском 🇺🇿</b>:"), ("name_ru", "✏️ Введите название на <b>русском 🇷🇺</b>:"), ("name_en", "✏️ Введите название на <b>английском 🇬🇧</b>:"), ("price", "💰 <b>Введите цену</b> (в сумах, только цифры). Пример: 5500000"), ("desc_uz", f"📝 Введите описание на <b>узбекском 🇺🇿</b> (минимум {MIN_WORDS} слов):"), ("desc_ru", f"📝 Введите описание на <b>русском 🇷🇺</b> (минимум {MIN_WORDS} слов):"), ("desc_en", f"📝 Введите описание на <b>английском 🇬🇧</b> (минимум {MIN_WORDS} слов):")],
    "en": [("name_uz", "✏️ Enter the name in <b>Uzbek 🇺🇿</b>:"), ("name_ru", "✏️ Enter the name in <b>Russian 🇷🇺</b>:"), ("name_en", "✏️ Enter the name in <b>English 🇬🇧</b>:"), ("price", "💰 <b>Enter the price</b> (in UZS, digits only). Example: 5500000"), ("desc_uz", f"📝 Enter the description in <b>Uzbek 🇺🇿</b> (min {MIN_WORDS} words):"), ("desc_ru", f"📝 Enter the description in <b>Russian 🇷🇺</b> (min {MIN_WORDS} words):"), ("desc_en", f"📝 Enter the description in <b>English 🇬🇧</b> (min {MIN_WORDS} words):")]
}


@router.message(F.text.in_(all_t("btn_cancel")))
async def cancel(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.clear()
    await message.answer(t("cancelled", lang), reply_markup=main_menu(lang))


# ---------------- menyu qo'shish ----------------
async def begin_cat(message: Message, state: FSMContext):
    lang = await db.get_lang(message.from_user.id)
    await state.clear()
    await state.set_state(Cat.text)
    await state.update_data(i=0, lang=lang)
    await message.answer(t("admin_menu_new", lang) + "\n\n" + CAT_FIELDS[lang][0][1], reply_markup=cancel_kb(lang))


@router.message(Cat.text, F.text)
async def cat_text(message: Message, state: FSMContext):
    d = await state.get_data()
    lang = d["lang"]
    i, v = d["i"], message.text.strip()
    if not 1 <= len(v) <= 30:
        await message.answer("⚠️ Nom 1–30 belgi bo'lsin / Название 1-30 символов / Name 1-30 chars")
        return
    await state.update_data(**{CAT_FIELDS[lang][i][0]: v, "i": i + 1})
    if i + 1 < len(CAT_FIELDS[lang]):
        await message.answer(CAT_FIELDS[lang][i + 1][1])
        return
    d = await state.get_data()
    cid = await db.add_category(d["name_uz"], d["name_ru"], d["name_en"])
    await state.clear()
    await message.answer(t("admin_cat_added", lang, name=html.escape(d["name_uz"])), reply_markup=main_menu(lang))
    if WEB_URL.startswith("https://"):
        await message.answer("👇", reply_markup=webapp_kb(t("admin_cat_open", lang), f"{WEB_URL}/app?cat={cid}"))


# ---------------- mahsulot qo'shish ----------------
async def begin_add(message: Message, state: FSMContext, cat_id: int):
    cat = await db.get_category(cat_id)
    if not cat:
        await message.answer("Menyu topilmadi / Меню не найдено / Menu not found")
        return
    lang = await db.get_lang(message.from_user.id)
    await state.clear()
    await state.set_state(Add.photos)
    await state.update_data(cat=cat_id, photos=[], lang=lang)
    await message.answer(
        t("admin_prod_cat", lang, name=html.escape(cat['name_uz'])) + "\n\n" +
        t("admin_photos_ask", lang, n=MIN_PHOTOS, m=MAX_PHOTOS, done=t("btn_done_photos", lang)),
        reply_markup=photos_kb(lang))


async def _start_text(message: Message, state: FSMContext, extra=""):
    d = await state.get_data()
    lang = d.get("lang", "uz")
    await state.set_state(Add.text)
    await state.update_data(i=0)
    await message.answer(extra + FIELDS[lang][0][1], reply_markup=cancel_kb(lang))


@router.message(Add.photos, F.photo)
async def got_photo(message: Message, state: FSMContext):
    async with locks[message.from_user.id]:
        d = await state.get_data()
        lang = d.get("lang", "uz")
        photos = d["photos"]
        if len(photos) >= MAX_PHOTOS:
            return
        photos.append(message.photo[-1].file_id)
        await state.update_data(photos=photos)
        n = len(photos)
        if n == MAX_PHOTOS:
            await _start_text(message, state, f"📸 {n} ta rasm qabul qilindi.\n\n")
        else:
            await message.answer(t("admin_photos_cnt", lang, n=n))


@router.message(Add.photos, F.text.in_(all_t("btn_done_photos")))
async def photos_done(message: Message, state: FSMContext):
    lang = (await state.get_data()).get("lang", "uz")
    n = len((await state.get_data())["photos"])
    if n < MIN_PHOTOS:
        await message.answer(t("admin_photos_need", lang, n=MIN_PHOTOS, c=n))
        return
    await _start_text(message, state)


@router.message(Add.photos)
async def photos_other(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t("admin_photos_hint", lang, done=t("btn_done_photos", lang)))


@router.message(Add.text, F.text)
async def got_text(message: Message, state: FSMContext):
    d = await state.get_data()
    lang = d["lang"]
    i = d["i"]
    key = FIELDS[lang][i][0]
    v = message.text.strip()
    if key == "price":
        digits = re.sub(r"\D", "", v)
        if not digits or not (1 <= int(digits) <= 10_000_000_000):
            await message.answer(t("admin_price_err", lang))
            return
        v = int(digits)
    elif key.startswith("desc"):
        words = len(v.split())
        if words < MIN_WORDS:
            await message.answer(t("admin_desc_err", lang, n=MIN_WORDS, c=words))
            return
        v = v[:2000]
    elif not 1 <= len(v) <= 80:
        await message.answer(t("admin_name_err", lang))
        return
    await state.update_data(**{key: v, "i": i + 1})
    if i + 1 < len(FIELDS[lang]):
        await message.answer(FIELDS[lang][i + 1][1])
        return
    d = await state.get_data()
    await state.set_state(Add.confirm)
    await message.answer(
        t("admin_check", lang,
          uz=html.escape(d['name_uz']), ru=html.escape(d['name_ru']), en=html.escape(d['name_en']),
          price=fmt(d['price']), cnt=len(d['photos']), desc=html.escape(d['desc_uz'][:500])),
        reply_markup=confirm_kb(lang))


@router.callback_query(Add.confirm, F.data == "add_ok")
async def confirm_ok(call: CallbackQuery, state: FSMContext):
    if call.from_user.id not in ADMINS:
        await call.answer()
        return
    d = await state.get_data()
    lang = d.get("lang", "uz")
    await db.add_product(d["cat"], d)
    await state.clear()
    await call.message.edit_text(t("admin_added", lang))
    await call.message.answer(t("admin_view_shop", lang), reply_markup=main_menu(lang))
    if WEB_URL.startswith("https://"):
        await call.message.answer("👇", reply_markup=webapp_kb(t("admin_cat_open", lang), f"{WEB_URL}/app?cat={d['cat']}"))
    await call.answer()


@router.callback_query(Add.confirm, F.data == "add_no")
async def confirm_no(call: CallbackQuery, state: FSMContext):
    d = await state.get_data()
    lang = d.get("lang", "uz")
    await state.clear()
    await call.message.edit_text(t("cancelled", lang))
    await call.message.answer("👇", reply_markup=main_menu(lang))
    await call.answer()