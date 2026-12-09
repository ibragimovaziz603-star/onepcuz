from aiogram.types import (ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup,
                           InlineKeyboardButton, WebAppInfo)
from config import WEB_URL
from i18n import t

DONE = "✅ Rasmlar tayyor"  # Bu endi ishlatilmaydi, lekin xatolik bo'lmasligi uchun qoldiramiz


def main_menu(lang):
    # Faqat Yordam va Til tugmalari qoladi
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("btn_help", lang)), KeyboardButton(text=t("btn_lang", lang))]
        ],
        resize_keyboard=True
    )


def lang_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🇺🇿 O'zbekcha", callback_data="lang_uz")],
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")]])


def webapp_kb(text, url):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=text, web_app=WebAppInfo(url=url))]])


def photos_kb(lang):
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
        [KeyboardButton(text=t("btn_done_photos", lang))],
        [KeyboardButton(text=t("btn_cancel", lang))]
    ])


def cancel_kb(lang):
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[[KeyboardButton(text=t("btn_cancel", lang))]])


def loc_kb(lang):
    rows = [[KeyboardButton(text=t("btn_loc", lang), request_location=True)]]
    if WEB_URL.startswith("https://"):
        rows.append([KeyboardButton(text=t("btn_map", lang), web_app=WebAppInfo(url=f"{WEB_URL}/pick"))])
    rows.append([KeyboardButton(text=t("btn_cancel", lang))])
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=rows)


def confirm_kb(lang):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=t("btn_yes", lang), callback_data="add_ok"),
        InlineKeyboardButton(text=t("btn_no", lang), callback_data="add_no")]])


def order_admin_kb(oid, kind):
    if kind == "pickup":
        b = InlineKeyboardButton(text="✅ Olib ketdi", callback_data=f"ord_pick_{oid}")
    else:
        b = InlineKeyboardButton(text="🚚 Yo'lga chiqdi", callback_data=f"ord_go_{oid}")
    return InlineKeyboardMarkup(inline_keyboard=[[b]])