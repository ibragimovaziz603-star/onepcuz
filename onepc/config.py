import os
from datetime import timedelta, timezone
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMINS = [int(x) for x in os.getenv("ADMINS", "8813677470").replace(" ", "").split(",") if x]
WEB_URL = os.getenv("WEB_URL", "").rstrip("/")
DATABASE_URL = os.getenv("DATABASE_URL", "")

WEB_HOST = "0.0.0.0"
WEB_PORT = int(os.getenv("PORT", 8081))   # UPG 8080 da, shuning uchun 8081

SHOP_NAME = "OnePC"
SUPPORT = "@onepcuz"   # o'zgartiring
PICKUP_ADDRESS = {     # o'zingizning manzilingizni yozing
    "uz": "Toshkent shahri (manzilni config.py da o'zgartiring)",
    "ru": "г. Ташкент (измените адрес в config.py)",
    "en": "Tashkent city (edit the address in config.py)",
}

LANGS = ["uz", "ru", "en"]
MIN_PHOTOS = 2
MAX_PHOTOS = 5
MIN_WORDS = 15

TZ = timezone(timedelta(hours=5))


def fmt(n) -> str:
    return f"{int(n):,}".replace(",", " ")

MAIN_GROUP_ID = -1006016207884
TOPIC_PRODUCTS = 3
TOPIC_ORDERS = 5
TOPIC_RECEIPTS = 7