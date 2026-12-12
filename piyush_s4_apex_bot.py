#!/usr/bin/env python3
"""
PIYUSH S4 APEX - GOD-4 Fixed 4-Level Escalation Engine + UTR & Dynamic QR Bot
Features:
- GOD-4 Fixed 4-Level Engine (1/4 -> 2/4 -> 3/4 -> 4/4 Hard Cap):
    * Level 1 (Probe)      : Live 7-draw weighted regime backtest + Streak/Chop detection
    * Level 2 (Re-Align)   : Anti-Repeat Breakout guard (never blindly repeats failed side)
    * Level 3 (High-Lock)  : Top-3 consensus + active board structure lock (Dragon vs Chop)
    * Level 4 (Apex Guard) : Hard 4-Level Cap with dominant pattern + Kalman convergence
- Exact S4 APEX stylish WinGo prediction card (1M & 30S, 1/4 Lvl Maintenance)
- Main Menu: 2 stylish buttons (START & HELP)
- Dynamic Auto-Amount UPI QR Card (8839433436@fam):
    1 Hour = ₹39 | 1 Day = ₹99 | 7 Days = ₹499 | 30 Days = ₹999
- Pure UTR Payment Verification -> Pending Queue -> Admin Approve -> Auto Start
- Exclusive Owner Admin Panel (Strictly Locked to User ID: 8643301899)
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
# CONFIGURATION (EXCLUSIVE OWNER LOCK)
# =============================================================================
BOT_TOKEN = os.environ.get(
    "BOT_TOKEN",
    "9073457483:AAG15pFxe6QbPSoVzRqqiNUwTq3ZeNqcUic"
)

OWNER_ID = 8643301899             # ONLY this Telegram User ID can access Admin Panel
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
MAX_LEVEL = 4
DATA_DIR = Path(os.environ.get("S4_APEX_DATA_DIR", str(Path(__file__).resolve().parent)))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "s4_apex_db.json"
IST = timezone(timedelta(hours=5, minutes=30))

# Subscription Plans (Exact Pricing)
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
log = logging.getLogger("PiyushS4ApexVIP")

apihelper.READ_TIMEOUT = 45
apihelper.CONNECT_TIMEOUT = 20

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="HTML")


# =============================================================================
# STYLISH UNICODE FONT CONVERTERS & DURATION PARSER
# =============================================================================
BOLD_DIGITS = str.maketrans("0123456789", "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵")


def bold_num(val) -> str:
    return str(val).translate(BOLD_DIGITS)


def format_mode_label(mode: str) -> str:
    if mode == "30S":
        return f"ᴡɪɴɢᴏ {bold_num(30)} ꜱᴇᴄ"
    return f"ᴡɪɴɢᴏ {bold_num(1)} ᴍɪɴ"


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
# DYNAMIC AMOUNT UPI QR CODE GENERATOR (FAM-STYLE LUXURY CARD)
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


def _fetch_raw_qr_image(upi_uri: str, qr_size: int = 430) -> Image.Image:
    if HAS_LOCAL_QRCODE:
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=12,
            border=2,
        )
        qr.add_data(upi_uri)
        qr.make(fit=True)
        img = qr.make_image(fill_color="#1f362c", back_color="#b8ffe0").convert("RGBA")
        return img.resize((qr_size, qr_size), Image.NEAREST)

    encoded = urllib.parse.quote(upi_uri, safe="")
    url = (
        f"https://api.qrserver.com/v1/create-qr-code/"
        f"?size={qr_size}x{qr_size}&ecc=H&margin=12&color=1f362c&bgcolor=b8ffe0&data={encoded}"
    )
    resp = requests.get(url, timeout=12)
    resp.raise_for_status()
    return Image.open(io.BytesIO(resp.content)).convert("RGBA").resize((qr_size, qr_size), Image.NEAREST)


def _draw_center_text(draw: ImageDraw.ImageDraw, y: int, text: str, font, fill, canvas_w: int):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((canvas_w - tw) / 2, y), text, font=font, fill=fill)


def generate_dynamic_qr_card(plan_key: str, upi_id: str) -> io.BytesIO:
    p = PLANS[plan_key]
    amount = p["price"]
    upi_uri = build_upi_uri(upi_id, amount, p["code"])
    qr_img = _fetch_raw_qr_image(upi_uri, qr_size=430)

    qr_draw = ImageDraw.Draw(qr_img)
    cx, cy = qr_img.width // 2, qr_img.height // 2
    qr_draw.ellipse([cx - 44, cy - 44, cx + 44, cy + 44], fill=(184, 255, 224, 255))
    qr_draw.ellipse(
        [cx - 37, cy - 37, cx + 37, cy + 37],
        fill=(48, 28, 8, 255),
        outline=(255, 166, 36, 255),
        width=3,
    )
    f_logo = _load_font(40, bold=True)
    lb = qr_draw.textbbox((0, 0), "F", font=f_logo)
    lw, lh = lb[2] - lb[0], lb[3] - lb[1]
    qr_draw.text((cx - lw / 2 - lb[0], cy - lh / 2 - lb[1]), "F", font=f_logo, fill=(255, 152, 24, 255))

    W, H = 640, 820
    card = Image.new("RGBA", (W, H), (8, 16, 13, 255))
    draw = ImageDraw.Draw(card)

    draw.rounded_rectangle([14, 14, W - 14, H - 14], radius=34, fill=(10, 22, 17, 255), outline=(232, 184, 72, 255), width=4)
    draw.rounded_rectangle([26, 26, W - 26, H - 26], radius=26, outline=(24, 245, 140, 90), width=2)

    draw.rounded_rectangle([42, 42, W - 42, 114], radius=18, fill=(16, 40, 29, 255), outline=(232, 184, 72, 180), width=2)
    _draw_center_text(draw, 54, "PIYUSH S4 APEX  •  VIP PAY", _load_font(26, True), (255, 243, 189, 255), W)
    _draw_center_text(draw, 87, "INSTANT AUTO-AMOUNT UPI QR", _load_font(15, False), (93, 255, 172, 255), W)

    draw.rounded_rectangle([72, 130, W - 72, 206], radius=18, fill=(28, 22, 10, 255), outline=(255, 207, 86, 255), width=2)
    _draw_center_text(draw, 138, f"{p['plain']}  •  PAY RS.{amount}", _load_font(28, True), (255, 224, 102, 255), W)
    _draw_center_text(draw, 176, "SCAN & PAY EXACT AMOUNT — THEN SEND UTR", _load_font(13, True), (184, 255, 224, 255), W)

    qr_box_x = (W - 470) // 2
    qr_box_y = 224
    draw.rounded_rectangle(
        [qr_box_x, qr_box_y, qr_box_x + 470, qr_box_y + 470],
        radius=26,
        fill=(184, 255, 224, 255),
        outline=(255, 207, 86, 255),
        width=4,
    )
    card.paste(qr_img, (qr_box_x + 20, qr_box_y + 20), qr_img)

    _draw_center_text(draw, 712, f"UPI ID:  {upi_id}", _load_font(22, True), (255, 243, 189, 255), W)
    _draw_center_text(draw, 746, "FAMPAY  •  PHONEPE  •  GPAY  •  PAYTM  •  BHIM", _load_font(14, True), (93, 255, 172, 255), W)
    _draw_center_text(draw, 772, "BY: PIYUSHxVOID  |  ENTER UTR AFTER PAYMENT", _load_font(13, False), (160, 210, 185, 255), W)

    buf = io.BytesIO()
    card.convert("RGB").save(buf, format="PNG", optimize=True)
    buf.seek(0)
    buf.name = f"S4_APEX_QR_{amount}.png"
    return buf


# =============================================================================
# PERSISTENT JSON DATABASE (VIPS, PENDING UTRs, USED UTRs, KNOWN USERS)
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
# MESSAGE TEMPLATES (EXACT PREDICTION CARD + MODERN SUBSCRIPTION & ADMIN UI)
# =============================================================================
def build_prediction_card(mode: str, next_period: str, side: str, digit: int, level: int) -> str:
    side_styled = "ʙɪɢ" if side == "BIG" else "ꜱᴍᴀʟʟ"
    return (
        f"§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"⚡ ᴍᴏᴅᴇ: {format_mode_label(mode)}\n"
        f"📊 ᴘᴇʀɪᴏᴅ: {bold_num(next_period)}\n"
        f"🎰 ᴘʀᴇᴅɪᴄᴛɪᴏɴ: {side_styled} {bold_num(digit)}\n"
        f"\n\n"
        f"🔮 ᴍᴀɪɴᴛᴇɴᴀɴᴄᴇ: {bold_num(level)}/{bold_num(MAX_LEVEL)} ʟᴠʟ\n"
        f"🔗 𝗕𝗬: PIYUSHxVOID"
    )


def build_result_card(period: str, pred_side: str, pred_num: int, actual_num: int, level: int, is_win: bool, is_exact: bool) -> str:
    actual_side = "ʙɪɢ" if actual_num >= 5 else "ꜱᴍᴀʟʟ"
    pred_styled = "ʙɪɢ" if pred_side == "BIG" else "ꜱᴍᴀʟʟ"
    if is_exact:
        badge = f"👑 𝗝𝗔𝗖𝗞𝗣𝗢𝗧 𝗘𝗫𝗔𝗖𝗧 𝗪𝗜𝗡 (ʟᴠʟ {bold_num(level)})"
    elif is_win:
        badge = f"✅ 𝗪𝗜𝗡 𝗖𝗢𝗡𝗙𝗜𝗥𝗠𝗘𝗗 (ʟᴠʟ {bold_num(level)})"
    else:
        next_lvl = level + 1 if level < MAX_LEVEL else 1
        badge = f"❌ 𝗟𝗢𝗦𝗦 ➔ ɴᴇxᴛ ʟᴠʟ {bold_num(next_lvl)}/{bold_num(MAX_LEVEL)}"

    return (
        f"§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"📊 ᴘᴇʀɪᴏᴅ: {bold_num(period)}\n"
        f"🎯 ᴘʀᴇᴅ: {pred_styled} {bold_num(pred_num)}  |  🎲 ʀᴇꜱᴜʟᴛ: {actual_side} {bold_num(actual_num)}\n"
        f"{badge}"
    )


def welcome_message(user_id: int) -> str:
    vip = get_vip_info(user_id)
    if is_admin(user_id):
        status_line = "👑 <b>ꜱᴛᴀᴛᴜꜱ:</b> ᴏᴡɴᴇʀ ᴜɴʟɪᴍɪᴛᴇᴅ (/admin)"
    elif vip:
        status_line = f"🟢 <b>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ:</b> {format_remaining(vip['expires_at'])} ʟᴇꜰᴛ"
    else:
        status_line = "🔴 <b>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏꜰꜰ:</b> ʙᴜʏ ɴᴇᴡ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ"

    return (
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "👑 <b>ᴡᴇʟᴄᴏᴍᴇ ᴛᴏ ꜱ𝟰 ᴀᴘᴇx ᴀɪ ᴘʀᴇᴅɪᴄᴛᴏʀ</b>\n\n"
        "⚡ <b>ʟɪᴠᴇ ᴍᴏᴅᴇꜱ:</b> ᴡɪɴɢᴏ 𝟭 ᴍɪɴ &amp; 𝟯𝟬 ꜱᴇᴄ\n"
        "🔮 <b>ɢᴏᴅ-𝟰 ʟᴇᴠᴇʟ:</b> ꜰɪxᴇᴅ 𝟭/𝟰 ʟᴠʟ ʀᴇᴄᴏᴠᴇʀʏ ʟᴏᴄᴋ\n"
        "🎯 <b>ᴏᴜᴛᴘᴜᴛ:</b> ʙɪɢ / ꜱᴍᴀʟʟ + ꜱɪɴɢʟᴇ ɴᴜᴍʙᴇʀ\n"
        f"{status_line}\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "👇 <i>ᴛᴀᴘ 𝗦𝗧𝗔𝗥𝗧 ᴛᴏ ʙᴇɢɪɴ ᴏʀ 𝗛𝗘𝗟𝗣 ꜰᴏʀ ɢᴜɪᴅᴇ.</i>\n"
        "🔗 𝗕𝗬: PIYUSHxVOID"
    )


def subscription_plans_message(expired: bool = False) -> str:
    if expired:
        headline = (
            "⏳ <b>ʏᴏᴜʀ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ʜᴀꜱ ᴇxᴘɪʀᴇᴅ!</b>\n"
            "🔒 <i>ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴀʀᴇ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ꜱᴛᴏᴘᴘᴇᴅ. ʙᴜʏ ɴᴇᴡ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ʙᴇʟᴏᴡ:</i>\n\n"
        )
    else:
        headline = (
            "🔒 <b>ɴᴏ ᴀᴄᴛɪᴠᴇ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ — ʙᴜʏ ɴᴇᴡ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ</b>\n"
            "💎 <i>ꜱᴇʟᴇᴄᴛ ᴀ ᴘʟᴀɴ ᴛᴏ ɢᴇᴛ ɪɴꜱᴛᴀɴᴛ ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ᴜᴘɪ ǫʀ:</i>\n\n"
        )

    return (
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"{headline}"
        f"⚡ <b>𝟭 ʜᴏᴜʀ ᴛʀɪᴀʟ</b>  ━━━━━━━━  <b>₹{bold_num(39)}</b>\n"
        f"🔥 <b>𝟭 ᴅᴀʏ ᴘᴀꜱꜱ</b>    ━━━━━━━━  <b>₹{bold_num(99)}</b>\n"
        f"💎 <b>𝟳 ᴅᴀʏꜱ ᴠɪᴘ</b>    ━━━━━━━━  <b>₹{bold_num(499)}</b>\n"
        f"👑 <b>𝟯𝟬 ᴅᴀʏꜱ ʙᴏꜱꜱ</b>  ━━━━━━━━  <b>₹{bold_num(999)}</b>\n\n"
        "✨ <b>ʜᴏᴡ ɪᴛ ᴡᴏʀᴋꜱ:</b>\n"
        "1️⃣ ᴛᴀᴘ ʏᴏᴜʀ ᴘʟᴀɴ ➔ ɢᴇᴛ ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ᴜᴘɪ ǫʀ\n"
        "2️⃣ ᴘᴀʏ &amp; ꜱᴇɴᴅ ʏᴏᴜʀ <b>𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ</b>\n"
        "3️⃣ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴇ ➔ <b>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ &amp; ᴀᴜᴛᴏ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ꜱᴛᴀʀᴛ!</b>\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "👇 <i>ᴄʜᴏᴏꜱᴇ ʏᴏᴜʀ ᴠɪᴘ ᴘʟᴀɴ ʙᴇʟᴏᴡ:</i>\n"
        "🔗 𝗕𝗬: PIYUSHxVOID"
    )


def qr_checkout_caption(plan_key: str, upi_id: str) -> str:
    p = PLANS[plan_key]
    return (
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"💳 <b>ɪɴꜱᴛᴀɴᴛ ᴜᴘɪ ǫʀ — {p['badge']}</b>\n\n"
        f"📦 <b>ᴘʟᴀɴ:</b> {p['title']} ({p['duration_text']})\n"
        f"💰 <b>ᴀᴜᴛᴏ ᴀᴍᴏᴜɴᴛ:</b> <b>₹{bold_num(p['price'])}</b> <i>(ʟᴏᴄᴋᴇᴅ ɪɴ ǫʀ)</i>\n"
        f"🏦 <b>ᴜᴘɪ ɪᴅ:</b> <code>{html.escape(upi_id)}</code>\n\n"
        "📌 <b>ɴᴇxᴛ ꜱᴛᴇᴘ:</b>\n"
        f"1️⃣ ꜱᴄᴀɴ ᴛʜɪꜱ ǫʀ ɪɴ <b>ꜰᴀᴍᴘᴀʏ / ᴘʜᴏɴᴇᴘᴇ / ɢᴘᴀʏ / ᴘᴀʏᴛᴍ</b> — <b>₹{bold_num(p['price'])}</b> ᴡɪʟʟ ᴀᴜᴛᴏ-ꜰɪʟʟ!\n"
        "2️⃣ ᴘᴀʏᴍᴇɴᴛ ᴋᴇ ʙᴀᴀᴅ ᴅɪʀᴇᴄᴛ ᴀᴘɴᴀ <b>𝟭𝟮-ᴅɪɢɪᴛ ᴜᴛʀ ɴᴜᴍʙᴇʀ</b> ʏᴀʜᴀɴ ꜱᴇɴᴅ ᴋᴀʀᴇɪɴ (ʏᴀ <b>🧾 ꜱᴜʙᴍɪᴛ ᴜᴛʀ</b> ᴛᴀᴘ ᴋᴀʀᴇɪɴ).\n"
        "3️⃣ ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ ᴍɪʟᴛᴇ ʜɪ <b>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ</b> ʜᴏɢᴀ ᴀᴜʀ <b>ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴀᴜᴛᴏᴍᴀᴛɪᴄ ꜱᴛᴀʀᴛ ʜᴏ ᴊᴀʏᴇɴɢɪ!</b>\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "🔗 𝗕𝗬: PIYUSHxVOID"
    )


def help_message() -> str:
    return (
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "📖 <b>ʜᴇʟᴘ &amp; ᴜꜱᴇʀ ɢᴜɪᴅᴇ</b>\n\n"
        "1️⃣ <b>🚀 𝗦𝗧𝗔𝗥𝗧:</b> ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ ʜᴀɪ ᴛᴏʜ ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴀᴜᴛᴏᴍᴀᴛɪᴄ ꜱᴛᴀʀᴛ ʜᴏɴɢɪ, ᴡᴀʀɴᴀ <b>ʙᴜʏ ɴᴇᴡ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ</b> ᴍᴇɴᴜ ᴋʜᴜʟᴇɢᴀ.\n"
        "2️⃣ <b>💳 ᴜᴘɪ + ᴜᴛʀ:</b> ᴘʟᴀɴ ᴄʜᴏᴏꜱᴇ ᴋᴀʀᴋᴇ ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ǫʀ ꜱᴄᴀɴ ᴋᴀʀᴇɪɴ ᴀᴜʀ <b>ᴜᴛʀ ɴᴜᴍʙᴇʀ</b> ʙᴏᴛ ᴍᴇɪɴ ꜱᴇɴᴅ ᴋᴀʀᴇɪɴ.\n"
        "3️⃣ <b>⚡ ᴀᴜᴛᴏ ꜱᴛᴀʀᴛ:</b> ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ ᴋᴇ ᴛᴜʀᴀɴᴛ ʙᴀᴀᴅ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ ᴀᴜʀ ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴀᴜᴛᴏ-ꜱᴛᴀʀᴛ ʜᴏ ᴊᴀᴛɪ ʜᴀɪɴ.\n"
        "4️⃣ <b>🔮 ɢᴏᴅ-𝟰 ʟᴏɢɪᴄ:</b> ꜰɪxᴇᴅ 𝟭/𝟰 ʟᴠʟ ʀᴇᴄᴏᴠᴇʀʏ ꜱʏꜱᴛᴇᴍ (ʟᴠʟ 𝟯 &amp; 𝟰 ʜɪɢʜ-ʟᴏᴄᴋ ɢᴜᴀʀᴅ).\n\n"
        "⌨️ <b>ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        "• /start — ᴍᴀɪɴ ᴍᴇɴᴜ\n"
        "• /plans — ʙᴜʏ ɴᴇᴡ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ\n"
        "• /myplan — ᴄʜᴇᴄᴋ ᴠɪᴘ ᴛɪᴍᴇ ʟᴇꜰᴛ\n"
        "• /mode — ꜱᴡɪᴛᴄʜ 𝟭 ᴍɪɴ / 𝟯𝟬 ꜱᴇᴄ\n"
        "• /stop — ᴘᴀᴜꜱᴇ ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ\n"
        "• /stats — ᴡɪɴ/ʟᴏꜱꜱ ʀᴇᴘᴏʀᴛ\n"
        f"• ꜱᴜᴘᴘᴏʀᴛ: @{OWNER_USERNAME}\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "🔗 𝗕𝗬: PIYUSHxVOID"
    )


def admin_panel_message() -> str:
    total_u, pend_c, live_c, exp_c, upi = get_panel_counts()
    return (
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "👑 <b>ᴏᴡɴᴇʀ ᴀᴅᴍɪɴ ᴄᴏɴᴛʀᴏʟ ᴘᴀɴᴇʟ</b>\n\n"
        f"👥 <b>ᴛᴏᴛᴀʟ ᴜꜱᴇʀꜱ:</b> {bold_num(total_u)}\n"
        f"⏳ <b>ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ʀᴇǫᴜᴇꜱᴛꜱ:</b> {bold_num(pend_c)}\n"
        f"🟢 <b>ʟɪᴠᴇ ᴠɪᴘ ᴜꜱᴇʀꜱ:</b> {bold_num(live_c)}\n"
        f"🔴 <b>ᴇxᴘɪʀʏ ᴜꜱᴇʀꜱ:</b> {bold_num(exp_c)}\n"
        f"🏦 <b>ᴀᴄᴛɪᴠᴇ ᴜᴘɪ:</b> <code>{html.escape(upi)}</code>\n"
        f"🔐 <b>ʟᴏᴄᴋᴇᴅ ᴏᴡɴᴇʀ ɪᴅ:</b> <code>{OWNER_ID}</code>\n\n"
        "⌨️ <b>ǫᴜɪᴄᴋ ᴄᴏᴍᴍᴀɴᴅꜱ:</b>\n"
        "• /customsub <code>USER_ID 2h</code> <i>(30m / 2h / 5d / 30d)</i>\n"
        "• /removevip <code>USER_ID</code>\n"
        "• /setupi <code>8839433436@fam</code>\n"
        "• /apicheck <i>(ᴛᴇꜱᴛ ʟɪᴠᴇ ᴡɪɴɢᴏ ꜰᴇᴇᴅ)</i>\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "👇 <i>ꜱᴇʟᴇᴄᴛ ᴀ ᴍᴀɴᴀɢᴇᴍᴇɴᴛ ꜱᴇᴄᴛɪᴏɴ ʙᴇʟᴏᴡ:</i>"
    )


# =============================================================================
# INLINE KEYBOARDS
# =============================================================================
def welcome_keyboard():
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("🚀 𝗦𝗧𝗔𝗥𝗧", callback_data="apex:start"),
        types.InlineKeyboardButton("❓ 𝗛𝗘𝗟𝗣", callback_data="apex:help"),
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
        types.InlineKeyboardButton("❓ 𝗛𝗘𝗟𝗣", callback_data="apex:help"),
        types.InlineKeyboardButton("🏠 𝗠𝗘𝗡𝗨", callback_data="apex:menu"),
    )
    return kb


def checkout_keyboard(plan_key: str):
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(types.InlineKeyboardButton("🧾 𝗦𝗨𝗕𝗠𝗜𝗧 𝗨𝗧𝗥 𝗡𝗨𝗠𝗕𝗘𝗥", callback_data=f"utr:{plan_key}"))
    kb.add(
        types.InlineKeyboardButton("💬 𝗖𝗢𝗡𝗧𝗔𝗖𝗧 𝗢𝗪𝗡𝗘𝗥", url=f"https://t.me/{OWNER_USERNAME}"),
        types.InlineKeyboardButton("⬅️ 𝗖𝗛𝗔𝗡𝗚𝗘 𝗣𝗟𝗔𝗡", callback_data="apex:plans"),
    )
    return kb


def active_keyboard(mode: str):
    alt_mode = "30S" if mode == "1M" else "1M"
    alt_label = "⚡ 𝟯𝟬 ꜱᴇᴄ" if alt_mode == "30S" else "⚡ 𝟭 ᴍɪɴ"
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton("⏹️ 𝗦𝗧𝗢𝗣", callback_data="apex:stop"),
        types.InlineKeyboardButton(f"🔄 {alt_label}", callback_data=f"apex:mode:{alt_mode}"),
    )
    kb.add(
        types.InlineKeyboardButton("📊 𝗦𝗧𝗔𝗧𝗦", callback_data="apex:stats"),
        types.InlineKeyboardButton("💎 𝗠𝗬 𝗣𝗟𝗔𝗡", callback_data="apex:myplan"),
    )
    return kb


def help_keyboard(is_active: bool):
    kb = types.InlineKeyboardMarkup(row_width=2)
    if is_active:
        kb.add(
            types.InlineKeyboardButton("⏹️ 𝗦𝗧𝗢𝗣", callback_data="apex:stop"),
            types.InlineKeyboardButton("📊 𝗦𝗧𝗔𝗧𝗦", callback_data="apex:stats"),
        )
    else:
        kb.add(
            types.InlineKeyboardButton("🚀 𝗦𝗧𝗔𝗥𝗧", callback_data="apex:start"),
            types.InlineKeyboardButton("🏠 𝗠𝗘𝗡𝗨", callback_data="apex:menu"),
        )
    return kb


def admin_panel_keyboard():
    _, pend_c, live_c, exp_c, _ = get_panel_counts()
    kb = types.InlineKeyboardMarkup(row_width=2)
    kb.add(
        types.InlineKeyboardButton(f"⏳ 𝗣𝗘𝗡𝗗𝗜𝗡𝗚 ({pend_c})", callback_data="adm:pending"),
        types.InlineKeyboardButton(f"🟢 𝗟𝗜𝗩𝗘 𝗨𝗦𝗘𝗥𝗦 ({live_c})", callback_data="adm:live"),
    )
    kb.add(
        types.InlineKeyboardButton(f"🔴 𝗘𝗫𝗣𝗜𝗥𝗬 ({exp_c})", callback_data="adm:expired"),
        types.InlineKeyboardButton("✨ 𝗖𝗨𝗦𝗧𝗢𝗠 𝗦𝗨𝗕", callback_data="adm:custom"),
    )
    kb.add(
        types.InlineKeyboardButton("🏦 𝗖𝗛𝗔𝗡𝗚𝗘 𝗨𝗣𝗜", callback_data="adm:upi"),
        types.InlineKeyboardButton("🔄 𝗥𝗘𝗙𝗥𝗘𝗦𝗛", callback_data="adm:panel"),
    )
    kb.add(types.InlineKeyboardButton("🚀 𝗦𝗧𝗔𝗥𝗧 𝗠𝗬 𝗦𝗜𝗚𝗡𝗔𝗟𝗦", callback_data="apex:start"))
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
# S4 APEX GOD-4 ENGINE (FIXED 4-LEVEL ESCALATION + REGIME RECOVERY LOCK)
# =============================================================================
def _flip(side: str) -> str:
    return "SMALL" if side == "BIG" else "BIG"


class S4ApexEngine:
    """
    GOD-4 Fixed 4-Level Escalation Engine:
    - Level 1 (Probe)      : Live 7-draw recency-weighted backtest across 7 specialized regime
                             detectors (DRAGON, CHOP, BLOCK2, MIRROR2, ECHO3, BALANCE, KALMAN)
                             plus Streak-Lock override when >= 3 identical sides appear.
    - Level 2 (Re-Align)   : Anti-Repeat Breakout Guard — never blindly repeats the exact side
                             that just missed unless a >=3 Dragon streak is active.
    - Level 3 (High-Lock)  : Heavy-weight Top-3 consensus + active board structure lock
                             (Dragon streak vs Chop wave vs 2x2 double block).
    - Level 4 (Apex Guard) : Hard 4-Level Cap — locks onto dominant board pattern + Kalman
                             convergence for maximum recovery probability on Step 3 & 4, then
                             resets cleanly back to 1/4 Lvl.
    """

    def __init__(self):
        self.loss_streak = 0
        self.last_pred_side = None
        self.last_bot_name = "GOD4"
        self.bot_ewma = {
            "DRAGON": 0.56,
            "CHOP": 0.56,
            "BLOCK2": 0.55,
            "MIRROR2": 0.54,
            "ECHO3": 0.53,
            "BALANCE": 0.54,
            "KALMAN": 0.57,
        }
        self.last_bot_preds = {}

    def _kalman_next(self, nums) -> float:
        length = min(10, len(nums))
        x_est, p_err, vel = 4.5, 4.0, 0.0
        for i in range(length - 1, -1, -1):
            x_pred = x_est + vel * 0.35
            p_pred = p_err + 0.65
            k_gain = p_pred / (p_pred + 2.1)
            innov = nums[i] - x_pred
            x_est = x_pred + k_gain * innov
            vel = (vel * 0.58) + (innov * 0.42)
            p_err = (1.0 - k_gain) * p_pred
        return x_est + vel * 0.32

    def _run_bots(self, nums_ctx):
        sides = ["BIG" if n >= 5 else "SMALL" for n in nums_ctx]
        s0 = sides[0]
        s1 = sides[1] if len(sides) > 1 else s0
        s2 = sides[2] if len(sides) > 2 else s1

        # 1. DRAGON: Follow latest side / streak momentum
        b_dragon = s0

        # 2. CHOP: Strict alternation (Zig-Zag)
        b_chop = _flip(s0)

        # 3. BLOCK2: 2x2 double-block rhythm (BBSS / SSBB)
        b_block2 = _flip(s0) if s0 == s1 else s0

        # 4. MIRROR2: 2-step lag echo
        b_mirror2 = s1

        # 5. ECHO3: 3-step lag echo
        b_echo3 = s2

        # 6. BALANCE: Mean-reversion on last 6 draws
        win6 = sides[:6]
        big6 = sum(1 for x in win6 if x == "BIG")
        b_balance = "BIG" if big6 <= (len(win6) - big6) else "SMALL"

        # 7. KALMAN: 1D Kalman state + velocity filter
        k_val = self._kalman_next(nums_ctx)
        b_kalman = "BIG" if k_val >= 4.5 else "SMALL"

        return {
            "DRAGON": b_dragon,
            "CHOP": b_chop,
            "BLOCK2": b_block2,
            "MIRROR2": b_mirror2,
            "ECHO3": b_echo3,
            "BALANCE": b_balance,
            "KALMAN": b_kalman,
        }

    def update_weights(self, actual_num: int):
        actual_side = "BIG" if actual_num >= 5 else "SMALL"

        if self.last_bot_preds:
            for name, guess in self.last_bot_preds.items():
                hit = 1.0 if guess == actual_side else 0.0
                self.bot_ewma[name] = round(0.68 * self.bot_ewma[name] + 0.32 * hit, 4)

        if self.last_pred_side is not None:
            if self.last_pred_side == actual_side:
                self.loss_streak = 0
            else:
                self.loss_streak = (self.loss_streak + 1) % MAX_LEVEL

    def predict(self, nums, next_period: str, current_level: int = 1):
        sides = ["BIG" if n >= 5 else "SMALL" for n in nums]
        eval_rounds = min(7, max(1, len(nums) - 4))
        win_counts = {k: 0.0 for k in self.bot_ewma}

        total_weight = 0.0
        for r in range(eval_rounds):
            w = 1.4 - (r * 0.12)
            total_weight += w
            actual_side = sides[r]
            ctx = nums[r + 1:]
            if len(ctx) < 3:
                continue
            preds = self._run_bots(ctx)
            for name, guess in preds.items():
                if guess == actual_side:
                    win_counts[name] += w

        curr_preds = self._run_bots(nums)
        self.last_bot_preds = curr_preds

        ranked = []
        for name in self.bot_ewma:
            recent_acc = (win_counts[name] / total_weight) if total_weight > 0 else 0.5
            blended = 0.72 * recent_acc + 0.28 * self.bot_ewma[name]
            ranked.append((blended, name, curr_preds[name]))
            if recent_acc <= 0.25:
                ranked.append((1.0 - blended, f"!{name}", _flip(curr_preds[name])))

        ranked.sort(key=lambda x: x[0], reverse=True)
        _, best_bot, chosen_side = ranked[0]

        run_len = 1
        for s in sides[1:7]:
            if s == sides[0]:
                run_len += 1
            else:
                break

        chop_len = 1
        for idx in range(1, min(7, len(sides))):
            if sides[idx] != sides[idx - 1]:
                chop_len += 1
            else:
                break

        lvl = max(1, min(MAX_LEVEL, int(current_level or (self.loss_streak + 1))))

        if lvl == 1:
            if run_len >= 3:
                chosen_side = sides[0]
                best_bot = f"DRAGONx{run_len}"
            elif chop_len >= 4:
                chosen_side = _flip(sides[0])
                best_bot = f"CHOPx{chop_len}"

        elif lvl == 2:
            if run_len >= 3:
                chosen_side = sides[0]
                best_bot = f"L2_DRAGONx{run_len}"
            elif chop_len >= 3:
                chosen_side = _flip(sides[0])
                best_bot = f"L2_CHOPx{chop_len}"
            elif self.last_pred_side and chosen_side == self.last_pred_side and len(ranked) > 1:
                for _, bname, bside in ranked:
                    if bside != self.last_pred_side:
                        chosen_side = bside
                        best_bot = f"L2_{bname}"
                        break

        elif lvl == 3:
            if run_len >= 3:
                chosen_side = sides[0]
                best_bot = f"GOD3_DRAGONx{run_len}"
            elif chop_len >= 3:
                chosen_side = _flip(sides[0])
                best_bot = f"GOD3_CHOPx{chop_len}"
            else:
                top3 = ranked[:3]
                big_w = sum(sc for sc, _, sd in top3 if sd == "BIG")
                sml_w = sum(sc for sc, _, sd in top3 if sd == "SMALL")
                chosen_side = "BIG" if big_w >= sml_w else "SMALL"
                best_bot = f"GOD3_{top3[0][1]}"

        else:
            if run_len >= 2:
                chosen_side = sides[0]
                best_bot = f"GOD4_LOCK_DRAGONx{run_len}"
            elif chop_len >= 3:
                chosen_side = _flip(sides[0])
                best_bot = f"GOD4_LOCK_CHOPx{chop_len}"
            else:
                big_w = sum(sc for sc, _, sd in ranked[:5] if sd == "BIG")
                sml_w = sum(sc for sc, _, sd in ranked[:5] if sd == "SMALL")
                if abs(big_w - sml_w) < 0.08:
                    chosen_side = curr_preds["KALMAN"]
                else:
                    chosen_side = "BIG" if big_w > sml_w else "SMALL"
                best_bot = "GOD4_APEX"

        self.last_pred_side = chosen_side
        self.last_bot_name = best_bot or "GOD4"

        zone = [5, 6, 7, 8, 9] if chosen_side == "BIG" else [0, 1, 2, 3, 4]
        recent = list(nums[:10])
        k_next = self._kalman_next(nums)
        p_tail = int(next_period[-3:]) if next_period[-3:].isdigit() else 0

        best_digit = zone[0]
        best_score = -1e9
        for d in zone:
            gap = recent.index(d) if d in recent else 12
            if recent and d == recent[0]:
                gap -= 6
            k_prox = 1.0 / (1.0 + abs(d - k_next))
            phase = math.cos((d * 1.618 + p_tail * 0.41)) * 0.25
            sc = (gap * 0.55) + (k_prox * 2.0) + phase
            if sc > best_score:
                best_score = sc
                best_digit = d

        return chosen_side, best_digit


# =============================================================================
# LIVE FEED, AUTO-PREDICTION SESSIONS & AUTO-EXPIRY WATCHER
# =============================================================================
STATE_LOCK = threading.Lock()
SUBSCRIBERS = {}
USER_INPUT = {}
ENGINES = {"1M": S4ApexEngine(), "30S": S4ApexEngine()}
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
    nums = [int(x.get("number", x.get("openNum", 0))) for x in items[:10]]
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
                            "pageSize": 10,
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
            "⏳ <b>ꜱʏɴᴄɪɴɢ ʟɪᴠᴇ ᴡɪɴɢᴏ ꜱᴇʀᴠᴇʀ...</b>\n<i>ᴀᴜᴛᴏ-ᴘʀᴇᴅɪᴄᴛɪᴏɴ ᴡɪʟʟ ᴀʀʀɪᴠᴇ ᴀᴜᴛᴏᴍᴀᴛɪᴄᴀʟʟʏ ɪɴ ᴀ ꜰᴇᴡ ꜱᴇᴄᴏɴᴅꜱ!</i>",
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
        side, digit = engine.predict(feed["nums"], feed["next_issue"], current_level=start_lvl)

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

    card = build_prediction_card(mode, feed["next_issue"], side, digit, start_lvl)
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
    log.info("S4 APEX GOD-4 Live Watcher & Auto-Expiry Monitor started.")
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

                    active_lvls = [
                        (
                            s.get("level", 1) + 1
                            if (
                                s.get("pred_period") == feed["issue"]
                                and s.get("pred_side") != actual_size
                                and s.get("pred_digit") != actual_num
                            )
                            else 1
                        )
                        for s in SUBSCRIBERS.values()
                        if s.get("active") and s.get("mode") == mode
                    ]
                    max_next_lvl = max(active_lvls) if active_lvls else 1
                    if max_next_lvl > MAX_LEVEL:
                        max_next_lvl = 1

                    next_side, next_digit = engine.predict(
                        feed["nums"], feed["next_issue"], current_level=max_next_lvl
                    )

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

                    new_level = sess["level"]

                    if sess.get("pred_period") == feed["issue"]:
                        is_exact = (sess["pred_digit"] == actual_num)
                        is_win = (sess["pred_side"] == actual_size) or is_exact

                        res_card = build_result_card(
                            period=feed["issue"],
                            pred_side=sess["pred_side"],
                            pred_num=sess["pred_digit"],
                            actual_num=actual_num,
                            level=sess["level"],
                            is_win=is_win,
                            is_exact=is_exact,
                        )
                        try:
                            bot.send_message(cid, res_card)
                        except Exception as send_err:
                            log.warning("Result send failed for %s: %s", cid, send_err)

                        with STATE_LOCK:
                            live_sess = SUBSCRIBERS.get(cid)
                            if live_sess:
                                if is_exact:
                                    live_sess["exact"] += 1
                                if is_win:
                                    live_sess["wins"] += 1
                                    live_sess["streak"] += 1
                                    if live_sess["streak"] > live_sess["best_streak"]:
                                        live_sess["best_streak"] = live_sess["streak"]
                                    new_level = 1
                                else:
                                    live_sess["losses"] += 1
                                    live_sess["streak"] = 0
                                    new_level = live_sess["level"] + 1 if live_sess["level"] < MAX_LEVEL else 1
                                live_sess["level"] = new_level

                    with STATE_LOCK:
                        live_sess = SUBSCRIBERS.get(cid)
                        if not live_sess or not live_sess.get("active") or live_sess.get("mode") != mode:
                            continue
                        live_sess["last_issue"] = feed["issue"]
                        live_sess["pred_period"] = feed["next_issue"]
                        live_sess["pred_side"] = next_side
                        live_sess["pred_digit"] = next_digit
                        lvl_to_send = live_sess["level"]

                    card = build_prediction_card(mode, feed["next_issue"], next_side, next_digit, lvl_to_send)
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
        f"⏳ <b>ɢᴇɴᴇʀᴀᴛɪɴɢ ₹{bold_num(p['price'])} ᴀᴜᴛᴏ-ᴀᴍᴏᴜɴᴛ ᴜᴘɪ ǫʀ...</b>",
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
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "⏳ <b>ᴜᴛʀ ꜱᴜʙᴍɪᴛᴛᴇᴅ — ᴘᴇɴᴅɪɴɢ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ</b>\n\n"
        f"🆔 <b>ʀᴇǫ ɪᴅ:</b> <code>{oid}</code>\n"
        f"📦 <b>ᴘʟᴀɴ:</b> {p['title']} (₹{bold_num(p['price'])})\n"
        f"🧾 <b>ᴜᴛʀ:</b> <code>{rec['utr']}</code>\n\n"
        "🚀 <i>ᴀᴅᴍɪɴ ᴀᴘᴘʀᴏᴠᴀʟ ᴍɪʟᴛᴇ ʜɪ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ ʜᴏɢᴀ ᴀᴜʀ ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴀᴜᴛᴏᴍᴀᴛɪᴄ ꜱᴛᴀʀᴛ ʜᴏ ᴊᴀʏᴇɴɢɪ!</i>\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "🔗 𝗕𝗬: PIYUSHxVOID",
    )

    admin_kb = types.InlineKeyboardMarkup(row_width=2)
    admin_kb.add(
        types.InlineKeyboardButton(f"✅ Approve {oid}", callback_data=f"adm:ok:{oid}"),
        types.InlineKeyboardButton(f"❌ Reject {oid}", callback_data=f"adm:no:{oid}"),
    )
    admin_kb.add(types.InlineKeyboardButton("⏳ Open Pending Panel", callback_data="adm:pending"))

    alert_text = (
        "🔔 <b>ɴᴇᴡ ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ᴘᴀʏᴍᴇɴᴛ</b>\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"🆔 <b>ʀᴇǫ ɪᴅ:</b> <code>{oid}</code>\n"
        f"👤 <b>ᴜꜱᴇʀ:</b> {html.escape(rec['name'])} ({uname_disp})\n"
        f"🪪 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{rec['user_id']}</code>\n"
        f"📦 <b>ᴘʟᴀɴ:</b> {p['title']} — <b>₹{bold_num(p['price'])}</b>\n"
        f"🧾 <b>ᴜᴛʀ:</b> <code>{rec['utr']}</code>\n"
        f"🕒 <b>ᴛɪᴍᴇ:</b> {format_time_ist(rec['created_at'])}"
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
        f"👤 ᴜꜱᴇʀ: <code>{target_uid}</code> ({html.escape(rec['name'])})\n"
        f"📦 ᴘʟᴀɴ: {p['title']} (₹{bold_num(p['price'])})\n"
        f"🧾 ᴜᴛʀ: <code>{rec['utr']}</code>\n"
        f"📅 ᴇxᴘɪʀᴇꜱ: {format_time_ist(expiry)}\n"
        "🚀 <i>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ &amp; ᴀᴜᴛᴏ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ꜱᴛᴀʀᴛᴇᴅ!</i>",
        reply_markup=admin_panel_keyboard(),
    )

    try:
        bot.send_message(
            target_cid,
            "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
            "➖➖➖➖➖➖➖➖➖➖➖➖\n"
            "🎉 <b>ᴘᴀʏᴍᴇɴᴛ ᴀᴘᴘʀᴏᴠᴇᴅ — ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ!</b>\n\n"
            f"📦 <b>ᴘʟᴀɴ:</b> {p['title']} (₹{bold_num(p['price'])})\n"
            f"🧾 <b>ᴜᴛʀ:</b> <code>{rec['utr']}</code>\n"
            f"⏳ <b>ᴠᴀʟɪᴅ ꜰᴏʀ:</b> {format_remaining(expiry)}\n"
            f"📅 <b>ᴇxᴘɪʀᴇꜱ:</b> {format_time_ist(expiry)}\n"
            "➖➖➖➖➖➖➖➖➖➖➖➖\n"
            "🚀 <i>ᴀᴜᴛᴏᴍᴀᴛɪᴄ ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ꜱᴛᴀʀᴛɪɴɢ ɴᴏᴡ...</i>\n"
            "🔗 𝗕𝗬: PIYUSHxVOID",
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
            "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
            "➖➖➖➖➖➖➖➖➖➖➖➖\n"
            f"❌ <b>ᴜᴛʀ ᴠᴇʀɪꜰɪᴄᴀᴛɪᴏɴ ʀᴇᴊᴇᴄᴛᴇᴅ</b> (<code>{rec['utr']}</code>)\n"
            f"<i>ᴘʟᴇᴀꜱᴇ ᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘᴀʏᴍᴇɴᴛ ᴏʀ ᴄᴏɴᴛᴀᴄᴛ @{OWNER_USERNAME}.</i>\n"
            "🔗 𝗕𝗬: PIYUSHxVOID",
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
            "⏳ <b>ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ᴜꜱᴇʀꜱ (𝟬)</b>\n\n<i>ɴᴏ ᴘᴇɴᴅɪɴɢ ᴘᴀʏᴍᴇɴᴛ ʀᴇǫᴜᴇꜱᴛꜱ ʀɪɢʜᴛ ɴᴏᴡ.</i>",
            reply_markup=kb,
        )
        return

    lines = [f"⏳ <b>ᴘᴇɴᴅɪɴɢ ᴜᴛʀ ᴜꜱᴇʀꜱ ({bold_num(len(items))})</b>", "➖➖➖➖➖➖➖➖➖➖➖➖"]
    kb = types.InlineKeyboardMarkup(row_width=2)

    for rec in items[:10]:
        p = PLANS.get(rec["plan_key"], PLANS["1d"])
        uname = f"@{rec['username']}" if rec.get("username") else "NoUser"
        oid = rec["order_id"]
        lines.append(
            f"🆔 <code>{oid}</code> | 👤 {html.escape(rec['name'])} ({uname})\n"
            f"🪪 <code>{rec['user_id']}</code> | 📦 {p['title']} (₹{bold_num(rec['price'])})\n"
            f"🧾 ᴜᴛʀ: <code>{rec['utr']}</code>\n"
            "────────────"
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

    lines = [f"🟢 <b>ʟɪᴠᴇ ᴠɪᴘ ᴜꜱᴇʀꜱ ({bold_num(len(live_rows))})</b>", "➖➖➖➖➖➖➖➖➖➖➖➖"]
    with STATE_LOCK:
        active_cids = {cid for cid, s in SUBSCRIBERS.items() if s.get("active")}

    for uid, v in live_rows[:25]:
        cid = int(v.get("chat_id", uid))
        sig_state = "📡 ʟɪᴠᴇ" if cid in active_cids else "⏸️ ᴘᴀᴜꜱᴇᴅ"
        uname = f"@{v['username']}" if v.get("username") else ""
        lines.append(
            f"• <code>{uid}</code> {html.escape(v.get('name', 'User'))} {uname}\n"
            f"  📦 {v.get('plan_label', 'ᴠɪᴘ')} | ⏳ {format_remaining(v['expires_at'])} | {sig_state}"
        )
    lines.append("➖➖➖➖➖➖➖➖➖➖➖➖")
    lines.append("<i>ᴛᴏ ʀᴇᴍᴏᴠᴇ:</i> <code>/removevip USER_ID</code>")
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

    lines = [f"🔴 <b>ᴇxᴘɪʀʏ ᴜꜱᴇʀꜱ ({bold_num(len(exp_rows))})</b>", "➖➖➖➖➖➖➖➖➖➖➖➖"]
    for uid, v in exp_rows[:25]:
        uname = f"@{v['username']}" if v.get("username") else ""
        lines.append(
            f"• <code>{uid}</code> {html.escape(v.get('name', 'User'))} {uname}\n"
            f"  📦 {v.get('plan_label', 'ᴠɪᴘ')} | ⌛ ᴇxᴘɪʀᴇᴅ: {format_time_ist(v['expires_at'])}"
        )
    lines.append("➖➖➖➖➖➖➖➖➖➖➖➖")
    lines.append("<i>ᴛᴏ ʀᴇɴᴇᴡ:</i> <code>/customsub USER_ID 1d</code>")
    bot.send_message(chat_id, "\n".join(lines), reply_markup=kb)


def apply_custom_subscription(admin_chat_id: int, target_uid: int, dur_str: str):
    seconds, label = parse_custom_duration(dur_str)
    if not seconds:
        bot.send_message(
            admin_chat_id,
            "❌ <b>ɪɴᴠᴀʟɪᴅ ᴅᴜʀᴀᴛɪᴏɴ!</b> ᴜꜱᴇ ꜰᴏʀᴍᴀᴛ ʟɪᴋᴇ <code>30m</code>, <code>2h</code>, <code>5d</code>, <code>30d</code>.",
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
        f"✅ <b>ᴄᴜꜱᴛᴏᴍ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴀᴄᴛɪᴠᴀᴛᴇᴅ!</b>\n"
        f"🪪 <b>ᴜꜱᴇʀ ɪᴅ:</b> <code>{target_uid}</code>\n"
        f"⏳ <b>ᴅᴜʀᴀᴛɪᴏɴ:</b> {label}\n"
        f"📅 <b>ᴇxᴘɪʀᴇꜱ:</b> {format_time_ist(expiry)}\n"
        "🚀 <i>ᴀᴜᴛᴏ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ꜱᴛᴀʀᴛᴇᴅ ꜰᴏʀ ᴜꜱᴇʀ!</i>",
        reply_markup=admin_panel_keyboard(),
    )

    try:
        bot.send_message(
            target_uid,
            "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
            "➖➖➖➖➖➖➖➖➖➖➖➖\n"
            "🎉 <b>ᴠɪᴘ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ — ᴀᴄᴛɪᴠᴀᴛᴇᴅ ʙʏ ᴀᴅᴍɪɴ!</b>\n\n"
            f"📦 <b>ᴘʟᴀɴ:</b> ᴄᴜꜱᴛᴏᴍ {label}\n"
            f"⏳ <b>ᴛɪᴍᴇ ʟᴇꜰᴛ:</b> {format_remaining(expiry)}\n"
            f"📅 <b>ᴇxᴘɪʀᴇꜱ:</b> {format_time_ist(expiry)}\n"
            "➖➖➖➖➖➖➖➖➖➖➖➖\n"
            "🚀 <i>ᴀᴜᴛᴏᴍᴀᴛɪᴄ ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ꜱᴛᴀʀᴛɪɴɢ ɴᴏᴡ...</i>\n"
            "🔗 𝗕𝗬: PIYUSHxVOID",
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
        "§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "💎 <b>ʏᴏᴜʀ ᴀᴄᴛɪᴠᴇ ᴠɪᴘ ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ</b>\n\n"
        f"📦 <b>ᴘʟᴀɴ:</b> {vip.get('plan_label', 'ᴠɪᴘ')}\n"
        f"⏳ <b>ᴛɪᴍᴇ ʟᴇꜰᴛ:</b> {format_remaining(vip['expires_at'])}\n"
        f"📅 <b>ᴇxᴘɪʀᴇꜱ:</b> {format_time_ist(vip['expires_at'])}\n"
        "➖➖➖➖➖➖➖➖➖➖➖➖\n"
        "🔗 𝗕𝗬: PIYUSHxVOID"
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
        "⏹️ <b>ʟɪᴠᴇ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ᴘᴀᴜꜱᴇᴅ.</b>\n<i>ᴛᴀᴘ 𝗦𝗧𝗔𝗥𝗧 ᴀɴʏᴛɪᴍᴇ ᴛᴏ ʀᴇꜱᴜᴍᴇ.</i>",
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
    total = w + l
    acc = round((w / total) * 100) if total > 0 else 0
    stats_text = (
        f"§࿐ 𝗣𝗜𝗬𝗨𝗦𝗛 𝗦𝟰 𝗔𝗣𝗘𝗫 ♞ᴮᴼˢˢ\n"
        f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"📊 <b>ʟɪᴠᴇ ꜱᴇꜱꜱɪᴏɴ ꜱᴛᴀᴛꜱ</b>\n\n"
        f"⚡ ᴍᴏᴅᴇ: {format_mode_label(mode)}\n"
        f"✅ ᴡɪɴꜱ: {bold_num(w)}  |  ❌ ʟᴏꜱꜱᴇꜱ: {bold_num(l)}\n"
        f"👑 ᴇxᴀᴄᴛ ɴᴜᴍʙᴇʀ ʜɪᴛꜱ: {bold_num(ex)}\n"
        f"🔥 ꜱᴛʀᴇᴀᴋ: {bold_num(st)} (ʙᴇꜱᴛ: {bold_num(bst)})\n"
        f"🎯 ᴀᴄᴄᴜʀᴀᴄʏ: {bold_num(acc)}%\n"
        f"🔮 ᴄᴜʀʀᴇɴᴛ ʟᴠʟ: {bold_num(lvl)}/{bold_num(MAX_LEVEL)} ʟᴠʟ\n"
        f"💎 ᴠɪᴘ ʟᴇꜰᴛ: {vtxt}\n"
        f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"🔗 𝗕𝗬: PIYUSHxVOID"
    )
    kb = active_keyboard(mode) if active else welcome_keyboard()
    bot.send_message(chat_id, stats_text, reply_markup=kb)


# =============================================================================
# EXCLUSIVE OWNER ADMIN COMMANDS (STRICTLY USER ID 8643301899 ONLY)
# =============================================================================
@bot.message_handler(commands=["admin"])
def cmd_admin(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b> ᴛʜɪꜱ ᴀᴅᴍɪɴ ᴘᴀɴᴇʟ ɪꜱ ʟᴏᴄᴋᴇᴅ ᴛᴏ ᴛʜᴇ ᴏᴡɴᴇʀ ᴏɴʟʏ.")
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
        bot.reply_to(message, "ᴜꜱᴀɢᴇ: <code>/customsub USER_ID 2h</code> <i>(e.g. 30m, 1h, 1d, 7d, 30d)</i>")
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
    bot.reply_to(message, f"{'✅ ᴠɪᴘ ʀᴇᴠᴏᴋᴇᴅ & ᴍᴏᴠᴇᴅ ᴛᴏ ᴇxᴘɪʀʏ' if ok else 'ℹ️ ᴜꜱᴇʀ ɴᴏᴛ ꜰᴏᴜɴᴅ'}: <code>{target_uid}</code>")


@bot.message_handler(commands=["apicheck"])
def cmd_apicheck(message):
    if not is_admin(message.from_user.id):
        bot.reply_to(message, "🔒 <b>ᴀᴄᴄᴇꜱꜱ ᴅᴇɴɪᴇᴅ!</b>")
        return
    wait = bot.reply_to(message, "🔍 <b>ᴛᴇꜱᴛɪɴɢ ᴡɪɴɢᴏ ᴀᴘɪ ᴄᴏɴɴᴇᴄᴛɪᴏɴ...</b>")
    f1 = fetch_wingo_history("1M")
    status_1m = f"✅ OK (Period {f1['next_issue']})" if f1 else f"❌ {html.escape(LAST_API_ERROR['1M'])}"
    bot.edit_message_text(
        f"📡 <b>ᴡɪɴɢᴏ ᴀᴘɪ ᴅɪᴀɢɴᴏꜱᴛɪᴄ</b>\n"
        f"➖➖➖➖➖➖➖➖➖➖➖➖\n"
        f"⚡ <b>1M Feed:</b> {status_1m}",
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
            f"⚡ <b>ꜱᴜʙꜱᴄʀɪᴘᴛɪᴏɴ ᴏɴ — ꜱᴛᴀʀᴛɪɴɢ ᴀᴜᴛᴏ ᴘʀᴇᴅɪᴄᴛɪᴏɴꜱ ({format_mode_label(mode)})...</b>",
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
                "<i>(ʏᴏᴜ ᴄᴀɴ ꜱᴇɴᴅ ᴜᴛʀ ᴛᴇxᴛ ᴏʀ ꜱᴄʀᴇᴇɴꜱʜᴏᴛ ᴡɪᴛʜ ᴜᴛʀ ɪɴ ᴄᴀᴘᴛɪᴏɴ)</i>",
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
            "⏹️ <b>ʟɪᴠᴇ ꜱɪɢɴᴀʟꜱ ᴘᴀᴜꜱᴇᴅ.</b>\n<i>ᴛᴀᴘ 𝗦𝗧𝗔𝗥𝗧 ᴛᴏ ʀᴇꜱᴜᴍᴇ ᴀɴʏᴛɪᴍᴇ.</i>",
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
            "🪪 ꜱᴇɴᴅ ᴛʜᴇ <b>ᴜꜱᴇʀ ɪᴅ</b> ʏᴏᴜ ᴡᴀɴᴛ ᴛᴏ ᴀᴄᴛɪᴠᴀᴛᴇ:\n"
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
# PHOTO & TEXT HANDLERS (UTR SUBMISSION & ADMIN INTERACTIVE INPUTS)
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

    print("=" * 54)
    print("🚀 PIYUSH S4 APEX GOD-4 VIP Bot (Fixed 4-Lvl + QR + UTR)")
    print(f"🔐 Locked Owner Admin ID : {OWNER_ID}")
    print(f"🏦 Active UPI ID         : {DB.get('upi_id', DEFAULT_UPI_ID)}")
    try:
        me = bot.get_me()
        print(f"🤖 Bot Username          : @{me.username}")
    except Exception as e:
        print(f"⚠️ Could not fetch bot info: {e}")
    print("=" * 54)

    while True:
        try:
            bot.infinity_polling(timeout=25, long_polling_timeout=25)
        except Exception as e:
            log.error("Polling error: %s", e)
            time.sleep(3)


if __name__ == "__main__":
    main()