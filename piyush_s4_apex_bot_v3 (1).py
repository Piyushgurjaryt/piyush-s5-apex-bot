#!/usr/bin/env python3
"""
PIYUSH S4 APEX ULTRA PRO — Black-Gold Luxury UI + 5-Level Cross Loss Engine + Penta-Calc
Features:
- Ultra-Premium Dual-Glass Blockquote Telegram UI + Black-Titanium/24K-Gold Dynamic UPI QR
- Strict 5-Level Maintenance (1/5 to 5/5):
    * Levels 1–4 miss -> Step-Up Recovery (NO loss counted, streak preserved)
    * Level 5 miss (5-Level Cross) -> +1 Loss counted (5-Lvl Cross Loss ONLY), streak reset, cycle reset to 1/5
- 5 Independent Full-Power Mathematical Engines across Levels 1–5 (Penta-Calc AI)
- Exclusive Owner Admin Command Center (Locked to ID: 8643301899)
"""

import io
import os
import re
import json
import math
import time
import html
import signal
import secrets
import logging
import threading
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests
import telebot
from telebot import types, apihelper
from PIL import Image, ImageDraw, ImageFont

try:
    import qrcode
    HAS_LOCAL_QRCODE = True
except ImportError:
    HAS_LOCAL_QRCODE = False

# =============================================================================
# CONFIGURATION (EXCLUSIVE OWNER LOCK + BOT TOKEN)
# =============================================================================
BOT_TOKEN = os.environ.get(
    "BOT_TOKEN",
    "9220820549:AAFsAqh3ec9aEgSs6vpIYVhYHfFtlrNRIS4"
)

OWNER_ID = 8643301899
OWNER_USERNAME = "PIYUSHx_VOID"
DEFAULT_UPI_ID = "8839433436@fam"
PAYEE_NAME = "PIYUSH S4 APEX"

APIS = {
    "1M": [
        "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json",
        "https://api.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json",
        "https://draw.ar-lottery02.com/WinGo/WinGo_1M/GetHistoryIssuePage.json",
        "https://api.91clubapi.com/api/webapi/GetNoaverageEmerdList",
    ],
    "30S": [
        "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json",
        "https://api.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json",
        "https://draw.ar-lottery02.com/WinGo/WinGo_30S/GetHistoryIssuePage.json",
        "https://api.91clubapi.com/api/webapi/GetNoaverageEmerdList",
    ],
}

CUSTOM_RELAY_URL = os.environ.get("WINGO_RELAY_URL", "").strip()

HTTP_SESSION = requests.Session()
BROWSER_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 13; SM-G998B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-IN,en-GB;q=0.9,en-US;q=0.8,en;q=0.7",
    "Origin": "https://ar-lottery01.com",
    "Referer": "https://ar-lottery01.com/",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
}

POLL_INTERVAL = 2.0
MAX_LEVEL = 5
DATA_DIR = Path(os.environ.get("S4_APEX_DATA_DIR", str(Path(__file__).resolve().parent)))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "s4_apex_db.json"
IST = timezone(timedelta(hours=5, minutes=30))

# Subscription Plans
PLANS = {
    "1h": {
        "code": "1H",
        "plain": "1 HOUR TRIAL",
        "title": "𝟭 ʜᴏᴜʀ",
        "badge": "⚡ ᴛʀɪᴀʟ ᴘᴀꜱꜱ",
        "price": 39,
        "seconds": 3600,
        "duration_text": "𝟭 ʜᴏᴜʀ (𝟲𝟬 ᴍɪɴꜱ)",
    },
    "1d": {
        "code": "1D",
        "plain": "1 DAY VIP PASS",
        "title": "𝟭 ᴅᴀʏ",
        "badge": "🔥 ᴅᴀɪʟʏ ᴘᴀꜱꜱ",
        "price": 99,
        "seconds": 86400,
        "duration_text": "𝟮𝟰 ʜᴏᴜʀꜱ (𝟭 ᴅᴀʏ)",
    },
    "7d": {
        "code": "7D",
        "plain": "7 DAYS VIP PASS",
        "title": "𝟳 ᴅᴀʏꜱ",
        "badge": "💎 ᴡᴇᴇᴋʟʏ ᴠɪᴘ",
        "price": 499,
        "seconds": 7 * 86400,
        "duration_text": "𝟳 ᴅᴀʏꜱ (𝟭 ᴡᴇᴇᴋ)",
    },
    "30d": {
        "code": "30D",
        "plain": "30 DAYS BOSS VIP",
        "title": "𝟯𝟬 ᴅᴀʏꜱ",
        "badge": "👑 ᴍᴏɴᴛʜʟʏ ʙᴏꜱꜱ",
        "price": 999,
        "seconds": 30 * 86400,
        "duration_text": "𝟯𝟬 ᴅᴀʏꜱ (𝟭 ᴍᴏɴᴛʜ)",
    },
}

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO,
)
log = logging.getLogger("PiyushS4ApexUltraPro")

apihelper.READ_TIMEOUT = 45
apihelper.CONNECT_TIMEOUT = 20

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")


# =============================================================================
# LUXURY UI TYPOGRAPHY, BADGES & PROGRESS VISUALS (MOBILE-SAFE WIDTH)
# =============================================================================
BOLD_DIGITS = str.maketrans("0123456789", "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵")
UI_BRAND = "◈ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ ◈"
UI_TAG = "✦ 𝗕𝗟𝗔𝗖𝗞 𝗘𝗗𝗜𝗧𝗜𝗢𝗡 • 𝟱-𝗟𝗩𝗟 𝗣𝗥𝗢 ✦"
UI_LINE = "▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬"
UI_DOTS = "┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄"


def bold_num(val) -> str:
    return str(val).translate(BOLD_DIGITS)


def format_mode_label(mode: str) -> str:
    if mode == "30S":
        return f"ᴡɪɴɢᴏ {bold_num(30)} ꜱᴇᴄ"
    return f"ᴡɪɴɢᴏ {bold_num(1)} ᴍɪɴ"


def level_tracker(level: int) -> str:
    lv = max(1, min(MAX_LEVEL, int(level)))
    return ("◆" * lv) + ("◇" * (MAX_LEVEL - lv))


def progress_bar(pct: int, width: int = 8) -> str:
    pct_clamped = max(0, min(100, int(pct)))
    filled = round((pct_clamped / 100.0) * width)
    return ("▰" * filled) + ("▱" * (width - filled))


def format_remaining(expiry_ts: float) -> str:
    rem = int(expiry_ts - time.time())
    if rem <= 0:
        return "ᴇxᴘɪʀᴇᴅ"
    days, rem = divmod(rem, 86400)
    hours, rem = divmod(rem, 3600)
    mins, secs = divmod(rem, 60)
    parts = []
    if days > 0:
        parts.append(f"{bold_num(days)}ᴅ")
    if hours > 0:
        parts.append(f"{bold_num(hours)}ʜ")
    if mins > 0:
        parts.append(f"{bold_num(mins)}ᴍ")
    if not parts:
        parts.append(f"{bold_num(secs)}ꜱ")
    return " ".join(parts)


def format_time_ist(ts: float) -> str:
    dt = datetime.fromtimestamp(ts, tz=IST)
    return bold_num(dt.strftime("%d-%m-%Y %I:%M %p")) + " ɪꜱᴛ"


def parse_custom_duration(raw: str):
    s = raw.strip().lower().replace(" ", "")
    m = re.fullmatch(r"(\d+)(m|min|mins|h|hr|hrs|d|day|days|w|wk|week|weeks)", s)
    if not m:
        return None, None
    qty = int(m.group(1))
    unit = m.group(2)
    if qty <= 0 or qty > 3650:
        return None, None
    if unit.startswith("m"):
        return qty * 60, f"{bold_num(qty)} ᴍɪɴ"
    if unit.startswith("h"):
        return qty * 3600, f"{bold_num(qty)} ʜᴏᴜʀ" + ("ꜱ" if qty > 1 else "")
    if unit.startswith("w"):
        return qty * 7 * 86400, f"{bold_num(qty)} ᴡᴇᴇᴋ" + ("ꜱ" if qty > 1 else "")
    return qty * 86400, f"{bold_num(qty)} ᴅᴀʏ" + ("ꜱ" if qty > 1 else "")


# =============================================================================
# BLACK-TITANIUM & 24K GOLD DYNAMIC UPI QR CARD GENERATOR
# =============================================================================
def build_upi_uri(upi_id: str, amount: int, plan_code: str) -> str:
    params = urllib.parse.urlencode({
        "pa": upi_id,
        "pn": PAYEE_NAME,
        "am": f"{amount:.2f}",
        "cu": "INR",
        "tn": f"S4APEX_{plan_code}_VIP",
    })
    return f"upi://pay?{params}"


def _load_font(size: int, bold: bool = True):
    candidates = (
        [
            "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/system/fonts/Roboto-Bold.ttf",
        ]
        if bold else
        [
            "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/system/fonts/Roboto-Regular.ttf",
        ]
    )
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def _fetch_raw_qr_image(upi_uri: str, qr_size: int = 440) -> Image.Image:
    if HAS_LOCAL_QRCODE:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=12,
            border=2,
        )
        qr.add_data(upi_uri)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#09131C", back_color="#F7FFF9").convert("RGBA")
        return img.resize((qr_size, qr_size), Image.NEAREST)

    encoded = urllib.parse.quote(upi_uri, safe="")
    url = (
        f"https://api.qrserver.com/v1/create-qr-code/"
        f"?size={qr_size}x{qr_size}&ecc=H&margin=12&color=09131c&bgcolor=f7fff9&data={encoded}"
    )
    resp = requests.get(url, timeout=12)
    resp.raise_for_status()
    return Image.open(io.BytesIO(resp.content)).convert("RGBA").resize((qr_size, qr_size), Image.NEAREST)


def _draw_center_text(draw: ImageDraw.ImageDraw, y: int, text: str, font, fill, canvas_w: int):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((canvas_w - tw) / 2, y), text, font=font, fill=fill)


def _draw_corner_brackets(draw: ImageDraw.ImageDraw, x1, y1, x2, y2, length, color, width=4):
    draw.line([(x1, y1), (x1 + length, y1)], fill=color, width=width)
    draw.line([(x1, y1), (x1, y1 + length)], fill=color, width=width)
    draw.line([(x2 - length, y1), (x2, y1)], fill=color, width=width)
    draw.line([(x2, y1), (x2, y1 + length)], fill=color, width=width)
    draw.line([(x1, y2), (x1 + length, y2)], fill=color, width=width)
    draw.line([(x1, y2 - length), (x1, y2)], fill=color, width=width)
    draw.line([(x2 - length, y2), (x2, y2)], fill=color, width=width)
    draw.line([(x2, y2 - length), (x2, y2)], fill=color, width=width)


def generate_dynamic_qr_card(plan_key: str, upi_id: str) -> io.BytesIO:
    p = PLANS[plan_key]
    amount = p["price"]
    upi_uri = build_upi_uri(upi_id, amount, p["code"])
    qr_img = _fetch_raw_qr_image(upi_uri, qr_size=440)

    # Center S4 Gold Medallion inside QR (safe under ECC_H)
    qr_draw = ImageDraw.Draw(qr_img)
    cx, cy = qr_img.width // 2, qr_img.height // 2
    qr_draw.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=(247, 255, 249, 255))
    qr_draw.ellipse(
        [cx - 38, cy - 38, cx + 38, cy + 38],
        fill=(10, 14, 22, 255),
        outline=(236, 186, 62, 255),
        width=4,
    )
    f_logo = _load_font(36, bold=True)
    lb = qr_draw.textbbox((0, 0), "S4", font=f_logo)
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]
    qr_draw.text((cx - lw / 2 - lb[0], cy - lh / 2 - lb[1]), "S4", font=f_logo, fill=(255, 218, 108, 255))

    W, H = 700, 920
    card = Image.new("RGBA", (W, H), (6, 9, 14, 255))
    draw = ImageDraw.Draw(card)

    # Luxury carbon-slate vertical gradient
    for row in range(0, H, 3):
        ratio = row / H
        r = int(6 + ratio * 10)
        g = int(9 + ratio * 13)
        b = int(14 + ratio * 18)
        draw.line([(0, row), (W, row)], fill=(r, g, b, 255), width=3)

    # Subtle diagonal titanium sheen accents
    for offset in range(-H, W, 64):
        draw.line([(offset, 0), (offset + H, H)], fill=(255, 215, 100, 8), width=2)

    # Outer 24K Gold Frame + Inner Cyan-Emerald Rim
    draw.rounded_rectangle(
        [18, 18, W - 18, H - 18],
        radius=36,
        fill=(9, 13, 20, 238),
        outline=(236, 186, 62, 255),
        width=4,
    )
    draw.rounded_rectangle(
        [30, 30, W - 30, H - 30],
        radius=28,
        outline=(52, 240, 185, 105),
        width=2,
    )
    _draw_corner_brackets(draw, 44, 44, W - 44, H - 44, 28, (255, 218, 108, 255), width=4)

    # Top VIP Crown Badge
    draw.rounded_rectangle(
        [180, 44, W - 180, 74],
        radius=14,
        fill=(32, 25, 10, 255),
        outline=(245, 198, 72, 220),
        width=2,
    )
    _draw_center_text(draw, 51, "BLACK EDITION  •  VIP GATEWAY", _load_font(14, True), (255, 222, 118, 255), W)

    # Main Title Header
    _draw_center_text(draw, 86, "PIYUSH S4 APEX", _load_font(34, True), (255, 244, 208, 255), W)
    _draw_center_text(draw, 128, "AUTO-AMOUNT INSTANT UPI CHECKOUT", _load_font(15, True), (64, 245, 185, 255), W)

    # Split Plan & Amount Luxury Bar
    draw.rounded_rectangle(
        [62, 160, W - 62, 242],
        radius=22,
        fill=(18, 23, 34, 255),
        outline=(245, 198, 72, 240),
        width=2,
    )
    _draw_center_text(draw, 171, f"{p['plain']}   •   PAY RS.{amount}", _load_font(28, True), (255, 220, 98, 255), W)
    _draw_center_text(draw, 210, "EXACT AMOUNT LOCKED IN QR  •  SUBMIT 12-DIGIT UTR", _load_font(13, True), (195, 248, 228, 255), W)

    # QR Vault with Ambient Gold Glow Frame
    vault_size = 484
    qx = (W - vault_size) // 2
    qy = 264
    draw.rounded_rectangle(
        [qx - 8, qy - 8, qx + vault_size + 8, qy + vault_size + 8],
        radius=34,
        outline=(52, 240, 185, 120),
        width=2,
    )
    draw.rounded_rectangle(
        [qx, qy, qx + vault_size, qy + vault_size],
        radius=28,
        fill=(247, 255, 249, 255),
        outline=(245, 198, 72, 255),
        width=4,
    )
    card.paste(qr_img, (qx + 22, qy + 22), qr_img)

    # UPI ID Pill
    draw.rounded_rectangle(
        [88, 770, W - 88, 822],
        radius=18,
        fill=(15, 24, 34, 255),
        outline=(64, 245, 185, 180),
        width=2,
    )
    _draw_center_text(draw, 783, f"UPI ID:  {upi_id}", _load_font(23, True), (255, 240, 188, 255), W)

    # Payment Apps & Branding Footer
    _draw_center_text(draw, 840, "FAMPAY   •   PHONEPE   •   GPAY   •   PAYTM   •   BHIM", _load_font(14, True), (72, 242, 182, 255), W)
    _draw_center_text(draw, 868, "POWERED BY PIYUSHxVOID   |   5-LEVEL CROSS SAFE ENGINE", _load_font(13, False), (154, 178, 196, 255), W)

    buf = io.BytesIO()
    card.convert("RGB").save(buf, format="PNG", optimize=True)
    buf.seek(0)
    buf.name = f"S4_APEX_BLACK_QR_{amount}.png"
    return buf


# =============================================================================
# PERSISTENT JSON DATABASE
# =============================================================================
DB_LOCK = threading.Lock()
DB = {
    "upi_id": DEFAULT_UPI_ID,
    "vips": {},
    "pending": {},
    "used_utrs": [],
    "known_users": {},
}


def load_db():
    global DB
    with DB_LOCK:
        if DB_PATH.exists():
            try:
                with open(DB_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    DB["upi_id"] = loaded.get("upi_id") or DEFAULT_UPI_ID
                    DB["vips"] = loaded.get("vips", {}) if isinstance(loaded.get("vips"), dict) else {}
                    DB["pending"] = loaded.get("pending", {}) if isinstance(loaded.get("pending"), dict) else {}
                    DB["used_utrs"] = loaded.get("used_utrs", []) if isinstance(loaded.get("used_utrs"), list) else []
                    ku = loaded.get("known_users", {})
                    DB["known_users"] = ku if isinstance(ku, dict) else {}
            except Exception as e:
                log.error("Failed loading DB: %s", e)
        if not DB.get("upi_id") or DB.get("upi_id") == "yourupi@oksbi":
            DB["upi_id"] = DEFAULT_UPI_ID
        save_db_unlocked()


def save_db_unlocked():
    try:
        tmp = DB_PATH.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(DB, f, indent=2)
        os.replace(tmp, DB_PATH)
    except Exception as e:
        log.error("Failed saving DB: %s", e)


def register_user(user_obj):
    if not user_obj:
        return
    uid = str(user_obj.id)
    name = (user_obj.first_name or "User").strip()
    uname = user_obj.username or ""
    with DB_LOCK:
        prev = DB["known_users"].get(uid)
        if not prev or prev.get("name") != name or prev.get("username") != uname:
            DB["known_users"][uid] = {
                "name": name,
                "username": uname,
                "joined_at": prev.get("joined_at", time.time()) if prev else time.time(),
            }
            save_db_unlocked()


def is_admin(user_id: int) -> bool:
    return int(user_id) == OWNER_ID


def get_vip_info(user_id: int):
    with DB_LOCK:
        info = DB["vips"].get(str(user_id))
        if not info:
            return None
        if time.time() >= float(info.get("expires_at", 0)):
            return None
        return dict(info)


def has_access(user_id: int) -> bool:
    return is_admin(user_id) or (get_vip_info(user_id) is not None)


def grant_subscription(
    user_id: int,
    duration_seconds: int,
    plan_label: str,
    plan_key: str = "custom",
    chat_id: int = None,
    name: str = None,
    username: str = None,
) -> float:
    now = time.time()
    uid_str = str(user_id)
    with DB_LOCK:
        existing = DB["vips"].get(uid_str)
        known = DB["known_users"].get(uid_str, {})
        base = max(now, float(existing.get("expires_at", 0))) if existing else now
        new_expiry = base + duration_seconds
        DB["vips"][uid_str] = {
            "plan_key": plan_key,
            "plan_label": plan_label,
            "expires_at": new_expiry,
            "activated_at": now,
            "chat_id": chat_id or (existing.get("chat_id") if existing else user_id),
            "mode": (existing.get("mode") if existing else "1M") or "1M",
            "auto_on": True,
            "expired_notified": False,
            "name": name or (existing.get("name") if existing else None) or known.get("name", "User"),
            "username": username if username is not None else (existing.get("username") if existing else known.get("username", "")),
        }
        save_db_unlocked()
        return new_expiry


def update_vip_prefs(user_id: int, auto_on: bool = None, mode: str = None, chat_id: int = None):
    with DB_LOCK:
        info = DB["vips"].get(str(user_id))
        if not info:
            return
        if auto_on is not None:
            info["auto_on"] = auto_on
        if mode is not None:
            info["mode"] = mode
        if chat_id is not None:
            info["chat_id"] = chat_id
        save_db_unlocked()


def revoke_vip(user_id: int) -> bool:
    with DB_LOCK:
        info = DB["vips"].get(str(user_id))
        if not info:
            return False
        info["expires_at"] = time.time() - 1
        info["auto_on"] = False
        info["expired_notified"] = True
        save_db_unlocked()
        return True


def add_pending_utr(user_obj, chat_id: int, plan_key: str, utr: str, photo_id: str = None):
    clean_utr = re.sub(r"\s+", "", utr).upper()
    if not re.fullmatch(r"[A-Z0-9]{6,32}", clean_utr):
        return False, "ɪɴᴠᴀʟɪᴅ ᴜᴛʀ ꜰᴏʀᴍᴀᴛ! ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴠᴀʟɪᴅ 𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ / ʀᴇꜰᴇʀᴇɴᴄᴇ ɴᴜᴍʙᴇʀ.", None

    with DB_LOCK:
        if clean_utr in DB["used_utrs"]:
            return False, "ᴛʜɪꜱ ᴜᴛʀ ʜᴀꜱ ᴀʟʀᴇᴀᴅʏ ʙᴇᴇɴ ᴜꜱᴇᴅ!", None
        for p in DB["pending"].values():
            if p.get("utr") == clean_utr:
                return False, "ᴛʜɪꜱ ᴜᴛʀ ɪꜱ ᴀʟʀᴇᴀᴅʏ ɪɴ ᴘᴇɴᴅɪɴɢ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ!", None

        order_id = "REQ-" + secrets.token_hex(2).upper()
        while order_id in DB["pending"]:
            order_id = "REQ-" + secrets.token_hex(2).upper()

        record = {
            "order_id": order_id,
            "user_id": user_obj.id,
            "chat_id": chat_id,
            "name": (user_obj.first_name or "User").strip(),
            "username": user_obj.username or "",
            "plan_key": plan_key,
            "price": PLANS[plan_key]["price"],
            "utr": clean_utr,
            "photo_id": photo_id,
            "created_at": time.time(),
        }
        DB["pending"][order_id] = record
        save_db_unlocked()
        return True, "ᴏᴋ", record


def get_panel_counts():
    now = time.time()
    with DB_LOCK:
        total_users = len(DB["known_users"])
        pending_cnt = len(DB["pending"])
        live_cnt = 0
        exp_cnt = 0
        for uid_str, v in DB["vips"].items():
            if int(uid_str) == OWNER_ID:
                continue
            if float(v.get("expires_at", 0)) > now:
                live_cnt += 1
            else:
                exp_cnt += 1
        upi = DB.get("upi_id", DEFAULT_UPI_ID)
    return total_users, pending_cnt, live_cnt, exp_cnt, upi


# =============================================================================
# ULTRA-PREMIUM LUXURY TELEGRAM UI TEMPLATES (DUAL-GLASS + 5-LVL CROSS RULE)
# =============================================================================
def build_prediction_card(
    mode: str,
    next_period: str,
    side: str,
    digit: int,
    level: int,
    confidence: int = 90,
    engine_tag: str = "ᴠ𝟭 • ᴍᴀʀᴋᴏᴠ-ᴇɴᴛʀᴏᴘʏ",
) -> str:
    side_icon = "🔴" if side == "BIG" else "🟢"
    side_styled = "𝗕𝗜𝗚" if side == "BIG" else "𝗦𝗠𝗔𝗟𝗟"
    bar = progress_bar(confidence, 7)
    lvl_track = level_tracker(level)

    lvl_badge = "🔥 ʙᴏꜱꜱ ʟᴠʟ" if level == MAX_LEVEL else f"ʟᴠʟ {bold_num(level)}/{bold_num(MAX_LEVEL)}"

    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<i>{UI_TAG}</i>\n"
        f"<code>{UI_LINE}</code>\n"
        f"<blockquote>"
        f"⚡ <b>ᴍᴏᴅᴇ</b>     ▸  {format_mode_label(mode)}\n"
        f"📊 <b>ᴘᴇʀɪᴏᴅ</b>   ▸  <code>{next_period}</code>\n"
        f"🧠 <b>ᴇɴɢɪɴᴇ</b>   ▸  {engine_tag}"
        f"</blockquote>\n"
        f"<blockquote>"
        f"🎯 <b>ꜱɪɢɴᴀʟ</b>   ▸  {side_icon} <b>{side_styled}</b>  ┃  🔢 <b>[ {bold_num(digit)} ]</b>\n"
        f"📈 <b>ᴘᴏᴡᴇʀ</b>    ▸  <code>{bar}</code> <b>{bold_num(confidence)}%</b>\n"
        f"🔮 <b>ꜱᴛᴀɢᴇ</b>    ▸  <code>{lvl_track}</code>  <b>{lvl_badge}</b>"
        f"</blockquote>\n"
        f"🛡️ <i>𝟱-ʟᴠʟ ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ • ʟᴏꜱꜱ ᴏɴ 𝟱/𝟱 ᴄʀᴏꜱꜱ ᴏɴʟʏ</i>\n"
        f"<code>{UI_LINE}</code>\n"
        f"👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )


def build_result_card(
    period: str,
    pred_side: str,
    pred_num: int,
    actual_num: int,
    level: int,
    is_win: bool,
    is_exact: bool,
    is_five_lvl_loss: bool = False,
) -> str:
    actual_side = "𝗕𝗜𝗚" if actual_num >= 5 else "𝗦𝗠𝗔𝗟𝗟"
    pred_styled = "𝗕𝗜𝗚" if pred_side == "BIG" else "𝗦𝗠𝗔𝗟𝗟"

    if is_exact:
        verdict = (
            f"👑 <b>𝗝𝗔𝗖𝗞𝗣𝗢𝗧 𝗘𝗫𝗔𝗖𝗧 𝗪𝗜𝗡!</b>  <i>(ʟᴠʟ {bold_num(level)}/{bold_num(MAX_LEVEL)})</i>\n"
            f"✨ <i>ᴡɪɴ +𝟭 ᴄᴏᴜɴᴛᴇᴅ  •  ʀᴇꜱᴇᴛ ➔ ʟᴠʟ 𝟭/𝟱</i>"
        )
    elif is_win:
        verdict = (
            f"🏆 <b>𝗪𝗜𝗡 𝗖𝗢𝗡𝗙𝗜𝗥𝗠𝗘𝗗</b>  <i>(ʟᴠʟ {bold_num(level)}/{bold_num(MAX_LEVEL)})</i>\n"
            f"✨ <i>ᴡɪɴ +𝟭 ᴄᴏᴜɴᴛᴇᴅ  •  ʀᴇꜱᴇᴛ ➔ ʟᴠʟ 𝟭/𝟱</i>"
        )
    elif is_five_lvl_loss:
        verdict = (
            f"💀 <b>𝟱-𝗟𝗘𝗩𝗘𝗟 𝗖𝗥𝗢𝗦𝗦 𝗟𝗢𝗦𝗦 (𝟱/𝟱)</b>\n"
            f"⚠️ <i>𝟱-ʟᴠʟ ᴄʀᴏꜱꜱ ➔ ʟᴏꜱꜱ +𝟭 ᴄᴏᴜɴᴛᴇᴅ • ʀᴇꜱᴇᴛ ➔ ʟᴠʟ 𝟭/𝟱</i>"
        )
    else:
        next_lvl = level + 1
        verdict = (
            f"🔄 <b>𝗦𝗧𝗘𝗣-𝗨𝗣 ➔ 𝗟𝗩𝗟 {bold_num(next_lvl)}/{bold_num(MAX_LEVEL)}</b>  <code>{level_tracker(next_lvl)}</code>\n"
            f"🛡️ <i>ʀᴇᴄᴏᴠᴇʀʏ ᴍᴏᴅᴇ • ɴᴏ ʟᴏꜱꜱ ᴄᴏᴜɴᴛᴇᴅ (ᴜɴᴛɪʟ 𝟱/𝟱 ᴄʀᴏꜱꜱ)</i>"
        )

    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<code>{UI_LINE}</code>\n"
        f"<blockquote>"
        f"📊 <b>ᴘᴇʀɪᴏᴅ</b>  ▸  <code>{period}</code>\n"
        f"🎯 <b>ᴘʀᴇᴅ</b>    ▸  {pred_styled} <b>[{bold_num(pred_num)}]</b>\n"
        f"🎲 <b>ᴏᴘᴇɴ</b>    ▸  {actual_side} <b>[{bold_num(actual_num)}]</b>"
        f"</blockquote>\n"
        f"{verdict}\n"
        f"<code>{UI_LINE}</code>"
    )


def welcome_message(user_id: int) -> str:
    vip = get_vip_info(user_id)
    if is_admin(user_id):
        status_pill = "👑 <b>ᴀᴄᴄᴇꜱꜱ</b>   ▸  ᴏᴡɴᴇʀ ᴜɴʟɪᴍɪᴛᴇᴅ (/admin)"
    elif vip:
        status_pill = f"🟢 <b>ᴠɪᴘ ᴘᴀꜱꜱ</b> ▸  ᴀᴄᴛɪᴠᴇ ({format_remaining(vip['expires_at'])} ʟᴇꜰᴛ)"
    else:
        status_pill = "🔴 <b>ᴠɪᴘ ᴘᴀꜱꜱ</b> ▸  ɪɴᴀᴄᴛɪᴠᴇ (ᴛᴀᴘ 𝗩𝗜𝗣 𝗣𝗟𝗔𝗡𝗦)"

    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<i>{UI_TAG}</i>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        "⚡ <b>ᴍᴀʀᴋᴇᴛꜱ</b>  ▸  ᴡɪɴɢᴏ 𝟭 ᴍɪɴ &amp; 𝟯𝟬 ꜱᴇᴄ\n"
        "🧠 <b>ᴀɪ ᴄᴏʀᴇ</b>  ▸  𝟱-ᴇɴɢɪɴᴇ ᴘᴇɴᴛᴀ-ᴄᴀʟᴄ\n"
        "🔮 <b>ꜱʏꜱᴛᴇᴍ</b>   ▸  <code>◆◆◆◆◆</code> 𝟭/𝟱 ʟᴠʟ ꜱᴀꜰᴇ\n"
        "💀 <b>ʟᴏꜱꜱ</b>     ▸  𝟱-ʟᴠʟ ᴄʀᴏꜱꜱ ᴄᴏᴜɴᴛ ᴏɴʟʏ\n"
        f"{status_pill}"
        "</blockquote>\n"
        f"<code>{UI_LINE}</code>\n"
        "👇 <i>ʟᴀᴜɴᴄʜ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴏʀ ᴠɪᴇᴡ ᴠɪᴘ ᴘᴀꜱꜱᴇꜱ ʙᴇʟᴏᴡ:</i>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )


def subscription_plans_message(expired: bool = False) -> str:
    if expired:
        banner = (
            "⏳ <b>ᴠɪᴘ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴇxᴘɪʀᴇᴅ</b>\n"
            "🔒 <i>ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴀᴜᴛᴏ-ᴘᴀᴜꜱᴇᴅ • ʀᴇɴᴇᴡ ʙᴇʟᴏᴡ:</i>\n\n"
        )
    else:
        banner = (
            "💎 <b>ꜱ𝟰 ᴀᴘᴇx ʙʟᴀᴄᴋ ᴇᴅɪᴛɪᴏɴ ᴠɪᴘ ᴘᴀꜱꜱᴇꜱ</b>\n"
            "⚡ <i>ᴛᴀᴘ ᴀɴʏ ᴘʟᴀɴ ꜰᴏʀ ɪɴꜱᴛᴀɴᴛ ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ᴜᴘɪ ǫʀ:</i>\n\n"
        )

    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<code>{UI_LINE}</code>\n"
        f"{banner}"
        "<blockquote>"
        f"⚡ <b>𝟭 ʜᴏᴜʀ ᴛʀɪᴀʟ</b>    ▸  <b>₹{bold_num(39)}</b>\n"
        f"🔥 <b>𝟭 ᴅᴀʏ ᴘᴀꜱꜱ</b>      ▸  <b>₹{bold_num(99)}</b>\n"
        f"💎 <b>𝟳 ᴅᴀʏꜱ ᴠɪᴘ</b>      ▸  <b>₹{bold_num(499)}</b>\n"
        f"👑 <b>𝟯𝟬 ᴅᴀʏꜱ ʙᴏꜱꜱ</b>    ▸  <b>₹{bold_num(999)}</b>"
        "</blockquote>\n"
        "<blockquote>"
        "✨ <b>ɪɴꜱᴛᴀɴᴛ 𝟯-ꜱᴛᴇᴘ ᴀᴄᴛɪᴠᴀᴛɪᴏɴ:</b>\n"
        "▸ <b>1.</b> ꜱᴇʟᴇᴄᴛ ᴘʟᴀɴ ➔ ꜱᴄᴀɴ ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ǫʀ\n"
        "▸ <b>2.</b> ꜱᴇɴᴅ <b>𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ</b>\n"
        "▸ <b>3.</b> ᴀᴘᴘʀᴏᴠᴇ ➔ <b>𝟱-ʟᴠʟ ꜱɪɢɴᴀʟꜱ ᴀᴜᴛᴏ-ꜱᴛᴀʀᴛ!</b>"
        "</blockquote>\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )


def qr_checkout_caption(plan_key: str, upi_id: str) -> str:
    p = PLANS[plan_key]
    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<code>{UI_LINE}</code>\n"
        f"💳 <b>ᴠɪᴘ ᴜᴘɪ ɢᴀᴛᴇᴡᴀʏ — {p['badge']}</b>\n\n"
        "<blockquote>"
        f"📦 <b>ᴘʟᴀɴ</b>     ▸  {p['title']} ({p['duration_text']})\n"
        f"💰 <b>ᴀᴍᴏᴜɴᴛ</b>   ▸  <b>₹{bold_num(p['price'])}</b> <i>(ʟᴏᴄᴋᴇᴅ)</i>\n"
        f"🏦 <b>ᴜᴘɪ ɪᴅ</b>   ▸  <code>{html.escape(upi_id)}</code>"
        "</blockquote>\n"
        "📌 <b>ʜᴏᴡ ᴛᴏ ᴀᴄᴛɪᴠᴀᴛᴇ:</b>\n"
        "▸ ꜱᴄᴀɴ ǫʀ ɪɴ <b>ꜰᴀᴍᴘᴀʏ / ᴘʜᴏɴᴇᴘᴇ / ɢᴘᴀʏ / ᴘᴀʏᴛᴍ</b>\n"
        "▸ ᴘᴀʏ ᴋᴀʀᴋᴇ <b>𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ</b> ᴅɪʀᴇᴄᴛ ꜱᴇɴᴅ ᴋᴀʀᴇɪɴ\n"
        "▸ ᴀᴘᴘʀᴏᴠᴀʟ ᴍɪʟᴛᴇ ʜɪ <b>𝟱-ʟᴠʟ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴏɴ!</b>\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )


def help_message() -> str:
    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<i>{UI_TAG}</i>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        "🧠 <b>𝟱-ʟᴇᴠᴇʟ ᴘᴇɴᴛᴀ-ᴄᴀʟᴄ ᴀʀᴄʜɪᴛᴇᴄᴛᴜʀᴇ:</b>\n"
        "• <b>ʟᴠʟ 𝟭:</b> ᴍᴀʀᴋᴏᴠ-ᴄʜᴏᴘ &amp; ᴇɴᴛʀᴏᴘʏ ᴍᴀᴛʀɪx\n"
        "• <b>ʟᴠʟ 𝟮:</b> ꜰɪʙᴏɴᴀᴄᴄɪ-ʟᴀɢ ᴍᴏᴅ-𝟭𝟬 ᴏꜱᴄɪʟʟᴀᴛᴏʀ\n"
        "• <b>ʟᴠʟ 𝟯:</b> ᴢ-ꜱᴄᴏʀᴇ &amp; ʙᴀʏᴇꜱɪᴀɴ ʀᴇᴠᴇʀꜱɪᴏɴ\n"
        "• <b>ʟᴠʟ 𝟰:</b> ᴋᴀʟᴍᴀɴ ᴠᴇʟᴏᴄɪᴛʏ + ɢᴏʟᴅᴇɴ ʜᴀʀᴍᴏɴɪᴄ\n"
        "• <b>ʟᴠʟ 𝟱:</b> ᴀᴘᴇx ᴍᴇᴛᴀ-ᴄᴏɴꜱᴇɴꜱᴜꜱ (ʙᴏꜱꜱ)"
        "</blockquote>\n"
        "<blockquote>"
        "🛡️ <b>𝟱-ʟᴇᴠᴇʟ ᴄʀᴏꜱꜱ ʟᴏꜱꜱ ʀᴜʟᴇ:</b>\n"
        "• ʟᴠʟ 𝟭–𝟰 ᴍɪꜱꜱ ➔ <b>ꜱᴛᴇᴘ-ᴜᴘ ʀᴇᴄᴏᴠᴇʀʏ (𝟬 ʟᴏꜱꜱ)</b>\n"
        "• ʟᴠʟ 𝟱 ᴄʀᴏꜱꜱ ➔ <b>+𝟭 ʟᴏꜱꜱ ᴄᴏᴜɴᴛᴇᴅ &amp; ʀᴇꜱᴇᴛ</b>\n"
        "• ᴡɪɴ ᴏɴ ᴀɴʏ ʟᴠʟ (𝟭–𝟱) ➔ <b>+𝟭 ᴡɪɴ &amp; ʀᴇꜱᴇᴛ</b>"
        "</blockquote>\n"
        "⌨️ <b>ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        "▸ /start • /plans • /myplan • /mode • /stats • /stop\n"
        f"▸ ꜱᴜᴘᴘᴏʀᴛ: @{OWNER_USERNAME}\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )


def admin_panel_message() -> str:
    total_u, pend_c, live_c, exp_c, upi = get_panel_counts()
    return (
        f"<b>{UI_BRAND}</b>\n"
        f"<i>✦ 𝗢𝗪𝗡𝗘𝗥 𝗖𝗢𝗠𝗠𝗔𝗡𝗗 𝗖𝗘𝗡𝗧𝗘𝗥 ✦</i>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        f"👥 <b>ᴜꜱᴇʀꜱ</b>    ▸  <b>{bold_num(total_u)}</b> ᴛᴏᴛᴀʟ\n"
        f"⏳ <b>ᴘᴇɴᴅɪɴɢ</b>  ▸  <b>{bold_num(pend_c)}</b> ᴜᴛʀ ǫᴜᴇᴜᴇ\n"
        f"🟢 <b>ʟɪᴠᴇ ᴠɪᴘ</b> ▸  <b>{bold_num(live_c)}</b>  ┃  🔴 <b>ᴇxᴘ:</b> <b>{bold_num(exp_c)}</b>\n"
        f"🏦 <b>ᴜᴘɪ ɪᴅ</b>   ▸  <code>{html.escape(upi)}</code>\n"
        f"🔐 <b>ᴏᴡɴᴇʀ</b>    ▸  <code>{OWNER_ID}</code>"
        "</blockquote>\n"
        "<blockquote>"
        "⌨️ <b>ǫᴜɪᴄᴋ ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        "▸ /customsub <code>USER_ID 2h</code>\n"
        "▸ /removevip <code>USER_ID</code>\n"
        "▸ /setupi <code>8839433436@fam</code>\n"
        "▸ /apicheck <i>(𝟭ᴍ + 𝟯𝟬ꜱ ᴅɪᴀɢɴᴏꜱᴛɪᴄ)</i>"
        "</blockquote>\n"
        f"<code>{UI_LINE}</code>\n"
        "👇 <i>ꜱᴇʟᴇᴄᴛ ᴀ ᴄᴏɴᴛʀᴏʟ ᴍᴏᴅᴜʟᴇ:</i>"
    )


# =============================================================================
# SLEEK MODERN INLINE KEYBOARDS
# =============================================================================
def welcome_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⚡ 𝗦𝗧𝗔𝗥𝗧 𝗦𝗜𝗚𝗡𝗔𝗟𝗦", callback_data="apex:start"),
        types.InlineKeyboardButton("💎 𝗩𝗜𝗣 𝗣𝗟𝗔𝗡𝗦", callback_data="apex:plans"),
    )
    kb.add(
        types.InlineKeyboardButton("📊 𝗔𝗡𝗔𝗟𝗬𝗧𝗜𝗖𝗦", callback_data="apex:stats"),
        types.InlineKeyboardButton("📘 𝗚𝗨𝗜𝗗𝗘", callback_data="apex:help"),
    )
    return kb


def plans_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⚡ 𝟭 ʜᴏᴜʀ • ₹𝟯𝟵", callback_data="plan:1h"),
        types.InlineKeyboardButton("🔥 𝟭 ᴅᴀʏ • ₹𝟵𝟵", callback_data="plan:1d"),
    )
    kb.add(
        types.InlineKeyboardButton("💎 𝟳 ᴅᴀʏꜱ • ₹𝟰𝟵𝟵", callback_data="plan:7d"),
        types.InlineKeyboardButton("👑 𝟯𝟬 ᴅᴀʏꜱ • ₹𝟵𝟵𝟵", callback_data="plan:30d"),
    )
    kb.add(
        types.InlineKeyboardButton("📘 𝗚𝗨𝗜𝗗𝗘", callback_data="apex:help"),
        types.InlineKeyboardButton("🏠 𝗛𝗢𝗠𝗘", callback_data="apex:menu"),
    )
    return kb


def checkout_keyboard(plan_key: str):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton("🧾 𝗦𝗨𝗕𝗠𝗜𝗧 𝟭𝟮-𝗗𝗜𝗚𝗜𝗧 𝗨𝗧𝗥", callback_data=f"utr:{plan_key}"))
    kb.add(
        types.InlineKeyboardButton("💬 𝗢𝗪𝗡𝗘𝗥 𝗦𝗨𝗣𝗣𝗢𝗥𝗧", url=f"https://t.me/{OWNER_USERNAME}"),
        types.InlineKeyboardButton("⬅️ 𝗖𝗛𝗔𝗡𝗚𝗘 𝗣𝗟𝗔𝗡", callback_data="apex:plans"),
    )
    return kb


def active_keyboard(mode: str):
    alt_mode = "30S" if mode == "1M" else "1M"
    alt_label = "⚡ 𝟯𝟬 ꜱᴇᴄ" if alt_mode == "30S" else "⚡ 𝟭 ᴍɪɴ"
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⏹️ 𝗣𝗔𝗨𝗦𝗘", callback_data="apex:stop"),
        types.InlineKeyboardButton(f"🔄 {alt_label}", callback_data=f"apex:mode:{alt_mode}"),
    )
    kb.add(
        types.InlineKeyboardButton("📊 𝗔𝗡𝗔𝗟𝗬𝗧𝗜𝗖𝗦", callback_data="apex:stats"),
        types.InlineKeyboardButton("💎 𝗠𝗬 𝗣𝗔𝗦𝗦", callback_data="apex:myplan"),
    )
    return kb


def help_keyboard(is_active: bool):
    kb = types.InlineKeyboardMarkup(row_width=2)
    if is_active:
        kb.add(
            types.InlineKeyboardButton("⏹️ 𝗣𝗔𝗨𝗦𝗘", callback_data="apex:stop"),
            types.InlineKeyboardButton("📊 𝗔𝗡𝗔𝗟𝗬𝗧𝗜𝗖𝗦", callback_data="apex:stats"),
        )
    else:
        kb.add(
            types.InlineKeyboardButton("⚡ 𝗦𝗧𝗔𝗥𝗧 𝗦𝗜𝗚𝗡𝗔𝗟𝗦", callback_data="apex:start"),
            types.InlineKeyboardButton("🏠 𝗛𝗢𝗠𝗘", callback_data="apex:menu"),
        )
    return kb


def admin_panel_keyboard():
    _, pend_c, live_c, exp_c, _ = get_panel_counts()
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton(f"⏳ 𝗣𝗘𝗡𝗗𝗜𝗡𝗚 ({pend_c})", callback_data="adm:pending"),
        types.InlineKeyboardButton(f"🟢 𝗟𝗜𝗩𝗘 ({live_c})", callback_data="adm:live"),
    )
    kb.add(
        types.InlineKeyboardButton(f"🔴 𝗘𝗫𝗣𝗜𝗥𝗬 ({exp_c})", callback_data="adm:expired"),
        types.InlineKeyboardButton("✨ 𝗖𝗨𝗦𝗧𝗢𝗠 𝗦𝗨𝗕", callback_data="adm:custom"),
    )
    kb.add(
        types.InlineKeyboardButton("🏦 𝗨𝗣𝗜 𝗜𝗗", callback_data="adm:upi"),
        types.InlineKeyboardButton("🔄 𝗥𝗘𝗙𝗥𝗘𝗦𝗛", callback_data="adm:panel"),
    )
    kb.add(types.InlineKeyboardButton("🚀 𝗟𝗔𝗨𝗡𝗖𝗛 𝗠𝗬 𝗦𝗜𝗚𝗡𝗔𝗟𝗦", callback_data="apex:start"))
    return kb


def custom_duration_keyboard(target_uid: int):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⏱️ 𝟯𝟬 ᴍɪɴ", callback_data=f"adm:capply:{target_uid}:30m"),
        types.InlineKeyboardButton("⚡ 𝟭 ʜᴏᴜʀ", callback_data=f"adm:capply:{target_uid}:1h"),
    )
    kb.add(
        types.InlineKeyboardButton("⚡ 𝟲 ʜᴏᴜʀꜱ", callback_data=f"adm:capply:{target_uid}:6h"),
        types.InlineKeyboardButton("🔥 𝟭 ᴅᴀʏ", callback_data=f"adm:capply:{target_uid}:1d"),
    )
    kb.add(
        types.InlineKeyboardButton("💎 𝟳 ᴅᴀʏꜱ", callback_data=f"adm:capply:{target_uid}:7d"),
        types.InlineKeyboardButton("👑 𝟯𝟬 ᴅᴀʏꜱ", callback_data=f"adm:capply:{target_uid}:30d"),
    )
    kb.add(types.InlineKeyboardButton("⬅️ 𝗕𝗔𝗖𝗞 𝗧𝗢 𝗔𝗗𝗠𝗜𝗡", callback_data="adm:panel"))
    return kb


# =============================================================================
# S4 APEX PENTA-CALC ENGINE (5 INDEPENDENT FULL-POWER ENGINES + LIVE WEIGHTING)
# =============================================================================
def _flip(side: str) -> str:
    return "SMALL" if side == "BIG" else "BIG"


ENGINE_LABELS = {
    1: "ᴠ𝟭 • ᴍᴀʀᴋᴏᴠ-ᴇɴᴛʀᴏᴘʏ",
    2: "ᴠ𝟮 • ꜰɪʙ-ᴍᴏᴅ ᴏꜱᴄɪʟʟᴀᴛᴏʀ",
    3: "ᴠ𝟯 • ᴢ-ꜱᴄᴏʀᴇ ʙᴀʏᴇꜱɪᴀɴ",
    4: "ᴠ𝟰 • ᴋᴀʟᴍᴀɴ-ʜᴀʀᴍᴏɴɪᴄ",
    5: "ᴠ𝟱 • ᴀᴘᴇx ᴍᴇᴛᴀ-ʙᴏꜱꜱ",
}


class S4ApexPentaEngine:
    """
    5-Level Ultra Mathematical Engine:
    - LVL 1: 2nd-Order Markov Transition Matrix + Shannon Entropy + Block Cadence
    - LVL 2: 6-Lag Fibonacci Digit Differential + Period-Delta Mod-10 Oscillator
    - LVL 3: Dual-Window (8/15) Z-Score Imbalance + Bayesian Beta Mean-Reversion
    - LVL 4: 2-State Kalman Position/Velocity/Accel + Dual Golden-Ratio Harmonic
    - LVL 5: Adaptive Meta-Consensus combining LVL 1–4 + Spectral EMA weighted by live accuracy
    """

    def __init__(self):
        self.scores = {1: 0.55, 2: 0.55, 3: 0.55, 4: 0.55, "ema": 0.55}
        self.last_sub_preds = {}

    def _kalman_project(self, nums):
        length = min(14, len(nums))
        x_est, p_err, vel, acc = 4.5, 4.2, 0.0, 0.0
        for i in range(length - 1, -1, -1):
            x_pred = x_est + (vel * 0.36) + (acc * 0.10)
            p_pred = p_err + 0.62
            k_gain = p_pred / (p_pred + 1.95)
            innov = nums[i] - x_pred
            prev_vel = vel
            x_est = x_pred + k_gain * innov
            vel = (vel * 0.55) + (innov * 0.45)
            acc = (acc * 0.50) + ((vel - prev_vel) * 0.50)
            p_err = (1.0 - k_gain) * p_pred
        return x_est + (vel * 0.34) + (acc * 0.08)

    def _shannon_entropy(self, sides) -> float:
        n = len(sides)
        if n == 0:
            return 1.0
        p_big = sum(1 for s in sides if s == "BIG") / n
        p_sml = 1.0 - p_big
        ent = 0.0
        for p in (p_big, p_sml):
            if p > 0:
                ent -= p * math.log2(p)
        return ent

    def _calc_level_1(self, nums, next_period: str):
        sides = ["BIG" if n >= 5 else "SMALL" for n in nums]
        chrono = list(reversed(sides))

        trans2 = {}
        for i in range(len(chrono) - 2):
            key = (chrono[i], chrono[i + 1])
            nxt = chrono[i + 2]
            if key not in trans2:
                trans2[key] = {"BIG": 0.0, "SMALL": 0.0}
            rec_w = 1.0 + (i / max(1, len(chrono)))
            trans2[key][nxt] += rec_w

        cur_key = (chrono[-2], chrono[-1]) if len(chrono) >= 2 else (chrono[-1], chrono[-1])
        m_counts = trans2.get(cur_key, {"BIG": 0.0, "SMALL": 0.0})
        m_diff = m_counts["BIG"] - m_counts["SMALL"]

        flips = sum(1 for i in range(min(6, len(sides) - 1)) if sides[i] != sides[i + 1])
        entropy = self._shannon_entropy(sides[:8])

        score = 0.0
        if abs(m_diff) > 0.25:
            score += 1.45 if m_diff > 0 else -1.45

        s0 = sides[0]
        s1 = sides[1] if len(sides) > 1 else s0
        s2 = sides[2] if len(sides) > 2 else s1

        if flips >= 4:
            score += 1.35 if _flip(s0) == "BIG" else -1.35
        elif s0 == s1 and s1 != s2:
            score += 1.15 if _flip(s0) == "BIG" else -1.15
        elif len(sides) >= 4 and all(x == s0 for x in sides[:4]):
            score += 1.25 if _flip(s0) == "BIG" else -1.25
        else:
            target = s0 if entropy < 0.82 else _flip(s0)
            score += 0.90 if target == "BIG" else -0.90

        side = "BIG" if score >= 0 else "SMALL"
        strength = min(1.0, abs(score) / 2.8)
        return side, strength

    def _calc_level_2(self, nums, next_period: str):
        fib_w = [8, 5, 3, 2, 1, 1]
        weighted_sum = 0
        delta_sum = 0
        for idx, w in enumerate(fib_w):
            if idx < len(nums):
                weighted_sum += nums[idx] * w
                if idx + 1 < len(nums):
                    delta_sum += (nums[idx] - nums[idx + 1]) * w

        p_tail2 = int(next_period[-2:]) if next_period[-2:].isdigit() else 0
        p_tail3 = int(next_period[-3:]) if next_period[-3:].isdigit() else 0

        osc_mod = (weighted_sum + abs(delta_sum) + p_tail2) % 10
        centered_fib = (weighted_sum / sum(fib_w[:min(len(fib_w), len(nums))])) - 4.5
        phase_bias = math.sin((p_tail3 * 0.4712) + (nums[0] * 0.6283)) * 1.15

        composite = ((osc_mod - 4.5) * 0.55) + (centered_fib * 0.45) + phase_bias
        side = "BIG" if composite >= 0 else "SMALL"

        prev_l2 = self.last_sub_preds.get(2)
        if prev_l2 and side == prev_l2 and abs(composite) < 0.35:
            side = _flip(side)

        strength = min(1.0, abs(composite) / 2.6)
        return side, strength

    def _calc_level_3(self, nums, next_period: str):
        sides = ["BIG" if n >= 5 else "SMALL" for n in nums]

        w8 = sides[:8]
        w16 = sides[:min(16, len(sides))]

        b8 = sum(1 for s in w8 if s == "BIG")
        z8 = (b8 - (len(w8) * 0.5)) / max(0.5, math.sqrt(len(w8) * 0.25))

        b16 = sum(1 for s in w16 if s == "BIG")
        z16 = (b16 - (len(w16) * 0.5)) / max(0.5, math.sqrt(len(w16) * 0.25))

        post_big = (2.0 + b8) / (4.0 + len(w8))
        bayes_rev = (0.5 - post_big) * 4.0

        num_dev = (4.5 - (sum(nums[:8]) / max(1, len(nums[:8])))) * 0.45

        pressure = (-z8 * 0.95) + (-z16 * 0.55) + bayes_rev + num_dev

        if abs(pressure) < 0.18:
            lag3 = sides[2] if len(sides) > 2 else sides[0]
            side = _flip(lag3)
            strength = 0.55
        else:
            side = "BIG" if pressure > 0 else "SMALL"
            strength = min(1.0, abs(pressure) / 2.5)
        return side, strength

    def _calc_level_4(self, nums, next_period: str):
        k_val = self._kalman_project(nums)
        p_num = int(next_period[-3:]) if next_period[-3:].isdigit() else 1

        phi = 1.61803398875
        h1 = math.sin((p_num * (1.0 / phi)) + (nums[0] * 0.314159)) * 0.85
        h2 = math.cos((p_num * 0.381966) - ((nums[1] if len(nums) > 1 else nums[0]) * 0.523598)) * 0.45

        mom = ((nums[0] - (nums[2] if len(nums) > 2 else 4.5)) * 0.12)
        combined = (k_val - 4.5) + h1 + h2 + mom

        side = "BIG" if combined >= 0 else "SMALL"
        strength = min(1.0, abs(combined) / 2.4)
        return side, strength

    def _calc_spectral_ema(self, nums, next_period: str):
        chrono = list(reversed(nums[:min(16, len(nums))]))
        ema_fast = chrono[0]
        ema_slow = chrono[0]
        for x in chrono[1:]:
            ema_fast = (0.42 * x) + (0.58 * ema_fast)
            ema_slow = (0.18 * x) + (0.82 * ema_slow)

        spread = ema_fast - ema_slow
        parity_shift = ((sum(nums[:5]) % 2) * 2 - 1) * 0.30
        signal_val = (ema_fast - 4.5) + (spread * 0.65) + parity_shift
        side = "BIG" if signal_val >= 0 else "SMALL"
        strength = min(1.0, abs(signal_val) / 2.2)
        return side, strength

    def _calc_level_5(self, sub_results):
        big_votes = 0.0
        sml_votes = 0.0
        for key, (sd, st) in sub_results.items():
            acc_w = (self.scores.get(key, 0.55) ** 2) * (0.70 + 0.60 * st)
            if sd == "BIG":
                big_votes += acc_w
            else:
                sml_votes += acc_w

        total = max(1e-6, big_votes + sml_votes)
        side = "BIG" if big_votes >= sml_votes else "SMALL"
        margin = abs(big_votes - sml_votes) / total
        return side, min(1.0, 0.45 + margin * 0.9)

    def update_weights(self, actual_num: int):
        actual_side = "BIG" if actual_num >= 5 else "SMALL"
        if not self.last_sub_preds:
            return
        for k, pred_side in self.last_sub_preds.items():
            hit = 1.0 if pred_side == actual_side else 0.0
            prev = self.scores.get(k, 0.55)
            self.scores[k] = max(0.20, min(0.95, (prev * 0.76) + (hit * 0.24)))

    def _pick_exact_digit(self, nums, next_period: str, chosen_side: str, level: int) -> int:
        zone = [5, 6, 7, 8, 9] if chosen_side == "BIG" else [0, 1, 2, 3, 4]
        recent = list(nums[:min(16, len(nums))])
        k_next = self._kalman_project(nums)
        p_tail = int(next_period[-3:]) if next_period[-3:].isdigit() else 0

        follow_counts = {d: 0 for d in zone}
        for i in range(1, len(recent)):
            if recent[i] == recent[0] and recent[i - 1] in follow_counts:
                follow_counts[recent[i - 1]] += 1

        best_digit = zone[0]
        best_score = -1e9
        for d in zone:
            gap = recent.index(d) if d in recent else (len(recent) + 3)
            if recent and d == recent[0]:
                gap -= 7
            k_prox = 1.0 / (1.0 + abs(d - k_next))
            trans_bonus = follow_counts[d] * 1.15
            harmonic = math.cos((d * 1.61803) + (p_tail * 0.41) + (level * 0.77)) * 0.30
            sc = (gap * 0.52) + (k_prox * 2.15) + trans_bonus + harmonic
            if sc > best_score:
                best_score = sc
                best_digit = d
        return best_digit

    def predict_all_levels(self, nums, next_period: str):
        s1, st1 = self._calc_level_1(nums, next_period)
        s2, st2 = self._calc_level_2(nums, next_period)
        s3, st3 = self._calc_level_3(nums, next_period)
        s4, st4 = self._calc_level_4(nums, next_period)
        se, ste = self._calc_spectral_ema(nums, next_period)

        sub_results = {
            1: (s1, st1),
            2: (s2, st2),
            3: (s3, st3),
            4: (s4, st4),
            "ema": (se, ste),
        }
        s5, st5 = self._calc_level_5(sub_results)

        self.last_sub_preds = {1: s1, 2: s2, 3: s3, 4: s4, "ema": se}

        level_raw = {
            1: (s1, st1),
            2: (s2, st2),
            3: (s3, st3),
            4: (s4, st4),
            5: (s5, st5),
        }

        all_sides = [s1, s2, s3, s4, se]
        outputs = {}
        for lvl, (sd, st) in level_raw.items():
            agree_ratio = sum(1 for x in all_sides if x == sd) / len(all_sides)
            conf = int(round(76 + (st * 12) + (agree_ratio * 9)))
            conf = max(78, min(97, conf))
            digit = self._pick_exact_digit(nums, next_period, sd, lvl)
            outputs[lvl] = (sd, digit, conf, ENGINE_LABELS[lvl])
        return outputs

    def predict(self, nums, next_period: str, current_level: int = 1):
        lvl = max(1, min(MAX_LEVEL, int(current_level or 1)))
        all_lvls = self.predict_all_levels(nums, next_period)
        return all_lvls[lvl]


# =============================================================================
# 5-LEVEL CROSS LOSS SETTLEMENT HELPER (ONLY LEVEL 5 CROSS COUNTS AS LOSS)
# =============================================================================
def settle_round_outcome(sess: dict, is_win: bool, is_exact: bool):
    """
    Updates session metrics under strict 5-Level Cross Loss policy:
    - Win on any level (1..5): wins += 1, streak += 1, level resets to 1.
    - Miss on levels 1..4: NO loss counted, streak preserved, level steps up (+1).
    - Miss on level 5 (5-level cross): losses += 1, streak = 0, level resets to 1.
    Returns (is_five_lvl_loss: bool, new_level: int).
    """
    cur_lvl = max(1, min(MAX_LEVEL, int(sess.get("level", 1))))
    if is_exact:
        sess["exact"] = sess.get("exact", 0) + 1

    if is_win:
        sess["wins"] = sess.get("wins", 0) + 1
        sess["streak"] = sess.get("streak", 0) + 1
        if sess["streak"] > sess.get("best_streak", 0):
            sess["best_streak"] = sess["streak"]
        sess["level"] = 1
        return False, 1

    # Missed this period: check if 5-level limit was crossed
    if cur_lvl >= MAX_LEVEL:
        sess["losses"] = sess.get("losses", 0) + 1
        sess["streak"] = 0
        sess["level"] = 1
        return True, 1

    # Level 1..4 miss -> Step-Up Recovery ONLY (zero loss counted)
    new_lvl = cur_lvl + 1
    sess["level"] = new_lvl
    return False, new_lvl


# =============================================================================
# LIVE FEED, AUTO-PREDICTION SESSIONS & AUTO-EXPIRY WATCHER
# =============================================================================
STATE_LOCK = threading.Lock()
SUBSCRIBERS = {}
USER_INPUT = {}
ENGINES = {"1M": S4ApexPentaEngine(), "30S": S4ApexPentaEngine()}
LATEST_FEED = {"1M": None, "30S": None}
LAST_API_ERROR = {"1M": "None", "30S": "None"}


def _parse_history_payload(data: dict):
    if not isinstance(data, dict):
        return None
    d = data.get("data")
    items = []
    if isinstance(d, dict):
        items = d.get("list") or d.get("records") or []
    elif isinstance(d, list):
        items = d
    if not items:
        items = data.get("list") or []
    if len(items) < 10:
        return None
    top_issue = str(items[0].get("issueNumber") or items[0].get("period") or "")
    if not top_issue.isdigit():
        return None
    nums = [int(x.get("number", x.get("openNum", 0))) for x in items[:20]]
    next_issue = str(int(top_issue) + 1)
    return {"issue": top_issue, "next_issue": next_issue, "nums": nums}


def fetch_wingo_history(mode: str):
    last_err = None
    urls = list(APIS.get(mode, []))
    if CUSTOM_RELAY_URL:
        urls.insert(0, CUSTOM_RELAY_URL)

    type_id = 1 if mode == "1M" else 30

    for _attempt in range(2):
        for base_url in urls:
            ts = int(time.time() * 1000)
            for method in ("GET", "POST"):
                try:
                    if method == "GET":
                        target = f"{base_url}{'&' if '?' in base_url else '?'}ts={ts}&mode={mode}"
                        resp = HTTP_SESSION.get(target, timeout=8, headers=BROWSER_HEADERS)
                    else:
                        payload = {
                            "pageSize": 20,
                            "pageNo": 1,
                            "typeId": type_id,
                            "language": 0,
                            "random": secrets.token_hex(16),
                            "timestamp": int(time.time()),
                        }
                        resp = HTTP_SESSION.post(base_url, json=payload, timeout=8, headers=BROWSER_HEADERS)

                    if resp.status_code != 200:
                        last_err = f"{method} HTTP {resp.status_code} ({base_url})"
                        continue
                    parsed = _parse_history_payload(resp.json())
                    if parsed:
                        LAST_API_ERROR[mode] = "OK"
                        return parsed
                    last_err = f"{method} Empty/Blocked JSON ({base_url})"
                except Exception as exc:
                    last_err = f"{method} {type(exc).__name__}: {exc}"

            if "ar-lottery" in base_url:
                try:
                    encoded = urllib.parse.quote(f"{base_url}?ts={ts}", safe="")
                    relay = f"https://api.allorigins.win/raw?url={encoded}"
                    resp = HTTP_SESSION.get(relay, timeout=10, headers={"User-Agent": BROWSER_HEADERS["User-Agent"]})
                    if resp.status_code == 200:
                        parsed = _parse_history_payload(resp.json())
                        if parsed:
                            LAST_API_ERROR[mode] = "OK (Edge Relay)"
                            return parsed
                    last_err = f"Relay HTTP {resp.status_code}"
                except Exception as exc:
                    last_err = f"Relay {type(exc).__name__}: {exc}"

        time.sleep(0.5)

    if last_err:
        LAST_API_ERROR[mode] = last_err
        log.warning("All WinGo endpoints failed (%s): %s", mode, last_err)
    return None


def activate_chat(chat_id: int, user_id: int, mode: str = "1M"):
    if not has_access(user_id):
        bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
        return

    update_vip_prefs(user_id, auto_on=True, mode=mode, chat_id=chat_id)

    try:
        feed = fetch_wingo_history(mode)
    except Exception as e:
        log.warning("Initial API fetch error: %s", e)
        feed = None

    if not feed:
        with STATE_LOCK:
            existing = SUBSCRIBERS.get(chat_id, {})
            SUBSCRIBERS[chat_id] = {
                "active": True,
                "user_id": user_id,
                "mode": mode,
                "level": existing.get("level", 1),
                "last_issue": None,
                "pred_period": None,
                "pred_side": None,
                "pred_digit": None,
                "wins": existing.get("wins", 0),
                "losses": existing.get("losses", 0),
                "exact": existing.get("exact", 0),
                "streak": existing.get("streak", 0),
                "best_streak": existing.get("best_streak", 0),
            }
        bot.send_message(
            chat_id,
            "⏳ <b>ꜱʏɴᴄɪɴɢ ʟɪᴠᴇ ᴡɪɴɢᴏ ꜱᴇʀᴠᴇʀ...</b>\n<i>ᴘᴇɴᴛᴀ-ᴄᴀʟᴄ ꜱɪɢɴᴀʟ ᴡɪʟʟ ᴀʀʀɪᴠᴇ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ɪɴ ᴀ ꜰᴇᴡ ꜱᴇᴄᴏɴᴅꜱ!</i>",
            reply_markup=active_keyboard(mode),
        )
        return

    with STATE_LOCK:
        LATEST_FEED[mode] = feed
        existing = SUBSCRIBERS.get(chat_id, {})
        start_lvl = existing.get("level", 1)
        if start_lvl < 1 or start_lvl > MAX_LEVEL:
            start_lvl = 1
        engine = ENGINES[mode]
        side, digit, conf, eng_tag = engine.predict(feed["nums"], feed["next_issue"], current_level=start_lvl)

        SUBSCRIBERS[chat_id] = {
            "active": True,
            "user_id": user_id,
            "mode": mode,
            "level": start_lvl,
            "last_issue": feed["issue"],
            "pred_period": feed["next_issue"],
            "pred_side": side,
            "pred_digit": digit,
            "wins": existing.get("wins", 0),
            "losses": existing.get("losses", 0),
            "exact": existing.get("exact", 0),
            "streak": existing.get("streak", 0),
            "best_streak": existing.get("best_streak", 0),
        }

    card = build_prediction_card(mode, feed["next_issue"], side, digit, start_lvl, conf, eng_tag)
    bot.send_message(chat_id, card, reply_markup=active_keyboard(mode))


def restore_active_vips_on_boot():
    now = time.time()
    to_resume = []
    with DB_LOCK:
        for uid_str, info in DB["vips"].items():
            if float(info.get("expires_at", 0)) > now and info.get("auto_on", True):
                uid = int(uid_str)
                cid = int(info.get("chat_id", uid))
                mode = info.get("mode", "1M")
                to_resume.append((cid, uid, mode))

    for cid, uid, mode in to_resume:
        with STATE_LOCK:
            SUBSCRIBERS[cid] = {
                "active": True,
                "user_id": uid,
                "mode": mode,
                "level": 1,
                "last_issue": None,
                "pred_period": None,
                "pred_side": None,
                "pred_digit": None,
                "wins": 0,
                "losses": 0,
                "exact": 0,
                "streak": 0,
                "best_streak": 0,
            }
    if to_resume:
        log.info("Auto-resumed %d active VIP sessions.", len(to_resume))


def check_and_notify_expirations():
    now = time.time()
    newly_expired = []

    with DB_LOCK:
        changed = False
        for uid_str, info in DB["vips"].items():
            exp = float(info.get("expires_at", 0))
            if exp <= now and not info.get("expired_notified", False):
                info["expired_notified"] = True
                info["auto_on"] = False
                changed = True
                uid = int(uid_str)
                cid = int(info.get("chat_id", uid))
                if not is_admin(uid):
                    newly_expired.append((cid, uid))
        if changed:
            save_db_unlocked()

    with STATE_LOCK:
        for cid, sess in SUBSCRIBERS.items():
            uid = sess.get("user_id", cid)
            if sess.get("active") and not has_access(uid):
                sess["active"] = False
                if (cid, uid) not in newly_expired:
                    newly_expired.append((cid, uid))

    for cid, _ in newly_expired:
        try:
            bot.send_message(
                cid,
                subscription_plans_message(expired=True),
                reply_markup=plans_keyboard(),
            )
        except Exception as e:
            log.warning("Could not notify expired user %s: %s", cid, e)


def background_watcher():
    log.info("S4 APEX Ultra Pro 5-Level Watcher started (Loss on 5-Level Cross ONLY).")
    while True:
        try:
            check_and_notify_expirations()

            with STATE_LOCK:
                needed_modes = {
                    s["mode"] for s in SUBSCRIBERS.values() if s.get("active")
                }

            for mode in needed_modes:
                try:
                    feed = fetch_wingo_history(mode)
                except Exception as e:
                    log.warning("API fetch error (%s): %s", mode, e)
                    continue

                if not feed:
                    continue

                prev_feed = LATEST_FEED.get(mode)
                if prev_feed is not None and feed["issue"] == prev_feed["issue"]:
                    continue

                LATEST_FEED[mode] = feed
                actual_num = feed["nums"][0]
                actual_size = "BIG" if actual_num >= 5 else "SMALL"

                with STATE_LOCK:
                    engine = ENGINES[mode]
                    engine.update_weights(actual_num)
                    preds_by_lvl = engine.predict_all_levels(feed["nums"], feed["next_issue"])

                    targets = [
                        (cid, dict(sess))
                        for cid, sess in SUBSCRIBERS.items()
                        if sess.get("active") and sess.get("mode") == mode
                    ]

                for cid, sess in targets:
                    uid = sess.get("user_id", cid)
                    if not has_access(uid):
                        continue
                    if sess.get("last_issue") == feed["issue"]:
                        continue

                    if sess.get("pred_period") == feed["issue"]:
                        is_exact = (sess["pred_digit"] == actual_num)
                        is_win = (sess["pred_side"] == actual_size) or is_exact
                        played_level = sess["level"]

                        with STATE_LOCK:
                            live_sess = SUBSCRIBERS.get(cid)
                            if live_sess:
                                is_five_lvl_loss, _ = settle_round_outcome(live_sess, is_win, is_exact)
                            else:
                                is_five_lvl_loss = (not is_win and played_level >= MAX_LEVEL)

                        res_card = build_result_card(
                            period=feed["issue"],
                            pred_side=sess["pred_side"],
                            pred_num=sess["pred_digit"],
                            actual_num=actual_num,
                            level=played_level,
                            is_win=is_win,
                            is_exact=is_exact,
                            is_five_lvl_loss=is_five_lvl_loss,
                        )
                        try:
                            bot.send_message(cid, res_card)
                        except Exception as send_err:
                            log.warning("Result send failed for %s: %s", cid, send_err)

                    with STATE_LOCK:
                        live_sess = SUBSCRIBERS.get(cid)
                        if not live_sess or not live_sess.get("active") or live_sess.get("mode") != mode:
                            continue
                        lvl_to_send = max(1, min(MAX_LEVEL, int(live_sess["level"])))
                        next_side, next_digit, next_conf, eng_tag = preds_by_lvl[lvl_to_send]
                        live_sess["last_issue"] = feed["issue"]
                        live_sess["pred_period"] = feed["next_issue"]
                        live_sess["pred_side"] = next_side
                        live_sess["pred_digit"] = next_digit

                    card = build_prediction_card(
                        mode,
                        feed["next_issue"],
                        next_side,
                        next_digit,
                        lvl_to_send,
                        next_conf,
                        eng_tag,
                    )
                    try:
                        bot.send_message(cid, card, reply_markup=active_keyboard(mode))
                    except Exception as e:
                        log.warning("Prediction send failed for %s: %s", cid, e)
                        if "blocked" in str(e).lower() or "kicked" in str(e).lower():
                            with STATE_LOCK:
                                if cid in SUBSCRIBERS:
                                    SUBSCRIBERS[cid]["active"] = False

        except Exception as loop_err:
            log.error("Watcher error: %s", loop_err)

        time.sleep(POLL_INTERVAL)


# =============================================================================
# DYNAMIC QR CHECKOUT & UTR SUBMISSION
# =============================================================================
def send_plan_qr_checkout(chat_id: int, user_id: int, plan_key: str):
    p = PLANS[plan_key]
    with DB_LOCK:
        upi_id = DB.get("upi_id", DEFAULT_UPI_ID)

    USER_INPUT[user_id] = {"action": "UTR", "plan": plan_key}

    wait_msg = bot.send_message(
        chat_id,
        f"⏳ <b>ɢᴇɴᴇʀᴀᴛɪɴɢ ₹{bold_num(p['price'])} ʙʟᴀᴄᴋ ᴇᴅɪᴛɪᴏɴ ᴜᴘɪ ǫʀ...</b>",
    )
    try:
        qr_buf = generate_dynamic_qr_card(plan_key, upi_id)
        caption = qr_checkout_caption(plan_key, upi_id)
        bot.send_photo(
            chat_id,
            qr_buf,
            caption=caption,
            reply_markup=checkout_keyboard(plan_key),
        )
        try:
            bot.delete_message(chat_id, wait_msg.message_id)
        except Exception:
            pass
    except Exception:
        log.exception("QR generation failed")
        bot.edit_message_text(
            qr_checkout_caption(plan_key, upi_id) + f"\n\n⚠️ <i>ǫʀ ᴘʀᴇᴠɪᴇᴡ ᴇʀʀᴏʀ — ᴘᴀʏ ᴏɴ ᴜᴘɪ:</i> <code>{html.escape(upi_id)}</code>",
            chat_id,
            wait_msg.message_id,
            reply_markup=checkout_keyboard(plan_key),
        )


def handle_utr_submission(message, plan_key: str, raw_utr: str, photo_id: str = None):
    uid = message.from_user.id
    ok, err_msg, rec = add_pending_utr(message.from_user, message.chat.id, plan_key, raw_utr, photo_id=photo_id)
    if not ok:
        bot.reply_to(message, f"❌ <b>{err_msg}</b>\n<i>ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴀ ᴠᴀʟɪᴅ 𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ.</i>")
        return

    USER_INPUT.pop(uid, None)
    p = PLANS[plan_key]
    oid = rec["order_id"]
    uname_disp = f"@{rec['username']}" if rec["username"] else "NoUsername"

    bot.reply_to(
        message,
        f"<b>{UI_BRAND}</b>\n"
        f"<code>{UI_LINE}</code>\n"
        "⏳ <b>ᴜᴛʀ ʀᴇᴄᴇɪᴠᴇᴅ — ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ǫᴜᴇᴜᴇᴅ</b>\n\n"
        "<blockquote>"
        f"🆔 <b>ʀᴇǫ ɪᴅ</b>  ▸  <code>{oid}</code>\n"
        f"📦 <b>ᴘʟᴀɴ</b>    ▸  {p['title']} (₹{bold_num(p['price'])})\n"
        f"🧾 <b>ᴜᴛʀ</b>     ▸  <code>{rec['utr']}</code>"
        "</blockquote>\n"
        "🚀 <i>ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ ᴍɪʟᴛᴇ ʜɪ ᴠɪᴘ ᴏɴ &amp; 𝟱-ʟᴠʟ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴀᴜᴛᴏ-ꜱᴛᴀʀᴛ!</i>\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>",
    )

    admin_kb = types.InlineKeyboardMarkup(row_width=2)
    admin_kb.add(
        types.InlineKeyboardButton(f"✅ Approve {oid}", callback_data=f"adm:ok:{oid}"),
        types.InlineKeyboardButton(f"❌ Reject {oid}", callback_data=f"adm:no:{oid}"),
    )
    admin_kb.add(types.InlineKeyboardButton("⏳ Open Pending Queue", callback_data="adm:pending"))

    alert_text = (
        "🔔 <b>ɴᴇᴡ ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ᴘᴀʏᴍᴇɴᴛ</b>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        f"🆔 <b>ʀᴇǫ ɪᴅ</b>  ▸  <code>{oid}</code>\n"
        f"👤 <b>ᴜꜱᴇʀ</b>    ▸  {html.escape(rec['name'])} ({uname_disp})\n"
        f"🪪 <b>ɪᴅ</b>      ▸  <code>{rec['user_id']}</code>\n"
        f"📦 <b>ᴘʟᴀɴ</b>    ▸  {p['title']} — <b>₹{bold_num(p['price'])}</b>\n"
        f"🧾 <b>ᴜᴛʀ</b>     ▸  <code>{rec['utr']}</code>\n"
        f"🕒 <b>ᴛɪᴍᴇ</b>    ▸  {format_time_ist(rec['created_at'])}"
        "</blockquote>"
    )
    try:
        if photo_id:
            bot.send_photo(OWNER_ID, photo_id, caption=alert_text, reply_markup=admin_kb)
        else:
            bot.send_message(OWNER_ID, alert_text, reply_markup=admin_kb)
    except Exception as e:
        log.warning("Could not alert owner %s: %s", OWNER_ID, e)


# =============================================================================
# ADMIN ACTIONS
# =============================================================================
def approve_pending_order(admin_chat_id: int, order_id: str, msg_id: int = None):
    with DB_LOCK:
        rec = DB["pending"].pop(order_id, None)
        if not rec:
            bot.send_message(admin_chat_id, f"ℹ️ ʀᴇǫᴜᴇꜱᴛ <code>{order_id}</code> ᴀʟʀᴇᴀᴅʏ ᴘʀᴏᴄᴇꜱꜱᴇᴅ.")
            return
        if rec["utr"] not in DB["used_utrs"]:
            DB["used_utrs"].append(rec["utr"])
        save_db_unlocked()

    plan_key = rec["plan_key"]
    p = PLANS[plan_key]
    target_uid = rec["user_id"]
    target_cid = rec.get("chat_id", target_uid)

    expiry = grant_subscription(
        user_id=target_uid,
        duration_seconds=p["seconds"],
        plan_label=p["title"],
        plan_key=plan_key,
        chat_id=target_cid,
        name=rec.get("name"),
        username=rec.get("username"),
    )

    if msg_id:
        try:
            bot.edit_message_reply_markup(admin_chat_id, msg_id, reply_markup=None)
        except Exception:
            pass

    bot.send_message(
        admin_chat_id,
        f"✅ <b>ᴀᴘᴘʀᴏᴠᴇᴅ {order_id}!</b>\n"
        "<blockquote>"
        f"👤 <b>ᴜꜱᴇʀ</b>    ▸  <code>{target_uid}</code> ({html.escape(rec['name'])})\n"
        f"📦 <b>ᴘʟᴀɴ</b>    ▸  {p['title']} (₹{bold_num(p['price'])})\n"
        f"🧾 <b>ᴜᴛʀ</b>     ▸  <code>{rec['utr']}</code>\n"
        f"📅 <b>ᴇxᴘɪʀᴇꜱ</b> ▸  {format_time_ist(expiry)}"
        "</blockquote>\n"
        "🚀 <i>ᴠɪᴘ ᴀᴄᴛɪᴠᴀᴛᴇᴅ &amp; ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ꜱᴛᴀʀᴛᴇᴅ!</i>",
        reply_markup=admin_panel_keyboard(),
    )

    try:
        bot.send_message(
            target_cid,
            f"<b>{UI_BRAND}</b>\n"
            f"<code>{UI_LINE}</code>\n"
            "🎉 <b>ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ — ᴠɪᴘ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!</b>\n\n"
            "<blockquote>"
            f"📦 <b>ᴘʟᴀɴ</b>    ▸  {p['title']} (₹{bold_num(p['price'])})\n"
            f"🧾 <b>ᴜᴛʀ</b>     ▸  <code>{rec['utr']}</code>\n"
            f"⏳ <b>ᴠᴀʟɪᴅ</b>   ▸  {format_remaining(expiry)}\n"
            f"📅 <b>ᴇxᴘɪʀᴇꜱ</b> ▸  {format_time_ist(expiry)}"
            "</blockquote>\n"
            "🚀 <i>ʟᴀᴜɴᴄʜɪɴɢ 𝟱-ʟᴠʟ ᴘᴇɴᴛᴀ-ᴄᴀʟᴄ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ...</i>\n"
            f"<code>{UI_LINE}</code>\n"
            "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>",
        )
        activate_chat(target_cid, target_uid, "1M")
    except Exception as e:
        log.warning("Could not auto-start user %s: %s", target_uid, e)


def reject_pending_order(admin_chat_id: int, order_id: str, msg_id: int = None):
    with DB_LOCK:
        rec = DB["pending"].pop(order_id, None)
        if not rec:
            bot.send_message(admin_chat_id, f"ℹ️ ʀᴇǫᴜᴇꜱᴛ <code>{order_id}</code> ᴀʟʀᴇᴀᴅʏ ᴘʀᴏᴄᴇꜱꜱᴇᴅ.")
            return
        save_db_unlocked()

    if msg_id:
        try:
            bot.edit_message_reply_markup(admin_chat_id, msg_id, reply_markup=None)
        except Exception:
            pass

    bot.send_message(
        admin_chat_id,
        f"❌ <b>ʀᴇᴊᴇᴄᴛᴇᴅ {order_id}</b> (ᴜꜱᴇʀ <code>{rec['user_id']}</code> | ᴜᴛʀ <code>{rec['utr']}</code>)",
        reply_markup=admin_panel_keyboard(),
    )

    try:
        bot.send_message(
            rec.get("chat_id", rec["user_id"]),
            f"<b>{UI_BRAND}</b>\n"
            f"<code>{UI_LINE}</code>\n"
            f"❌ <b>ᴜᴛʀ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ʀᴇᴊᴇᴄᴛᴇᴅ</b> (<code>{rec['utr']}</code>)\n"
            f"<i>ᴘʟᴇᴀꜱᴇ ᴠᴇʀɪꜰʏ ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ᴏʀ ᴄᴏɴᴛᴀᴄᴛ @{OWNER_USERNAME}.</i>\n"
            "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>",
            reply_markup=plans_keyboard(),
        )
    except Exception:
        pass


def send_pending_panel(chat_id: int):
    with DB_LOCK:
        items = sorted(DB["pending"].values(), key=lambda x: x.get("created_at", 0), reverse=True)

    if not items:
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("⬅️ 𝗕𝗔𝗖𝗞 𝗧𝗢 𝗔𝗗𝗠𝗜𝗡", callback_data="adm:panel"))
        bot.send_message(
            chat_id,
            "⏳ <b>ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ǫᴜᴇᴜᴇ (𝟬)</b>\n\n<i>ɴᴏ ᴘᴇɴᴅɪɴɢ ᴘᴀʏᴍᴇɴᴛ ʀᴇǫᴜᴇꜱᴛꜱ ʀɪɢʜᴛ ɴᴏᴡ.</i>",
            reply_markup=kb,
        )
        return

    lines = [f"⏳ <b>ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ǫᴜᴇᴜᴇ ({bold_num(len(items))})</b>", f"<code>{UI_LINE}</code>"]
    kb = types.InlineKeyboardMarkup(row_width=2)

    for rec in items[:10]:
        p = PLANS.get(rec["plan_key"], PLANS["1d"])
        uname = f"@{rec['username']}" if rec.get("username") else "NoUser"
        oid = rec["order_id"]
        lines.append(
            "<blockquote>"
            f"🆔 <code>{oid}</code> ┃ 👤 {html.escape(rec['name'])} ({uname})\n"
            f"🪪 <code>{rec['user_id']}</code> ┃ 📦 {p['title']} (₹{bold_num(rec['price'])})\n"
            f"🧾 ᴜᴛʀ: <code>{rec['utr']}</code>"
            "</blockquote>"
        )
        kb.add(
            types.InlineKeyboardButton(f"✅ Approve {oid} (₹{rec['price']})", callback_data=f"adm:ok:{oid}"),
            types.InlineKeyboardButton(f"❌ Reject {oid}", callback_data=f"adm:no:{oid}"),
        )

    kb.add(types.InlineKeyboardButton("⬅️ 𝗕𝗔𝗖𝗞 𝗧𝗢 𝗔𝗗𝗠𝗜𝗡", callback_data="adm:panel"))
    bot.send_message(chat_id, "\n".join(lines), reply_markup=kb)


def send_live_users_panel(chat_id: int):
    now = time.time()
    live_rows = []
    with DB_LOCK:
        for uid_str, v in DB["vips"].items():
            if int(uid_str) == OWNER_ID:
                continue
            if float(v.get("expires_at", 0)) > now:
                live_rows.append((int(uid_str), dict(v)))

    live_rows.sort(key=lambda pair: pair[1]["expires_at"])

    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("✨ 𝗖𝗨𝗦𝗧𝗢𝗠 𝗦𝗨𝗕", callback_data="adm:custom"),
        types.InlineKeyboardButton("⬅️ 𝗕𝗔𝗖𝗞 𝗧𝗢 𝗔𝗗𝗠𝗜𝗡", callback_data="adm:panel"),
    )

    if not live_rows:
        bot.send_message(chat_id, "🟢 <b>ʟɪᴠᴇ ᴠɪᴘ ᴜꜱᴇʀꜱ (𝟬)</b>\n\n<i>ɴᴏ ᴀᴄᴛɪᴠᴇ ᴠɪᴘ ᴜꜱᴇʀꜱ ʀɪɢʜᴛ ɴᴏᴡ.</i>", reply_markup=kb)
        return

    lines = [f"🟢 <b>ʟɪᴠᴇ ᴠɪᴘ ᴜꜱᴇʀꜱ ({bold_num(len(live_rows))})</b>", f"<code>{UI_LINE}</code>"]
    with STATE_LOCK:
        active_cids = {cid for cid, s in SUBSCRIBERS.items() if s.get("active")}

    for uid, v in live_rows[:25]:
        cid = int(v.get("chat_id", uid))
        sig_state = "📡 ʟɪᴠᴇ" if cid in active_cids else "⏸️ ᴘᴀᴜꜱᴇᴅ"
        uname = f"@{v['username']}" if v.get("username") else ""
        lines.append(
            f"▸ <code>{uid}</code> {html.escape(v.get('name', 'User'))} {uname}\n"
            f"  📦 {v.get('plan_label', 'ᴠɪᴘ')} ┃ ⏳ {format_remaining(v['expires_at'])} ┃ {sig_state}"
        )
    lines.append(f"<code>{UI_LINE}</code>")
    lines.append("<i>ʀᴇᴍᴏᴠᴇ:</i> <code>/removevip USER_ID</code>")
    bot.send_message(chat_id, "\n".join(lines), reply_markup=kb)


def send_expiry_users_panel(chat_id: int):
    now = time.time()
    exp_rows = []
    with DB_LOCK:
        for uid_str, v in DB["vips"].items():
            if int(uid_str) == OWNER_ID:
                continue
            if float(v.get("expires_at", 0)) <= now:
                exp_rows.append((int(uid_str), dict(v)))

    exp_rows.sort(key=lambda pair: pair[1]["expires_at"], reverse=True)

    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("✨ 𝗖𝗨𝗦𝗧𝗢𝗠 𝗦𝗨𝗕", callback_data="adm:custom"),
        types.InlineKeyboardButton("⬅️ 𝗕𝗔𝗖𝗞 𝗧𝗢 𝗔𝗗𝗠𝗜𝗡", callback_data="adm:panel"),
    )

    if not exp_rows:
        bot.send_message(chat_id, "🔴 <b>ᴇxᴘɪʀʏ ᴜꜱᴇʀꜱ (𝟬)</b>\n\n<i>ɴᴏ ᴇxᴘɪʀᴇᴅ ᴜꜱᴇʀꜱ ɪɴ ʀᴇᴄᴏʀᴅ.</i>", reply_markup=kb)
        return

    lines = [f"🔴 <b>ᴇxᴘɪʀʏ ᴜꜱᴇʀꜱ ({bold_num(len(exp_rows))})</b>", f"<code>{UI_LINE}</code>"]
    for uid, v in exp_rows[:25]:
        uname = f"@{v['username']}" if v.get("username") else ""
        lines.append(
            f"▸ <code>{uid}</code> {html.escape(v.get('name', 'User'))} {uname}\n"
            f"  📦 {v.get('plan_label', 'ᴠɪᴘ')} ┃ ⌛ {format_time_ist(v['expires_at'])}"
        )
    lines.append(f"<code>{UI_LINE}</code>")
    lines.append("<i>ʀᴇɴᴇᴡ:</i> <code>/customsub USER_ID 1d</code>")
    bot.send_message(chat_id, "\n".join(lines), reply_markup=kb)


def apply_custom_subscription(admin_chat_id: int, target_uid: int, dur_str: str):
    seconds, label = parse_custom_duration(dur_str)
    if not seconds:
        bot.send_message(
            admin_chat_id,
            "❌ <b>ɪɴᴠᴀʟɪᴅ ᴅᴜʀᴀᴛɪᴏɴ!</b> ᴜꜱᴇ <code>30m</code>, <code>2h</code>, <code>5d</code>, <code>30d</code>.",
        )
        return

    expiry = grant_subscription(
        user_id=target_uid,
        duration_seconds=seconds,
        plan_label=f"ᴄᴜꜱᴛᴏᴍ {label}",
        plan_key="custom",
        chat_id=target_uid,
    )

    bot.send_message(
        admin_chat_id,
        "✅ <b>ᴄᴜꜱᴛᴏᴍ ᴠɪᴘ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!</b>\n"
        "<blockquote>"
        f"🪪 <b>ᴜꜱᴇʀ ɪᴅ</b>  ▸  <code>{target_uid}</code>\n"
        f"⏳ <b>ᴅᴜʀᴀᴛɪᴏɴ</b> ▸  {label}\n"
        f"📅 <b>ᴇxᴘɪʀᴇꜱ</b>  ▸  {format_time_ist(expiry)}"
        "</blockquote>\n"
        "🚀 <i>ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴀᴜᴛᴏ-ꜱᴛᴀʀᴛᴇᴅ!</i>",
        reply_markup=admin_panel_keyboard(),
    )

    try:
        bot.send_message(
            target_uid,
            f"<b>{UI_BRAND}</b>\n"
            f"<code>{UI_LINE}</code>\n"
            "🎉 <b>ᴠɪᴘ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴀᴄᴛɪᴠᴀᴛᴇᴅ ʙʏ ᴀᴅᴍɪɴ!</b>\n\n"
            "<blockquote>"
            f"📦 <b>ᴘʟᴀɴ</b>    ▸  ᴄᴜꜱᴛᴏᴍ {label}\n"
            f"⏳ <b>ᴠᴀʟɪᴅ</b>   ▸  {format_remaining(expiry)}\n"
            f"📅 <b>ᴇxᴘɪʀᴇꜱ</b> ▸  {format_time_ist(expiry)}"
            "</blockquote>\n"
            "🚀 <i>ʟᴀᴜɴᴄʜɪɴɢ 𝟱-ʟᴠʟ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ...</i>\n"
            f"<code>{UI_LINE}</code>\n"
            "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>",
        )
        activate_chat(target_uid, target_uid, "1M")
    except Exception as e:
        log.warning("Could not notify/auto-start custom sub user %s: %s", target_uid, e)


# =============================================================================
# USER COMMAND HANDLERS
# =============================================================================
@bot.message_handler(commands=["start"])
def cmd_start(message):
    uid = message.from_user.id
    register_user(message.from_user)
    USER_INPUT.pop(uid, None)
    bot.send_message(message.chat.id, welcome_message(uid), reply_markup=welcome_keyboard())


@bot.message_handler(commands=["plans", "buy", "vip"])
def cmd_plans(message):
    register_user(message.from_user)
    bot.send_message(message.chat.id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())


@bot.message_handler(commands=["help"])
def cmd_help(message):
    register_user(message.from_user)
    with STATE_LOCK:
        is_act = bool(SUBSCRIBERS.get(message.chat.id, {}).get("active"))
    bot.send_message(message.chat.id, help_message(), reply_markup=help_keyboard(is_act))


@bot.message_handler(commands=["myplan"])
def cmd_myplan(message):
    register_user(message.from_user)
    send_my_plan(message.chat.id, message.from_user.id)


def send_my_plan(chat_id: int, user_id: int):
    if is_admin(user_id):
        bot.send_message(chat_id, admin_panel_message(), reply_markup=admin_panel_keyboard())
        return

    vip = get_vip_info(user_id)
    if not vip:
        bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
        return

    msg = (
        f"<b>{UI_BRAND}</b>\n"
        f"<code>{UI_LINE}</code>\n"
        "💎 <b>ʏᴏᴜʀ ᴀᴄᴛɪᴠᴇ ᴠɪᴘ ᴘᴀꜱꜱ</b>\n\n"
        "<blockquote>"
        f"📦 <b>ᴘʟᴀɴ</b>     ▸  {vip.get('plan_label', 'ᴠɪᴘ')}\n"
        f"⏳ <b>ʀᴇᴍᴀɪɴ</b>   ▸  {format_remaining(vip['expires_at'])}\n"
        f"📅 <b>ᴇxᴘɪʀᴇꜱ</b>  ▸  {format_time_ist(vip['expires_at'])}"
        "</blockquote>\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )
    bot.send_message(chat_id, msg, reply_markup=welcome_keyboard())


@bot.message_handler(commands=["stop"])
def cmd_stop(message):
    chat_id = message.chat.id
    uid = message.from_user.id
    with STATE_LOCK:
        if chat_id in SUBSCRIBERS:
            SUBSCRIBERS[chat_id]["active"] = False
    update_vip_prefs(uid, auto_on=False)
    bot.send_message(
        chat_id,
        "⏹️ <b>ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴘᴀᴜꜱᴇᴅ.</b>\n<i>ᴛᴀᴘ <b>𝗦𝗧𝗔𝗥𝗧 𝗦𝗜𝗚𝗡𝗔𝗟𝗦</b> ᴀɴʏᴛɪᴍᴇ ᴛᴏ ʀᴇꜱᴜᴍᴇ.</i>",
        reply_markup=welcome_keyboard(),
    )


@bot.message_handler(commands=["mode"])
def cmd_mode(message):
    uid = message.from_user.id
    chat_id = message.chat.id
    if not has_access(uid):
        bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
        return
    with STATE_LOCK:
        cur = SUBSCRIBERS.get(chat_id, {}).get("mode", "1M")
    new_mode = "30S" if cur == "1M" else "1M"
    bot.send_message(chat_id, f"🔄 <b>ꜱᴡɪᴛᴄʜɪɴɢ ᴛᴏ {format_mode_label(new_mode)}...</b>")
    activate_chat(chat_id, uid, new_mode)


@bot.message_handler(commands=["stats"])
def cmd_stats(message):
    send_stats(message.chat.id, message.from_user.id)


def send_stats(chat_id: int, user_id: int):
    with STATE_LOCK:
        s = SUBSCRIBERS.get(chat_id, {})
        w = s.get("wins", 0)
        l = s.get("losses", 0)
        ex = s.get("exact", 0)
        st = s.get("streak", 0)
        bst = s.get("best_streak", 0)
        lvl = s.get("level", 1)
        mode = s.get("mode", "1M")
        active = s.get("active", False)

    vip = get_vip_info(user_id)
    vtxt = "ᴜɴʟɪᴍɪᴛᴇᴅ" if is_admin(user_id) else (format_remaining(vip["expires_at"]) if vip else "ᴇxᴘɪʀᴇᴅ / ɴᴏ ᴠɪᴘ")
    total_cycles = w + l
    acc = round((w / total_cycles) * 100) if total_cycles > 0 else 0
    acc_bar = progress_bar(acc, 8)
    lvl_track = level_tracker(lvl)

    stats_text = (
        f"<b>{UI_BRAND}</b>\n"
        f"<i>✦ 𝗟𝗜𝗩𝗘 𝗦𝗘𝗦𝗦𝗜𝗢𝗡 𝗔𝗡𝗔𝗟𝗬𝗧𝗜𝗖𝗦 ✦</i>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        f"⚡ <b>ᴍᴏᴅᴇ</b>       ▸  {format_mode_label(mode)}\n"
        f"🏆 <b>ᴡɪɴꜱ</b>       ▸  <b>{bold_num(w)}</b>\n"
        f"💀 <b>𝟱-ʟᴠʟ ʟᴏꜱꜱ</b> ▸  <b>{bold_num(l)}</b> <i>(𝟱/𝟱 ᴄʀᴏꜱꜱ ᴏɴʟʏ)</i>\n"
        f"👑 <b>ᴇxᴀᴄᴛ ʜɪᴛꜱ</b>  ▸  <b>{bold_num(ex)}</b>"
        "</blockquote>\n"
        "<blockquote>"
        f"🔥 <b>ꜱᴛʀᴇᴀᴋ</b>     ▸  <b>{bold_num(st)}</b>  <i>(ʙᴇꜱᴛ: {bold_num(bst)})</i>\n"
        f"🎯 <b>ᴡɪɴ ʀᴀᴛᴇ</b>   ▸  <code>{acc_bar}</code> <b>{bold_num(acc)}%</b>\n"
        f"🔮 <b>ꜱᴛᴀɢᴇ</b>      ▸  <code>{lvl_track}</code>  <b>{bold_num(lvl)}/{bold_num(MAX_LEVEL)}</b>\n"
        f"💎 <b>ᴠɪᴘ ʟᴇꜰᴛ</b>   ▸  {vtxt}"
        "</blockquote>\n"
        f"<code>{UI_LINE}</code>\n"
        "👑 <b>𝗣𝗢𝗪𝗘𝗥𝗘𝗗 𝗕𝗬:</b> <code>PIYUSHxVOID</code>"
    )
    kb = active_keyboard(mode) if active else welcome_keyboard()
    bot.send_message(chat_id, stats_text, reply_markup=kb)


# =============================================================================
# EXCLUSIVE OWNER ADMIN COMMANDS (USER ID 8643301899 ONLY)
# =============================================================================
@bot.message_handler(commands=["admin"])
def cmd_admin(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b> ᴏᴡɴᴇʀ ᴏɴʟʏ.")
        return
    USER_INPUT.pop(message.from_user.id, None)
    bot.send_message(message.chat.id, admin_panel_message(), reply_markup=admin_panel_keyboard())


@bot.message_handler(commands=["setupi"])
def cmd_setupi(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b>")
        return
    parts = (message.text or "").strip().split(maxsplit=1)
    if len(parts) < 2:
        bot.reply_to(message, "ᴜꜱᴀɢᴇ: <code>/setupi 8839433436@fam</code>")
        return
    new_upi = parts[1].strip()
    with DB_LOCK:
        DB["upi_id"] = new_upi
        save_db_unlocked()
    bot.reply_to(message, f"✅ <b>ᴜᴘɪ ᴜᴘᴅᴀᴛᴇᴅ (ǫʀ ᴀᴜᴛᴏ-ꜱʏɴᴄᴇᴅ):</b> <code>{html.escape(new_upi)}</code>")


@bot.message_handler(commands=["customsub", "addvip"])
def cmd_customsub(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b>")
        return
    parts = (message.text or "").strip().split()
    if len(parts) < 3 or not parts[1].isdigit():
        bot.reply_to(message, "ᴜꜱᴀɢᴇ: <code>/customsub USER_ID 2h</code> <i>(30m, 1h, 1d, 7d, 30d)</i>")
        return
    apply_custom_subscription(message.chat.id, int(parts[1]), parts[2])


@bot.message_handler(commands=["removevip"])
def cmd_removevip(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b>")
        return
    parts = (message.text or "").strip().split()
    if len(parts) < 2 or not parts[1].isdigit():
        bot.reply_to(message, "ᴜꜱᴀɢᴇ: <code>/removevip USER_ID</code>")
        return
    target_uid = int(parts[1])
    ok = revoke_vip(target_uid)
    with STATE_LOCK:
        if target_uid in SUBSCRIBERS:
            SUBSCRIBERS[target_uid]["active"] = False
    bot.reply_to(message, f"{'✅ ᴠɪᴘ ʀᴇᴠᴏᴋᴇᴅ &amp; ᴍᴏᴠᴇᴅ ᴛᴏ ᴇxᴘɪʀʏ' if ok else 'ℹ️ ᴜꜱᴇʀ ɴᴏᴛ ꜰᴏᴜɴᴅ'}: <code>{target_uid}</code>")


@bot.message_handler(commands=["apicheck"])
def cmd_apicheck(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b>")
        return
    wait = bot.reply_to(message, "🔍 <b>ᴛᴇꜱᴛɪɴɢ ᴡɪɴɢᴏ 𝟭ᴍ &amp; 𝟯𝟬ꜱ ꜰᴇᴇᴅꜱ...</b>")
    f1 = fetch_wingo_history("1M")
    f30 = fetch_wingo_history("30S")
    s1 = f"✅ OK (<code>{f1['next_issue']}</code> • {len(f1['nums'])} draws)" if f1 else f"❌ {html.escape(LAST_API_ERROR['1M'])}"
    s30 = f"✅ OK (<code>{f30['next_issue']}</code> • {len(f30['nums'])} draws)" if f30 else f"❌ {html.escape(LAST_API_ERROR['30S'])}"
    bot.edit_message_text(
        f"📡 <b>ᴡɪɴɢᴏ ᴀᴘɪ ᴅɪᴀɢɴᴏꜱᴛɪᴄ</b>\n"
        f"<code>{UI_LINE}</code>\n"
        "<blockquote>"
        f"⚡ <b>1M Feed:</b> {s1}\n"
        f"⚡ <b>30S Feed:</b> {s30}"
        "</blockquote>",
        message.chat.id,
        wait.message_id,
    )


# =============================================================================
# CALLBACK BUTTON ROUTER
# =============================================================================
@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    chat_id = call.message.chat.id
    uid = call.from_user.id
    data = call.data or ""
    register_user(call.from_user)

    if data.startswith("adm:"):
        if not is_admin(uid):
            try:
                bot.answer_callback_query(call.id, "🔒 Access Denied: Owner Only!", show_alert=True)
            except Exception:
                pass
            return

    try:
        bot.answer_callback_query(call.id)
    except Exception:
        pass

    if data == "apex:start":
        if not has_access(uid):
            bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
            return

        with STATE_LOCK:
            mode = SUBSCRIBERS.get(chat_id, {}).get("mode", "1M")
        bot.send_message(
            chat_id,
            f"⚡ <b>ᴠɪᴘ ᴀᴄᴛɪᴠᴇ — ʟᴀᴜɴᴄʜɪɴɢ 𝟱-ʟᴠʟ ᴘᴇɴᴛᴀ-ᴄᴀʟᴄ ({format_mode_label(mode)})...</b>",
        )
        activate_chat(chat_id, uid, mode)
        return

    if data == "apex:plans":
        USER_INPUT.pop(uid, None)
        bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
        return

    if data.startswith("plan:"):
        plan_key = data.split(":", 1)[1]
        if plan_key in PLANS:
            send_plan_qr_checkout(chat_id, uid, plan_key)
        return

    if data.startswith("utr:"):
        plan_key = data.split(":", 1)[1]
        if plan_key in PLANS:
            p = PLANS[plan_key]
            USER_INPUT[uid] = {"action": "UTR", "plan": plan_key}
            bot.send_message(
                chat_id,
                f"🧾 <b>ꜱᴇɴᴅ ʏᴏᴜʀ 𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ ɴᴏᴡ</b>\n"
                f"📦 ᴘʟᴀɴ: <b>{p['title']} — ₹{bold_num(p['price'])}</b>\n"
                "<i>(ᴛᴇxᴛ ᴜᴛʀ ʏᴀ ᴘᴀʏᴍᴇɴᴛ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴡɪᴛʜ ᴜᴛʀ ᴄᴀᴘᴛɪᴏɴ)</i>",
            )
        return

    if data == "apex:myplan":
        send_my_plan(chat_id, uid)
        return

    if data == "apex:help":
        with STATE_LOCK:
            is_act = bool(SUBSCRIBERS.get(chat_id, {}).get("active"))
        bot.send_message(chat_id, help_message(), reply_markup=help_keyboard(is_act))
        return

    if data == "apex:menu":
        USER_INPUT.pop(uid, None)
        bot.send_message(chat_id, welcome_message(uid), reply_markup=welcome_keyboard())
        return

    if data == "apex:stop":
        with STATE_LOCK:
            if chat_id in SUBSCRIBERS:
                SUBSCRIBERS[chat_id]["active"] = False
        update_vip_prefs(uid, auto_on=False)
        bot.send_message(
            chat_id,
            "⏹️ <b>ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴘᴀᴜꜱᴇᴅ.</b>\n<i>ᴛᴀᴘ <b>𝗦𝗧𝗔𝗥𝗧 𝗦𝗜𝗚𝗡𝗔𝗟𝗦</b> ᴀɴʏᴛɪᴍᴇ ᴛᴏ ʀᴇꜱᴜᴍᴇ.</i>",
            reply_markup=welcome_keyboard(),
        )
        return

    if data == "apex:stats":
        send_stats(chat_id, uid)
        return

    if data.startswith("apex:mode:"):
        if not has_access(uid):
            bot.send_message(chat_id, subscription_plans_message(expired=False), reply_markup=plans_keyboard())
            return
        new_mode = data.split(":")[-1]
        if new_mode in ("1M", "30S"):
            bot.send_message(chat_id, f"🔄 <b>ᴍᴏᴅᴇ ꜱᴡɪᴛᴄʜᴇᴅ ➔ {format_mode_label(new_mode)}</b>")
            activate_chat(chat_id, uid, new_mode)
        return

    if data == "adm:panel":
        USER_INPUT.pop(uid, None)
        bot.send_message(chat_id, admin_panel_message(), reply_markup=admin_panel_keyboard())
        return

    if data == "adm:pending":
        send_pending_panel(chat_id)
        return

    if data == "adm:live":
        send_live_users_panel(chat_id)
        return

    if data == "adm:expired":
        send_expiry_users_panel(chat_id)
        return

    if data == "adm:custom":
        USER_INPUT[uid] = {"action": "ADM_CUSTOM_UID"}
        bot.send_message(
            chat_id,
            "✨ <b>ᴄᴜꜱᴛᴏᴍ ꜱᴜʙꜱᴄʀɪʙᴇ — ꜱᴛᴇᴘ 𝟭/𝟮</b>\n\n"
            "🪪 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴜꜱᴇʀ ɪᴅ</b> ᴛᴏ ᴀᴄᴛɪᴠᴀᴛᴇ:\n"
            "<i>ᴇxᴀᴍᴘʟᴇ:</i> <code>1234567890</code>",
        )
        return

    if data == "adm:upi":
        USER_INPUT[uid] = {"action": "ADM_UPI"}
        bot.send_message(
            chat_id,
            f"🏦 <b>ᴄʜᴀɴɢᴇ ᴜᴘɪ ɪᴅ</b>\n"
            f"ᴄᴜʀʀᴇɴᴛ: <code>{html.escape(DB.get('upi_id', DEFAULT_UPI_ID))}</code>\n\n"
            "ꜱᴇɴᴅ ʏᴏᴜʀ ɴᴇᴡ ᴜᴘɪ ɪᴅ ɴᴏᴡ:",
        )
        return

    if data.startswith("adm:ok:"):
        order_id = data.split(":", 2)[2]
        approve_pending_order(chat_id, order_id, msg_id=call.message.message_id)
        return

    if data.startswith("adm:no:"):
        order_id = data.split(":", 2)[2]
        reject_pending_order(chat_id, order_id, msg_id=call.message.message_id)
        return

    if data.startswith("adm:capply:"):
        parts = data.split(":")
        if len(parts) == 4 and parts[2].isdigit():
            USER_INPUT.pop(uid, None)
            apply_custom_subscription(chat_id, int(parts[2]), parts[3])
        return


# =============================================================================
# PHOTO & TEXT HANDLERS
# =============================================================================
@bot.message_handler(content_types=["photo"])
def on_photo(message):
    uid = message.from_user.id
    register_user(message.from_user)
    state = USER_INPUT.get(uid)
    if state and state.get("action") == "UTR":
        cap = (message.caption or "").strip()
        if not cap:
            bot.reply_to(
                message,
                "⚠️ <b>ᴘʟᴇᴀꜱᴇ ᴛʏᴘᴇ ʏᴏᴜʀ 𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ</b> (ᴀꜱ ᴛᴇxᴛ ᴏʀ ɪɴ ᴘʜᴏᴛᴏ ᴄᴀᴘᴛɪᴏɴ).",
            )
            return
        m = re.search(r"[A-Za-z0-9]{6,32}", cap)
        utr_val = m.group(0) if m else cap
        handle_utr_submission(message, state["plan"], utr_val, photo_id=message.photo[-1].file_id)


@bot.message_handler(content_types=["text"])
def on_text(message):
    uid = message.from_user.id
    register_user(message.from_user)
    txt = (message.text or "").strip()
    if txt.startswith("/"):
        return

    state = USER_INPUT.get(uid)
    if not state:
        return

    act = state.get("action")

    if act == "UTR":
        handle_utr_submission(message, state["plan"], txt)
        return

    if not is_admin(uid):
        USER_INPUT.pop(uid, None)
        return

    if act == "ADM_UPI":
        USER_INPUT.pop(uid, None)
        with DB_LOCK:
            DB["upi_id"] = txt
            save_db_unlocked()
        bot.reply_to(
            message,
            f"✅ <b>ᴜᴘɪ ᴜᴘᴅᴀᴛᴇᴅ:</b> <code>{html.escape(txt)}</code>",
            reply_markup=admin_panel_keyboard(),
        )
        return

    if act == "ADM_CUSTOM_UID":
        if not txt.isdigit():
            bot.reply_to(message, "⚠️ ᴘʟᴇᴀꜱᴇ ꜱᴇɴᴅ ᴀ ᴠᴀʟɪᴅ ɴᴜᴍᴇʀɪᴄ <b>ᴜꜱᴇʀ ɪᴅ</b> (e.g. <code>1234567890</code>).")
            return
        target_uid = int(txt)
        USER_INPUT[uid] = {"action": "ADM_CUSTOM_DUR", "target_uid": target_uid}
        bot.reply_to(
            message,
            f"✨ <b>ᴄᴜꜱᴛᴏᴍ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ — ꜱᴛᴇᴘ 𝟮/𝟮</b>\n\n"
            f"🪪 <b>ᴛᴀʀɢᴇᴛ ᴜꜱᴇʀ:</b> <code>{target_uid}</code>\n"
            "⏳ ᴛᴀᴘ ᴀ ᴘʀᴇꜱᴇᴛ ʙᴇʟᴏᴡ ᴏʀ ᴛʏᴘᴇ ᴀɴʏ ᴄᴜꜱᴛᴏᴍ ᴅᴜʀᴀᴛɪᴏɴ\n"
            "<i>(e.g. <code>45m</code>, <code>3h</code>, <code>5d</code>, <code>60d</code>):</i>",
            reply_markup=custom_duration_keyboard(target_uid),
        )
        return

    if act == "ADM_CUSTOM_DUR":
        target_uid = state["target_uid"]
        USER_INPUT.pop(uid, None)
        apply_custom_subscription(message.chat.id, target_uid, txt)


# =============================================================================
# ENTRYPOINT
# =============================================================================
def main():
    def _graceful_exit(signum, frame):
        log.info("Received signal %s — saving database before exit...", signum)
        with DB_LOCK:
            save_db_unlocked()
        os._exit(0)

    signal.signal(signal.SIGTERM, _graceful_exit)
    signal.signal(signal.SIGINT, _graceful_exit)

    load_db()
    restore_active_vips_on_boot()
    watcher = threading.Thread(target=background_watcher, daemon=True)
    watcher.start()

    print("=" * 58)
    print("🚀 PIYUSH S4 APEX ULTRA PRO (Black Edition UI + 5-Lvl Cross)")
    print(f"🔐 Locked Owner Admin ID : {OWNER_ID}")
    print(f"🏦 Active UPI ID         : {DB.get('upi_id', DEFAULT_UPI_ID)}")
    print(f"🔮 Maintenance Policy    : 1/{MAX_LEVEL} Lvl (Loss on 5/5 Cross ONLY)")
    try:
        me = bot.get_me()
        print(f"🤖 Bot Username          : @{me.username}")
    except Exception as e:
        print(f"⚠️ Could not fetch bot info: {e}")
    print("=" * 58)

    while True:
        try:
            bot.infinity_polling(timeout=25, long_polling_timeout=25)
        except Exception as e:
            log.error("Polling error: %s", e)
            time.sleep(3)


if __name__ == "__main__":
    main()
