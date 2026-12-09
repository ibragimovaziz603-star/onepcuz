import asyncpg
from config import DATABASE_URL

pool: asyncpg.Pool | None = None


async def init_db():
    global pool
    pool = await asyncpg.create_pool(DATABASE_URL, min_size=1, max_size=10)
    await pool.execute("""
    CREATE TABLE IF NOT EXISTS op_users(
        user_id BIGINT PRIMARY KEY, username TEXT, full_name TEXT, phone TEXT, lang TEXT,
        created TIMESTAMPTZ DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS op_cats(
        id BIGSERIAL PRIMARY KEY, name_uz TEXT NOT NULL, name_ru TEXT NOT NULL, name_en TEXT NOT NULL,
        created TIMESTAMPTZ DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS op_products(
        id BIGSERIAL PRIMARY KEY,
        cat_id BIGINT NOT NULL REFERENCES op_cats(id) ON DELETE CASCADE,
        name_uz TEXT NOT NULL, name_ru TEXT NOT NULL, name_en TEXT NOT NULL,
        desc_uz TEXT, desc_ru TEXT, desc_en TEXT,
        price BIGINT NOT NULL, photos TEXT[] NOT NULL, created TIMESTAMPTZ DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS op_cart(
        user_id BIGINT, product_id BIGINT REFERENCES op_products(id) ON DELETE CASCADE,
        qty INT DEFAULT 1, added TIMESTAMPTZ DEFAULT NOW(), PRIMARY KEY(user_id, product_id));
    CREATE TABLE IF NOT EXISTS op_favs(
        user_id BIGINT, product_id BIGINT REFERENCES op_products(id) ON DELETE CASCADE,
        PRIMARY KEY(user_id, product_id));
    CREATE TABLE IF NOT EXISTS op_ratings(
        product_id BIGINT REFERENCES op_products(id) ON DELETE CASCADE, user_id BIGINT,
        stars INT CHECK(stars BETWEEN 1 AND 5), PRIMARY KEY(product_id, user_id));
    CREATE TABLE IF NOT EXISTS op_orders(
        id BIGSERIAL PRIMARY KEY, user_id BIGINT NOT NULL, name TEXT, phone TEXT, username TEXT,
        kind TEXT, lat DOUBLE PRECISION, lon DOUBLE PRECISION, total BIGINT, status TEXT,
        created TIMESTAMPTZ DEFAULT NOW());
    CREATE TABLE IF NOT EXISTS op_items(
        id BIGSERIAL PRIMARY KEY, order_id BIGINT REFERENCES op_orders(id) ON DELETE CASCADE,
        product_id BIGINT, name_uz TEXT, name_ru TEXT, name_en TEXT, price BIGINT, qty INT);
    CREATE INDEX IF NOT EXISTS idx_op_prod_cat ON op_products(cat_id, id DESC);
    CREATE INDEX IF NOT EXISTS idx_op_orders_user ON op_orders(user_id, id DESC);
    """)


async def close_db():
    if pool:
        await pool.close()


# ---------- users ----------
async def upsert_user(uid, username, full_name):
    await pool.execute(
        """INSERT INTO op_users(user_id, username, full_name) VALUES($1,$2,$3)
           ON CONFLICT (user_id) DO UPDATE SET username=EXCLUDED.username""", uid, username, full_name)


async def get_user(uid):
    r = await pool.fetchrow("SELECT * FROM op_users WHERE user_id=$1", uid)
    return dict(r) if r else None


async def get_lang(uid) -> str:
    return (await pool.fetchval("SELECT lang FROM op_users WHERE user_id=$1", uid)) or "uz"


async def set_lang(uid, lang):
    await pool.execute("UPDATE op_users SET lang=$2 WHERE user_id=$1", uid, lang)


async def save_profile(uid, name, phone):
    await pool.execute("UPDATE op_users SET full_name=$2, phone=$3 WHERE user_id=$1", uid, name, phone)


# ---------- menyular ----------
async def categories():
    return [dict(r) for r in await pool.fetch("SELECT * FROM op_cats ORDER BY id")]


async def get_category(cid):
    r = await pool.fetchrow("SELECT * FROM op_cats WHERE id=$1", cid)
    return dict(r) if r else None


async def add_category(uz, ru, en):
    return await pool.fetchval(
        "INSERT INTO op_cats(name_uz,name_ru,name_en) VALUES($1,$2,$3) RETURNING id", uz, ru, en)


async def del_category(cid):
    await pool.execute("DELETE FROM op_cats WHERE id=$1", cid)


# ---------- mahsulotlar ----------
_SEL = """SELECT p.*, COALESCE(AVG(r.stars),0)::float AS avg, COUNT(r.stars)::int AS cnt
          FROM op_products p LEFT JOIN op_ratings r ON r.product_id=p.id"""


async def products(ids=None, limit=200):
    args, where = [], ""
    if ids is not None:
        args.append(ids)
        where = " WHERE p.id=ANY($1::bigint[])"
    sql = _SEL + where + f" GROUP BY p.id ORDER BY p.id DESC LIMIT {int(limit)}"
    return [dict(r) for r in await pool.fetch(sql, *args)]


async def add_product(cat, d):
    return await pool.fetchval(
        """INSERT INTO op_products(cat_id,name_uz,name_ru,name_en,desc_uz,desc_ru,desc_en,price,photos)
           VALUES($1,$2,$3,$4,$5,$6,$7,$8,$9) RETURNING id""",
        cat, d["name_uz"], d["name_ru"], d["name_en"], d["desc_uz"], d["desc_ru"], d["desc_en"],
        d["price"], d["photos"])


async def del_product(pid):
    await pool.execute("DELETE FROM op_products WHERE id=$1", pid)


async def my_rating(pid, uid):
    return await pool.fetchval("SELECT stars FROM op_ratings WHERE product_id=$1 AND user_id=$2", pid, uid) or 0


async def rate(pid, uid, stars):
    await pool.execute(
        """INSERT INTO op_ratings(product_id,user_id,stars)
           SELECT id,$2,$3 FROM op_products WHERE id=$1
           ON CONFLICT (product_id,user_id) DO UPDATE SET stars=EXCLUDED.stars""", pid, uid, stars)
    r = await pool.fetchrow(
        "SELECT COALESCE(AVG(stars),0)::float a, COUNT(*)::int c FROM op_ratings WHERE product_id=$1", pid)
    return r["a"], r["c"]


# ---------- savat / saqlanganlar ----------
async def in_cart(uid, pid):
    return bool(await pool.fetchval("SELECT 1 FROM op_cart WHERE user_id=$1 AND product_id=$2", uid, pid))


async def is_fav(uid, pid):
    return bool(await pool.fetchval("SELECT 1 FROM op_favs WHERE user_id=$1 AND product_id=$2", uid, pid))


async def fav_ids(uid):
    return [r["product_id"] for r in await pool.fetch("SELECT product_id FROM op_favs WHERE user_id=$1", uid)]


_ITEM = "p.id, p.name_uz, p.name_ru, p.name_en, p.price, p.photos[1] AS photo"


async def cart_items(uid):
    rows = await pool.fetch(
        f"""SELECT {_ITEM}, c.qty FROM op_cart c JOIN op_products p ON p.id=c.product_id
            WHERE c.user_id=$1 ORDER BY c.added DESC""", uid)
    return [dict(r) for r in rows]


async def cart_count(uid):
    return await pool.fetchval("SELECT COALESCE(SUM(qty),0) FROM op_cart WHERE user_id=$1", uid)


async def cart_add(uid, pid):
    await pool.execute(
        """INSERT INTO op_cart(user_id,product_id) SELECT $1,id FROM op_products WHERE id=$2
           ON CONFLICT (user_id,product_id) DO UPDATE SET qty=LEAST(op_cart.qty+1,99)""", uid, pid)


async def cart_set(uid, pid, qty):
    if qty <= 0:
        await pool.execute("DELETE FROM op_cart WHERE user_id=$1 AND product_id=$2", uid, pid)
    else:
        await pool.execute("UPDATE op_cart SET qty=$3 WHERE user_id=$1 AND product_id=$2", uid, pid, min(qty, 99))


async def fav_toggle(uid, pid):
    r = await pool.fetchval("DELETE FROM op_favs WHERE user_id=$1 AND product_id=$2 RETURNING 1", uid, pid)
    if r:
        return False
    await pool.execute(
        "INSERT INTO op_favs(user_id,product_id) SELECT $1,id FROM op_products WHERE id=$2 ON CONFLICT DO NOTHING",
        uid, pid)
    return True


async def fav_items(uid):
    rows = await pool.fetch(
        f"""SELECT {_ITEM}, 1 AS qty FROM op_favs f JOIN op_products p ON p.id=f.product_id
            WHERE f.user_id=$1 ORDER BY p.id DESC""", uid)
    return [dict(r) for r in rows]


# ---------- buyurtmalar ----------
async def create_order(uid, username, pids, kind, name, phone):
    async with pool.acquire() as con, con.transaction():
        rows = await con.fetch(
            """SELECT p.id, p.name_uz, p.name_ru, p.name_en, p.price, COALESCE(c.qty,1) AS qty
               FROM op_products p LEFT JOIN op_cart c ON c.product_id=p.id AND c.user_id=$1
               WHERE p.id=ANY($2::bigint[])""", uid, pids)
        if not rows:
            return None
        total = sum(r["price"] * r["qty"] for r in rows)
        status = "need_loc" if kind == "delivery" else "new"
        oid = await con.fetchval(
            """INSERT INTO op_orders(user_id,name,phone,username,kind,total,status)
               VALUES($1,$2,$3,$4,$5,$6,$7) RETURNING id""", uid, name, phone, username, kind, total, status)
        await con.executemany(
            """INSERT INTO op_items(order_id,product_id,name_uz,name_ru,name_en,price,qty)
               VALUES($1,$2,$3,$4,$5,$6,$7)""",
            [(oid, r["id"], r["name_uz"], r["name_ru"], r["name_en"], r["price"], r["qty"]) for r in rows])
        await con.execute("DELETE FROM op_cart WHERE user_id=$1 AND product_id=ANY($2::bigint[])",
                          uid, [r["id"] for r in rows])
        return oid


async def _attach(rows):
    out = [dict(r) for r in rows]
    if not out:
        return out
    items = await pool.fetch("SELECT * FROM op_items WHERE order_id=ANY($1::bigint[]) ORDER BY id",
                             [o["id"] for o in out])
    m = {}
    for i in items:
        m.setdefault(i["order_id"], []).append(dict(i))
    for o in out:
        o["items"] = m.get(o["id"], [])
    return out


async def get_order(oid):
    rows = await _attach(await pool.fetch("SELECT * FROM op_orders WHERE id=$1", oid))
    return rows[0] if rows else None


async def user_orders(uid, limit=30):
    return await _attach(await pool.fetch(
        "SELECT * FROM op_orders WHERE user_id=$1 ORDER BY id DESC LIMIT $2", uid, limit))


async def move_status(oid, new, allowed, uid=None):
    r = await pool.fetchrow(
        """UPDATE op_orders SET status=$2 WHERE id=$1 AND status=ANY($3::text[])
           AND ($4::bigint IS NULL OR user_id=$4) RETURNING id""", oid, new, allowed, uid)
    return bool(r)


async def set_location(oid, uid, lat, lon):
    r = await pool.fetchrow(
        """UPDATE op_orders SET lat=$3, lon=$4, status='new'
           WHERE id=$1 AND user_id=$2 AND status='need_loc' RETURNING id""", oid, uid, lat, lon)
    return bool(r)