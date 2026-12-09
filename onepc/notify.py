import html
from config import ADMINS, MAIN_GROUP_ID, TOPIC_PRODUCTS, TOPIC_ORDERS, TOPIC_RECEIPTS, fmt
from keyboards import order_admin_kb

KIND = {"delivery": "🚚 Yetkazib berish (dastavka)", "pickup": "🏪 Mijoz mahsulotni O'ZI OLIB KETADI"}


def user_link(o):
    return f'<a href="tg://user?id={o["user_id"]}">{html.escape(o["name"] or "—")}</a>'


def order_text(o, head):
    # MUAMMO SHU YERDA EDI: name emas, name_uz/name_ru/name_en ishlatilishi kerak
    lines = "\n".join(
        f"• {html.escape(i.get('name_uz') or i.get('name') or 'Noma`lum')} × {i['qty']} = {fmt(i['price'] * i['qty'])}"
        for i in o["items"]
    )
    return (f"{head}\n\n👤 {user_link(o)}\n📞 <code>{html.escape(o['phone'] or '')}</code>\n"
            f"🔗 @{o['username'] or 'yoq'} · <code>{o['user_id']}</code>\n{KIND.get(o['kind'], '')}\n\n"
            f"{lines}\n\n💰 <b>Jami: {fmt(o['total'])} so'm</b>")


async def send_to_topic(bot, topic_id, text, kb=None):
    if not topic_id:
        return
    try:
        await bot.send_message(
            chat_id=MAIN_GROUP_ID,
            message_thread_id=topic_id,
            text=text,
            reply_markup=kb
        )
    except Exception as e:
        print(f"Guruhga yuborishda xato: {e}")


async def notify_new_order(bot, o):
    text = order_text(o, f"🛒 <b>Yangi buyurtma #{o['id']}</b>")
    kb = order_admin_kb(o["id"], o["kind"])

    await send_to_topic(bot, TOPIC_ORDERS, text, kb)

    for a in ADMINS:
        try:
            await bot.send_message(a, text, reply_markup=kb)
        except Exception:
            pass

    if o.get("lat") is not None:
        try:
            await bot.send_location(MAIN_GROUP_ID, o["lat"], o["lon"], message_thread_id=TOPIC_ORDERS)
        except Exception:
            pass


async def to_admins(bot, text, kb=None, chat_type="admin"):
    topic_id = None
    if chat_type == "admin":
        topic_id = TOPIC_PRODUCTS
    elif chat_type == "order":
        topic_id = TOPIC_ORDERS
    elif chat_type == "receipt":
        topic_id = TOPIC_RECEIPTS

    if topic_id:
        await send_to_topic(bot, topic_id, text, kb)

    for a in ADMINS:
        try:
            await bot.send_message(a, text, reply_markup=kb)
        except Exception:
            pass