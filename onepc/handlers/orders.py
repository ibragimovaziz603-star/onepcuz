import json
from aiogram import Router, F, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message, CallbackQuery

import database as db
from config import ADMINS
from i18n import t
from keyboards import loc_kb, main_menu
from notify import notify_new_order

router = Router()


class Loc(StatesGroup):
    wait = State()


async def begin_loc(message: Message, state: FSMContext, oid: int):
    lang = await db.get_lang(message.from_user.id)
    o = await db.get_order(oid)
    if not o or o["user_id"] != message.from_user.id or o["status"] != "need_loc":
        await message.answer(t("loc_none", lang), reply_markup=main_menu(lang))
        return
    await state.set_state(Loc.wait)
    await state.update_data(oid=oid)
    await message.answer(t("loc_ask", lang, oid=oid), reply_markup=loc_kb(lang))


async def _finish(message: Message, state: FSMContext, bot: Bot, lat: float, lon: float):
    lang = await db.get_lang(message.from_user.id)
    oid = (await state.get_data()).get("oid")
    await state.clear()
    if not oid or not await db.set_location(oid, message.from_user.id, lat, lon):
        await message.answer(t("loc_none", lang), reply_markup=main_menu(lang))
        return
    await notify_new_order(bot, await db.get_order(oid))
    await message.answer(t("loc_ok", lang), reply_markup=main_menu(lang))


@router.message(Loc.wait, F.location)
async def got_loc(message: Message, state: FSMContext, bot: Bot):
    await _finish(message, state, bot, message.location.latitude, message.location.longitude)


@router.message(Loc.wait, F.web_app_data)
async def got_map(message: Message, state: FSMContext, bot: Bot):
    try:
        d = json.loads(message.web_app_data.data)
        lat, lon = float(d["lat"]), float(d["lon"])
        assert -90 <= lat <= 90 and -180 <= lon <= 180
    except Exception:
        lang = await db.get_lang(message.from_user.id)
        await message.answer(t("loc_hint", lang))
        return
    await _finish(message, state, bot, lat, lon)


@router.message(Loc.wait)
async def loc_other(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t("loc_hint", lang))


@router.callback_query(F.data.startswith("ord_"))
async def admin_order(call: CallbackQuery, bot: Bot):
    if call.from_user.id not in ADMINS:
        await call.answer("Ruxsat yo'q", show_alert=True)
        return
    _, act, sid = call.data.split("_")
    oid = int(sid)

    if act == "go":
        ok = await db.move_status(oid, "delivering", ["new"])
        mark = "🚚 YO'LDA"
        key = "go_msg"
    elif act == "pick":
        ok = await db.move_status(oid, "picked_up", ["new"])
        mark = "✅ OLIB KETILDI"
        key = "picked_msg"
    else:
        await call.answer("Xatolik", show_alert=True)
        return

    if not ok:
        await call.answer("Allaqachon belgilangan", show_alert=True)
        return

    o = await db.get_order(oid)
    try:
        await call.message.edit_text(f"{call.message.html_text}\n\n<b>{mark}</b>", reply_markup=None)
    except Exception:
        pass

    lang = await db.get_lang(o["user_id"])
    try:
        await bot.send_message(o["user_id"], t(key, lang, oid=oid))
    except Exception:
        pass
    await call.answer("✅")