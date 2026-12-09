import time
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, CommandObject, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, MenuButtonWebApp, WebAppInfo

import database as db
from config import WEB_URL, ADMINS, SHOP_NAME, SUPPORT
from i18n import t, all_t
from keyboards import main_menu, lang_kb
from handlers.admin_add import begin_add, begin_cat
from handlers.orders import begin_loc

router = Router()
CHOOSE = "🌐 Tilni tanlang / Выберите язык / Choose language"


async def set_menu(bot: Bot, chat_id: int):
    if WEB_URL.startswith("https://"):
        try:
            await bot.set_chat_menu_button(chat_id=chat_id, menu_button=MenuButtonWebApp(
                text="❄ OnePC", web_app=WebAppInfo(url=f"{WEB_URL}/app?v={int(time.time())}")))
        except Exception:
            pass


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext, bot: Bot):
    await state.clear()
    u = message.from_user
    await db.upsert_user(u.id, u.username, u.full_name)
    await set_menu(bot, message.chat.id)
    arg = command.args or ""
    if arg == "cat" and u.id in ADMINS:
        await begin_cat(message, state)
        return
    if arg.startswith("add_") and arg[4:].isdigit() and u.id in ADMINS:
        await begin_add(message, state, int(arg[4:]))
        return
    if arg.startswith("loc_") and arg[4:].isdigit():
        await begin_loc(message, state, int(arg[4:]))
        return
    user = await db.get_user(u.id)
    if not user["lang"]:
        await message.answer(CHOOSE, reply_markup=lang_kb())
        return
    await welcome(message, user["lang"], u)


async def welcome(message: Message, lang: str, u):
    text = t("welcome", lang, name=u.full_name, shop=SHOP_NAME)
    if u.id in ADMINS:
        text += t("admin_welcome", lang)
    await message.answer(text, reply_markup=main_menu(lang))


@router.message(F.text.in_(all_t("btn_lang")))
async def change_lang(message: Message):
    await message.answer(CHOOSE, reply_markup=lang_kb())


@router.callback_query(F.data.startswith("lang_"))
async def set_lang(call: CallbackQuery):
    lang = call.data[5:]
    if lang not in ("uz", "ru", "en"):
        await call.answer()
        return
    u = call.from_user
    await db.upsert_user(u.id, u.username, u.full_name)
    await db.set_lang(u.id, lang)
    await call.message.delete()
    await welcome(call.message, lang, u)
    await call.answer()


@router.message(F.text.in_(all_t("btn_help")))
async def help_handler(message: Message):
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t("help", lang, support=SUPPORT))


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    lang = await db.get_lang(message.from_user.id)
    await message.answer(t("cancelled", lang), reply_markup=main_menu(lang))