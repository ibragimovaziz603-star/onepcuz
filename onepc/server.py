import hmac, hashlib, json, time, logging, re
from pathlib import Path
from urllib.parse import parse_qsl

from aiohttp import web
from aiogram import Bot

import database as db
from config import BOT_TOKEN, ADMINS, TZ, SHOP_NAME, PICKUP_ADDRESS, LANGS
from notify import notify_new_order, to_admins, order_text

WEB = Path(__file__).parent / "web"
CACHE = Path(__file__).parent / "cache"
CACHE.mkdir(exist_ok=True)


def check_init_data(init_data: str):
    try:
        data = dict(parse_qsl(init_data, strict_parsing=True))
        received = data.pop("hash")
        if time.time() - int(data.get("auth_date", 0)) > 86400 * 7:
            return None
        check = "\n".join(f"{k}={v}" for k, v in sorted(data.items()))
        secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
        calc = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(calc, received):
            return None
        return json.loads(data["user"])
    except Exception:
        return None


def norm_phone(s):
    d = re.sub(r"\D", "", s or "")
    if not 9 <= len(d) <= 15:
        return None
    return "+" + d if len(d) > 9 else "+998" + d


def nm(row, p):
    return {l: row.get(f"{p}_{l}") or "" for l in LANGS}


def pj(p):
    return {"id": p["id"], "cat": p["cat_id"], "n": nm(p, "name"), "d": nm(p, "desc"), "price": p["price"],
            "photos": [f"/photo/{x}" for x in p["photos"]], "avg": round(p["avg"], 1), "cnt": p["cnt"]}


def ij(i):
    return {"id": i["id"], "n": nm(i, "name"), "price": i["price"], "qty": i["qty"], "photo": f"/photo/{i['photo']}"}


def oj(o):
    return {"id": o["id"], "status": o["status"], "kind": o["kind"], "total": o["total"],
            "date": o["created"].astimezone(TZ).strftime("%d.%m.%Y %H:%M"),
            "items": [{"n": nm(i, "name"), "price": i["price"], "qty": i["qty"]} for i in o["items"]]}


def create_app(bot: Bot, bot_username: str) -> web.Application:
    app = web.Application()

    def api(admin_only=False):
        def deco(fn):
            async def wrapper(request):
                try:
                    b = await request.json()
                except Exception:
                    b = {}
                u = check_init_data(b.get("initData", ""))
                if not u:
                    return web.json_response({"ok": False, "error": "auth"}, status=403)
                adm = u["id"] in ADMINS
                if admin_only and not adm:
                    return web.json_response({"ok": False, "error": "forbidden"}, status=403)
                full = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip() or "User"
                await db.upsert_user(u["id"], u.get("username"), full)
                try:
                    return web.json_response(await fn(b, u, adm))
                except Exception:
                    logging.exception("API xato")
                    return web.json_response({"ok": False, "error": "server"}, status=500)
            return wrapper
        return deco

    async def page(request):
        return web.FileResponse(WEB / "templates" / "app.html")

    async def pick(request):
        return web.FileResponse(WEB / "templates" / "pick.html")

    async def health(request):
        return web.Response(text="ok")

    async def photo(request):
        fid = request.match_info["fid"]
        if not re.fullmatch(r"[A-Za-z0-9_\-]{10,250}", fid):
            raise web.HTTPNotFound()
        path = CACHE / fid
        if not path.exists():
            try:
                await bot.download(fid, destination=path)
            except Exception as e:
                logging.warning("Rasm yuklanmadi: %s", e)
                raise web.HTTPNotFound()
        return web.Response(body=path.read_bytes(), content_type="image/jpeg",
                            headers={"Cache-Control": "public, max-age=604800"})

    @api()
    async def state(b, u, adm):
        me = await db.get_user(u["id"])
        return {"ok": True, "admin": adm, "bot": bot_username, "shop": SHOP_NAME, "pickup": PICKUP_ADDRESS,
                "me": {"name": me["full_name"], "phone": me["phone"] or "", "username": me["username"] or "",
                       "lang": me["lang"]},
                "cats": [{"id": c["id"], "n": nm(c, "name")} for c in await db.categories()],
                "favs": await db.fav_ids(u["id"]),
                "cartN": int(await db.cart_count(u["id"]))}

    @api()
    async def lang(b, u, adm):
        l = b.get("lang")
        if l not in LANGS:
            return {"ok": False, "error": "lang"}
        await db.set_lang(u["id"], l)
        return {"ok": True}

    @api()
    async def home(b, u, adm):
        return {"ok": True, "items": [pj(p) for p in await db.products(limit=200)]}

    @api()
    async def product(b, u, adm):
        pid = int(b.get("id", 0))
        rows = await db.products(ids=[pid])
        if not rows:
            return {"ok": False, "error": "nf"}
        return {"ok": True, "p": pj(rows[0]), "mine": await db.my_rating(pid, u["id"]),
                "fav": await db.is_fav(u["id"], pid), "incart": await db.in_cart(u["id"], pid)}

    @api(admin_only=True)
    async def cat_del(b, u, adm):
        await db.del_category(int(b.get("id", 0)))
        return {"ok": True}

    @api(admin_only=True)
    async def prod_del(b, u, adm):
        await db.del_product(int(b.get("id", 0)))
        return {"ok": True}

    @api()
    async def cart(b, u, adm):
        items = await db.cart_items(u["id"])
        return {"ok": True, "items": [ij(i) for i in items], "total": sum(i["price"] * i["qty"] for i in items)}

    @api()
    async def cart_add(b, u, adm):
        await db.cart_add(u["id"], int(b.get("id", 0)))
        return {"ok": True, "cartN": int(await db.cart_count(u["id"]))}

    @api()
    async def cart_set(b, u, adm):
        await db.cart_set(u["id"], int(b.get("id", 0)), int(b.get("qty", 0)))
        return {"ok": True, "cartN": int(await db.cart_count(u["id"]))}

    @api()
    async def fav(b, u, adm):
        return {"ok": True, "fav": await db.fav_toggle(u["id"], int(b.get("id", 0)))}

    @api()
    async def favs(b, u, adm):
        return {"ok": True, "items": [ij(i) for i in await db.fav_items(u["id"])]}

    @api()
    async def rate(b, u, adm):
        stars = int(b.get("stars", 0))
        if not 1 <= stars <= 5:
            return {"ok": False, "error": "stars"}
        avg, cnt = await db.rate(int(b.get("id", 0)), u["id"], stars)
        return {"ok": True, "avg": round(avg, 1), "cnt": cnt}

    @api()
    async def profile_save(b, u, adm):
        name = (b.get("name") or "").strip()[:60]
        phone = (b.get("phone") or "").strip()
        if not name:
            return {"ok": False, "error": "name"}
        if phone:
            phone = norm_phone(phone)
            if not phone:
                return {"ok": False, "error": "phone"}
        await db.save_profile(u["id"], name, phone)
        return {"ok": True, "name": name, "phone": phone}

    @api()
    async def checkout(b, u, adm):
        kind = b.get("kind")
        if kind not in ("delivery", "pickup"):
            return {"ok": False, "error": "kind"}
        name = (b.get("name") or "").strip()[:60]
        phone = norm_phone(b.get("phone"))
        ids = [int(x) for x in (b.get("ids") or [])][:50]
        if not name:
            return {"ok": False, "error": "name"}
        if not phone:
            return {"ok": False, "error": "phone"}
        if not ids:
            return {"ok": False, "error": "empty"}
        await db.save_profile(u["id"], name, phone)
        oid = await db.create_order(u["id"], u.get("username") or "", ids, kind, name, phone)
        if not oid:
            return {"ok": False, "error": "empty"}
        if kind == "pickup":
            await notify_new_order(bot, await db.get_order(oid))
        return {"ok": True, "id": oid, "need_loc": kind == "delivery", "name": name, "phone": phone,
                "cartN": int(await db.cart_count(u["id"]))}

    @api()
    async def orders(b, u, adm):
        return {"ok": True, "items": [oj(o) for o in await db.user_orders(u["id"])]}

    @api()
    async def order_confirm(b, u, adm):
        oid, ok = int(b.get("id", 0)), bool(b.get("ok"))
        o = await db.get_order(oid)
        if not o or o["user_id"] != u["id"] or o["kind"] != "delivery":
            return {"ok": False, "error": "state"}
        if not await db.move_status(oid, "received" if ok else "not_received", ["new", "delivering"], u["id"]):
            return {"ok": False, "error": "state"}
        o = await db.get_order(oid)
        head = (f"✅ <b>Mijoz buyurtma #{oid} ni QABUL QILDI</b>" if ok
                else f"⚠️ <b>Mijoz buyurtma #{oid} ni QABUL QILMADI</b>")
        await to_admins(bot, order_text(o, head))
        return {"ok": True}

    r = app.router
    r.add_get("/app", page)
    r.add_get("/pick", pick)
    r.add_get("/health", health)
    r.add_get("/photo/{fid}", photo)
    for path, fn in [("state", state), ("lang", lang), ("home", home), ("product", product),
                     ("cat/del", cat_del), ("product/del", prod_del), ("cart", cart),
                     ("cart/add", cart_add), ("cart/set", cart_set), ("fav", fav), ("favs", favs),
                     ("rate", rate), ("profile/save", profile_save), ("checkout", checkout),
                     ("orders", orders), ("order/confirm", order_confirm)]:
        r.add_post(f"/api/{path}", fn)
    r.add_static("/static", WEB / "static")
    return app