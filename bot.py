import json
import os
import math
import re
import requests
import pandas as pd
import jdatetime
from datetime import datetime, timedelta, timezone
import warnings
import time
from concurrent.futures import ThreadPoolExecutor

warnings.filterwarnings('ignore')

SELL_BOT_TOKEN = os.environ.get("SELL_BOT_TOKEN") or ""
BUY_BOT_TOKEN = os.environ.get("BUY_BOT_TOKEN") or ""
EXIT_BOT_TOKEN = os.environ.get("EXIT_BOT_TOKEN") or ""
REPORT_BOT_TOKEN = os.environ.get("REPORT_BOT_TOKEN") or ""
WEEKLY_REPORT_BOT_TOKEN = os.environ.get("WEEKLY_REPORT_BOT_TOKEN") or ""

def get_exit_token():
    """توکن خروج: اگر EXIT_BOT_TOKEN تنظیم شده باشد از آن استفاده می‌کند،
    در غیر این صورت از SELL_BOT_TOKEN (که حتماً باید تنظیم شده باشد) استفاده می‌کند."""
    return EXIT_BOT_TOKEN if EXIT_BOT_TOKEN else SELL_BOT_TOKEN

PERSONAL_ID = "114669886"
CHANNEL_EXIT_MAIN = "-1004415777827"
CHANNEL_REPORT_MAIN = "-1004304608564"
CHANNEL_REPORT_CATEGORIES = "-1004370780343"
CHANNEL_WEEKLY_REPORT = "-1004462143665"
CHANNEL_WEEKLY_REPORT_CATEGORIES = "-1004431916276"
GROUP_PAYANNAMEH = "-5009781660"

CATEGORIES = {
    "20_30": {
        "name_fa": "+20 الی 30 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003914385862",
        "entry_drop": 0.14,
        "tp_drop": 0.075,
        "stop_rise": 0.14,
        "trade_type": "short",
        "leverage": 7,
        "enabled": False
    },
    "30_40": {
        "name_fa": "+30 الی 40 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003733086854",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "40_50": {
        "name_fa": "+40 الی 50 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003945753248",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "50_60": {
        "name_fa": "+50 الی 60 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003781040656",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "60_70": {
        "name_fa": "+60 الی 70 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004379515603",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "70_80": {
        "name_fa": "+70 الی 80 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003820960180",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "80_90": {
        "name_fa": "+80 الی 90 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004310315552",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "90_100": {
        "name_fa": "+90 الی 100 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004452909288",
        "entry_drop": 0.15,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6
    },
    "100_200": {
        "name_fa": "+100 الی 200 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.25,
        "stop_rise": 0.225,
        "trade_type": "short",
        "leverage": 4
    },
    "200_300": {
        "name_fa": "+200 الی 300 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.25,
        "stop_rise": 0.225,
        "trade_type": "short",
        "leverage": 4
    },
    "300_400": {
        "name_fa": "+300 الی 400 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.25,
        "stop_rise": 0.225,
        "trade_type": "short",
        "leverage": 4
    },
    "400_plus": {
        "name_fa": "+400 % به بالا",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.25,
        "stop_rise": 0.225,
        "trade_type": "short",
        "leverage": 4
    },
    "100_plus": {
        "name_fa": "+100 % به بالا",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.25,
        "stop_rise": 0.225,
        "trade_type": "short",
        "leverage": 4
    }
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRADES_FILE = os.path.join(SCRIPT_DIR, "trades.json")
BASE_URL = 'https://api.toobit.com/quote/v1/contract/klines'
ORDERBOOK_URL = 'https://api.toobit.com/quote/v1/contract/ticker/24hr'

_TOOBIT_SYMBOL_MAP = {}

def from_toobit_symbol(raw_sym):
    """تبدیل نماد فیوچرز توبیت (BTC-SWAP-USDT) به فرمت داخلی ربات (BTC_USDT).
    نمادهای غیر فیوچرز (اسپات) را رد می‌کند."""
    s = str(raw_sym or '').strip().upper()
    if s.endswith('-SWAP-USDT'):
        return s[:-10] + '_USDT'
    return ''

def to_toobit_symbol(symbol):
    """تبدیل نماد داخلی ربات (BTC_USDT) به نماد قرارداد فیوچرز توبیت (BTC-SWAP-USDT)"""
    s = str(symbol or '').strip().upper()
    if s in _TOOBIT_SYMBOL_MAP:
        return _TOOBIT_SYMBOL_MAP[s]
    if s.endswith('-SWAP-USDT'):
        return s
    if s.endswith('_USDT'):
        return s[:-5] + '-SWAP-USDT'
    return ''

iran_time = datetime.utcnow() + timedelta(hours=3, minutes=30)
shamsi_date = jdatetime.datetime.fromgregorian(datetime=iran_time).strftime('%Y %m %d')
today_str = jdatetime.datetime.fromgregorian(datetime=iran_time).strftime('%Y/%m/%d')
time_str = iran_time.strftime('%H : %M')
current_date_str = f"{shamsi_date} ساعت {time_str} دقیقه"

def load_data():
    if os.path.exists(TRADES_FILE) and os.path.getsize(TRADES_FILE) > 0:
        with open(TRADES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_trades = [t for t in data.get('trades', []) if t.get('symbol', '').endswith('_USDT')]
            
            # برای هر symbol و دسته فقط آخرین OPEN رو نگه‌دار (تکراری‌ها حذف)
            seen_open = set()
            deduped = []
            for t in reversed(all_trades):
                if t.get('status') == 'OPEN':
                    key = (t.get('symbol', '').upper(), t.get('category_id'))
                    if key not in seen_open:
                        seen_open.add(key)
                        deduped.append(t)
                else:
                    deduped.append(t)
            deduped.reverse()
            data['trades'] = deduped
            data.setdefault('pending_cascades', {})
            return data
    return {"last_report_date": "", "trades": [], "pending_cascades": {}}

# معاملات بازی که باید یک‌بار حذف شوند: (نماد، تاریخ ورود، قیمت ورود)
BAD_OPEN_TRADES = []

# شروع تازه (درخواست کاربر): حذف معاملات باز + صفر شدن گزارش روز و هفته از این لحظه
FRESH_START_ID = "fresh_start_1405_08_12"

def remove_bad_open_trades(trades):
    """حذف معامله(های) بازِ مشخص‌شده؛ پس از حذف دیگر در فایل نمی‌مانند و تکرار نمی‌شود."""
    if not BAD_OPEN_TRADES:
        return trades
    out = []
    for t in trades:
        if t.get('status') == 'OPEN':
            sym = (t.get('symbol') or '').upper()
            day = str(t.get('open_time') or '')
            try:
                entry = float(t.get('entry') or 0)
            except Exception:
                entry = 0.0
            bad = False
            for s, d, p in BAD_OPEN_TRADES:
                if sym == s and day == d and abs(entry - p) < 1e-9:
                    bad = True
                    break
            if bad:
                print(f"removed bad open trade: {sym} {day} {entry}")
                continue
        out.append(t)
    return out

TRADES_RETENTION_DAYS = 60

def prune_old_trades(trades, retention_days=TRADES_RETENTION_DAYS):
    """حذف خودکار معاملات بسته‌شده قدیمی‌تر از retention_days روز (معاملات باز هرگز حذف نمی‌شوند)."""
    if not trades or not retention_days or retention_days <= 0:
        return trades
    cutoff_ts = iran_time.timestamp() - (retention_days * 86400)
    kept = []
    for t in trades:
        if t.get('status') == 'OPEN':
            kept.append(t)
            continue
        try:
            ref_ts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if ref_ts <= 0 or ref_ts >= cutoff_ts:
            kept.append(t)
    return kept

def save_data(data):
    if isinstance(data, dict) and isinstance(data.get('trades'), list):
        data['trades'] = prune_old_trades(data['trades'])
    with open(TRADES_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def send_telegram_message(token, chat_ids, text):
    if not token:
        return
    for chat_id in chat_ids:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": text}
        try:
            requests.post(url, json=payload, timeout=10)
        except Exception:
            pass

def send_telegram_document(token, chat_ids, file_path, caption):
    if not token:
        return
    for chat_id in chat_ids:
        url = f"https://api.telegram.org/bot{token}/sendDocument"
        try:
            with open(file_path, 'rb') as f:
                files = {'document': f}
                data = {'chat_id': chat_id, 'caption': caption}
                requests.post(url, data=data, files=files, timeout=20)
        except Exception:
            pass

def clean_symbol(symbol):
    s = symbol.replace('_USDT', '').replace('USDT', '')
    if s == '' or s == 'BTC':
        return 'BTC'
    return s

def format_volume(val):
    if val is None or pd.isna(val):
        return '0'
    if val >= 1_000_000_000:
        return f'{val / 1_000_000_000:.2f}b'
    elif val >= 1_000_000:
        return f'{val / 1_000_000:.2f}m'
    elif val >= 1_000:
        return f'{val / 1_000:.0f}k'
    else:
        return f'{int(val)}'

def round_price(val):
    if val is None or val == 0:
        return 0.0
    val_float = float(val)
    if abs(val_float) >= 1:
        return round(val_float, 4)
    exponent = math.floor(math.log10(abs(val_float)))
    leading_zeros = -exponent - 1
    decimals = leading_zeros + 4
    return round(val_float, decimals)

def drop_to_percent(drop):
    """تبدیل نسبت افت دسته به درصد تمیز برای نمایش در پیام: 0.14 → 14 و 0.075 → 7.5"""
    p = round(float(drop) * 100, 1)
    return int(p) if p % 1 == 0 else p

def fmt_price(val):
    if val is None or val == 0:
        return '0'
    try:
        val_float = float(val)
        if abs(val_float) >= 1:
            decimals = 4
        else:
            exponent = math.floor(math.log10(abs(val_float)))
            leading_zeros = -exponent - 1
            decimals = leading_zeros + 4
        return f"{val_float:.{decimals}f}".rstrip('0').rstrip('.')
    except Exception:
        return str(val)

def get_market_overview():
    """دریافت تیکر ۲۴ ساعته فقط از بازار فیوچرز (قراردادهای USDT-M) صرافی توبیت؛ بازار اسپات کاملاً حذف است."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        contracts_cache = get_contract_details()
        response = requests.get(ORDERBOOK_URL, headers=headers, timeout=20)
        data = response.json()
        valid_map = {}
        items = data if isinstance(data, list) else (data.get('data', []) if isinstance(data, dict) else [])
        if isinstance(items, list):
            for ticker in items:
                if not isinstance(ticker, dict):
                    continue
                raw_sym = str(ticker.get('s') or ticker.get('symbol') or '').strip().upper()
                # فقط قراردادهای فیوچرز USDT-M توبیت (-SWAP-USDT) و حذف کامل بازار اسپات
                sym = from_toobit_symbol(raw_sym)
                if not sym:
                    continue
                if contracts_cache and sym not in contracts_cache:
                    continue
                try:
                    last_p = float(ticker.get('c') or ticker.get('lastPrice') or 0)
                    high_p = float(ticker.get('h') or ticker.get('high24Price') or 0)
                    low_p = float(ticker.get('l') or ticker.get('lower24Price') or 0)
                    open_p = float(ticker.get('o') or 0)
                except Exception:
                    continue
                if last_p <= 0:
                    continue
                pcp_raw = ticker.get('pcp')
                try:
                    if pcp_raw is not None and str(pcp_raw) != '':
                        rise_fall_rate = float(pcp_raw)
                    elif open_p > 0:
                        rise_fall_rate = (last_p - open_p) / open_p
                    else:
                        rise_fall_rate = 0.0
                except Exception:
                    rise_fall_rate = 0.0
                _TOOBIT_SYMBOL_MAP[sym] = raw_sym
                valid_map[sym] = {
                    'symbol': sym,
                    'exchangeSymbol': raw_sym,
                    'lastPrice': last_p,
                    'high24Price': high_p,
                    'lower24Price': low_p,
                    'openPrice': open_p,
                    'riseFallRate': rise_fall_rate,
                    'volume24': float(ticker.get('v') or 0),
                    'amount24': float(ticker.get('qv') or 0),
                }
        return valid_map
    except Exception:
        pass
    return {}

def get_candles(symbol, resolution=60, num_candles=24):
    """دریافت کندل‌های فیوچرز صرافی توبیت برای نماد قرارداد (-SWAP-USDT)"""
    toobit_sym = to_toobit_symbol(symbol)
    if not toobit_sym or not toobit_sym.endswith('-SWAP-USDT'):
        return None
    interval_map = {
        1: '1m', 3: '3m', 5: '5m', 15: '15m', 30: '30m',
        60: '1h', 120: '2h', 240: '4h', 360: '6h', 720: '12h', 1440: '1d'
    }
    interval = interval_map.get(resolution, '1h')
    limit = min(max(int(num_candles), 2), 1000)
    url = f"{BASE_URL}?symbol={toobit_sym}&interval={interval}&limit={limit}"
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers, timeout=15)
        res = response.json()
        raw_candles = res if isinstance(res, list) else (res.get('data', []) if isinstance(res, dict) else [])
        if isinstance(raw_candles, list) and len(raw_candles) > 0:
            c_info = _contract_details_cache.get(symbol) or {}
            try:
                c_size = float(c_info.get('contractSize') or 1.0)
            except Exception:
                c_size = 1.0
            rows = []
            for k in raw_candles:
                if not isinstance(k, list) or len(k) < 6:
                    continue
                try:
                    t_val = float(k[0])
                    if t_val > 1e11:
                        t_val /= 1000.0
                    o_val = float(k[1])
                    h_val = float(k[2])
                    l_val = float(k[3])
                    c_val = float(k[4])
                    base_vol = float(k[5])
                    if len(k) > 7 and k[7] not in (None, ''):
                        qv_val = float(k[7])
                        v_val = qv_val if (qv_val > 0 or base_vol <= 0) else (base_vol * c_size * c_val)
                    else:
                        v_val = base_vol * c_size * c_val
                    rows.append({
                        'time': t_val,
                        'open': o_val,
                        'high': h_val,
                        'low': l_val,
                        'close': c_val,
                        'volume': v_val,
                    })
                except Exception:
                    continue
            if rows:
                df = pd.DataFrame(rows).sort_values('time').tail(num_candles).reset_index(drop=True)
                return df
    except Exception:
        pass
    return None

def first_touch_after(symbol, tp_price, stop_price, start_utc_ts, trade_type='short'):
    """ترتیب واقعی برخورد قیمت با tp و stop با کندل‌های ۱ دقیقه‌ای فیوچرز توبیت.
    خروجی: 'tp' یا 'stop' یا None (اگر هیچ‌کدام نخورده باشد)"""
    try:
        toobit_sym = to_toobit_symbol(symbol)
        if not toobit_sym or not toobit_sym.endswith('-SWAP-USDT'):
            return None
        url = f"{BASE_URL}?symbol={toobit_sym}&interval=1m&limit=1000"
        if start_utc_ts and 0 < start_utc_ts <= time.time():
            start_ms = max(0, int((start_utc_ts - 60) * 1000))
            url += f"&startTime={start_ms}"
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15).json()
        raw_candles = res if isinstance(res, list) else (res.get('data', []) if isinstance(res, dict) else [])
        tp_ts = None
        st_ts = None
        for k in raw_candles:
            if not isinstance(k, list) or len(k) < 5:
                continue
            try:
                ts = float(k[0])
                if ts > 1e11:
                    ts /= 1000.0
                if ts < start_utc_ts:
                    continue
                hi = float(k[2])
                lo = float(k[3])
            except Exception:
                continue
            if trade_type == 'short':
                hit_tp = lo <= tp_price
                hit_st = hi >= stop_price
            else:
                hit_tp = hi >= tp_price
                hit_st = lo <= stop_price
            if hit_tp and tp_ts is None:
                tp_ts = ts
            if hit_st and st_ts is None:
                st_ts = ts
            if tp_ts is not None and st_ts is not None:
                break
        if tp_ts is None and st_ts is None:
            return None
        if st_ts is None:
            return 'tp'
        if tp_ts is None:
            return 'stop'
        return 'tp' if tp_ts <= st_ts else 'stop'
    except Exception:
        return None

def calculate_short_pnl(entry, exit_price, leverage=6):
    pnl = ((entry - exit_price) / entry) * 100 * leverage
    return round(pnl, 2)

def calculate_long_pnl(entry, exit_price, leverage=6):
    pnl = ((exit_price - entry) / entry) * 100 * leverage
    return round(pnl, 2)

def get_coin_day_number(trades, trade, today_str, status=None):
    """شمارهٔ این معامله برای همین ارز در همین روز.
    اگر status داده شود فقط معاملات همان نوع (tp یا stop) شمرده می‌شوند؛
    یعنی تی‌پی‌ها در شمارش استاپ حساب نمی‌شوند و برعکس."""
    sym = (trade.get('symbol') or '').upper()
    t_day = str(today_str).replace(' ', '/')
    day = []
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        o_time = str(t.get('open_time') or '').replace(' ', '/')
        c_time = str(t.get('close_time') or '').replace(' ', '/')
        if not (o_time == t_day or c_time == t_day):
            continue
        if status is not None and str(t.get('status', '')).lower() != str(status).lower():
            continue
        day.append(t)
    day.sort(key=lambda t: float(t.get('open_timestamp') or 0))
    for i, t in enumerate(day):
        if t is trade:
            return i + 1
    return 1

def is_release_entry(trades, symbol, current_ts, lock_hours=24, window_hours=48):
    """آیا این ورود، ورودِ بعد از پایانِ قفل ۲۴ ساعتهٔ استاپ است؟ (علامت z)
    یعنی ارز قبلاً قفل شده بود و بعد از یک روز دوباره معامله می‌شود (تا نهایتاً ۲ روز)."""
    sym = symbol.upper()
    last_stop = 0.0
    for t in trades:
        if t.get('symbol', '').upper() != sym:
            continue
        if str(t.get('status', '')).lower() != 'stop':
            continue
        try:
            ts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            ts = 0.0
        if ts > last_stop:
            last_stop = ts
    if last_stop <= 0:
        return False
    age = current_ts - last_stop
    return lock_hours * 3600 <= age <= window_hours * 3600

def parse_release_tags(val):
    """استخراج مجموعه برچسب‌های آزادسازی/دسته (مثل w، y، z، x، wz، wx)"""
    if not val:
        return set()
    if val is True:
        return {'z'}
    s = str(val).strip().lower()
    tags = set()
    for token in s.split():
        if token in ('w', 'x', 'y', 'z'):
            tags.add(token)
        elif token in ('wz', 'wx', 'wy'):
            tags.add('w')
            tags.add(token[1])
        else:
            tags.add(token)
    return tags

def format_head_line(daily_count, word, coin_num=1, release_flag=False):
    """ساخت خط اول پیام با فرمت یکپارچه: مثل '3w tp'، '3w tp 2'، '3w فروش 2'، '3w y فروش 2'"""
    prefix = str(int(daily_count)) if (daily_count and int(daily_count) >= 1) else ""
    tag = ""
    if release_flag:
        rf = str(release_flag).strip().lower()
        if rf == 'true':
            tag = 'z'
        elif rf:
            tag = rf
    first_token = f"{prefix}{tag}" if (prefix or tag) else ""
    parts = []
    if first_token:
        parts.append(first_token)
    parts.append(str(word))
    if coin_num and int(coin_num) > 1:
        parts.append(str(int(coin_num)))
    return " ".join(parts)

def coin_is_z(trades, symbol, current_ts, today_str):
    """برچسب آزادسازی این ارز برای امروز ('x'، 'y'، 'z'، 'w' یا ترکیبی مثل 'w y' و 'w z')"""
    sym = symbol.upper()
    t_day = str(today_str).replace(' ', '/')
    for t in reversed(trades):
        if t.get('symbol', '').upper() != sym:
            continue
        o_time = str(t.get('open_time') or '').replace(' ', '/')
        if o_time == t_day:
            tag = t.get('release_entry')
            if tag is True:
                return 'z'
            if isinstance(tag, str) and tag.strip():
                return tag.strip().lower()
    return ''

def format_growth_or_drop_line(cat_name, growth, low, high, release_flag=False, entry=None, tp=None, exit_price=None):
    tags = parse_release_tags(release_flag)
    if 'w' in tags:
        try:
            hi = float(high or 0)
            lo = float(low or 0)
            if exit_price is not None and float(exit_price) > 0 and hi > 0:
                total_drop = ((hi - float(exit_price)) / hi) * 100.0
                d_sign = "-" if total_drop >= 0 else "+"
                return f"دسته بندی ریزش: {cat_name} میزان ریزش: {d_sign}{abs(total_drop):.2f} %"
            if tp is not None and float(tp) > 0 and hi > 0:
                drop_pct = ((hi - float(tp)) / hi) * 100.0
            else:
                drop_pct = ((hi - lo) / hi) * 100.0 if hi > 0 else float(growth or 0)
            d_sign = "-" if drop_pct >= 0 else "+"
            return f"دسته بندی ریزش: {cat_name} میزان ریزش: {d_sign}{abs(drop_pct):.2f} %"
        except Exception:
            drop_pct = float(growth or 0)
            return f"دسته بندی ریزش: {cat_name} میزان ریزش: -{abs(drop_pct):.2f} %"
    return f"دسته بندی رشد: {cat_name} میزان رشد: +{growth:.2f} %"

def generate_entry_message(trade_type, symbol, cat_name, growth, neg_percent, low, high, entry, tp, stop, vol, date_str, coin_num=1, daily_count=0, release_flag=False):
    name = clean_symbol(symbol).lower()
    type_str = "فروش" if trade_type == 'short' else "خرید"
    head = format_head_line(daily_count, type_str, coin_num=coin_num, release_flag=release_flag)
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp)
    return (
        f"{head} نام: {name}\n"
        f"{growth_line}\n"
        f"تاریخ: {date_str}\n"
        f"{market_state_block()}"
        f"Entri: {fmt_price(entry)} tp: {fmt_price(tp)} stop  {fmt_price(stop)} low: {fmt_price(low)} hi: {fmt_price(high)}\n"
        f"حجم: {vol}"
    )

def calculate_duration_str(start_ts, end_ts):
    try:
        total_seconds = max(0, int(end_ts - start_ts))
    except Exception:
        total_seconds = 0
        
    days = total_seconds // 86400
    rem_seconds = total_seconds % 86400
    hours = rem_seconds // 3600
    minutes = (rem_seconds % 3600) // 60
    
    parts = []
    if days > 0:
        parts.append(f"{days} روز")
    if hours > 0:
        parts.append(f"{hours} ساعت")
    if minutes > 0:
        parts.append(f"{minutes} دقیقه")
        
    return " و ".join(parts) if parts else "کمتر از ۱ دقیقه"

def format_shamsi_from_timestamp(ts):
    if not ts:
        return current_date_str
    try:
        dt = datetime.fromtimestamp(ts)
        s_date = jdatetime.datetime.fromgregorian(datetime=dt).strftime('%Y %m %d')
        s_time = dt.strftime('%H : %M')
        return f"{s_date} ساعت {s_time} دقیقه"
    except Exception:
        return current_date_str

def generate_exit_message(exit_type, symbol, cat_name, growth, neg_percent, low, high, entry, tp, stop, vol, start_date_str, end_date_str, duration_str, daily_count, trade_type, coin_num=1, release_flag=False, daily_tp_count=None, daily_stop_count=None):
    name = clean_symbol(symbol).lower()
    status_fa = str(exit_type)
    head = format_head_line(daily_count, status_fa, coin_num=coin_num, release_flag=release_flag)
    actual_exit = tp if str(exit_type).lower() == 'tp' else stop
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp, exit_price=actual_exit)
    status_line = ""
    if daily_tp_count is not None and daily_stop_count is not None:
        tp_c = int(daily_tp_count)
        st_c = int(daily_stop_count)
        diff = tp_c - st_c
        if diff > 0:
            eq_str = f"{diff}  tp"
        elif diff < 0:
            eq_str = f"{abs(diff)}  stop"
        else:
            eq_str = "0"
        status_line = f"وضعیت {tp_c}  tp  {st_c} stop  خروجی {eq_str}\n"
    msg = f"{head} نام: {name}\n"
    msg += f"{growth_line}\n"
    msg += f"شروع: {start_date_str} پایان: {end_date_str} مدت {duration_str}\n"
    msg += market_state_block()
    msg += status_line
    msg += f"Entri: {fmt_price(entry)} tp: {fmt_price(tp)} stop  {fmt_price(stop)} low: {fmt_price(low)} hi: {fmt_price(high)}\n"
    msg += f"حجم: {vol}"
    return msg

def generate_critical_exit_message(symbol, cat_name, growth, low, high, entry, tp, stop, vol, start_date_str, end_date_str, duration_str, critical_num, pnl_val, daily_tp_count=None, daily_stop_count=None, release_flag=False, close_price=None):
    name = clean_symbol(symbol).lower()
    pnl_int = int(round(float(pnl_val or 0)))
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp, exit_price=close_price)
    status_line = ""
    if daily_tp_count is not None and daily_stop_count is not None:
        tp_c = int(daily_tp_count)
        st_c = int(daily_stop_count)
        diff = tp_c - st_c
        if diff > 0:
            eq_str = f"{diff}  tp"
        elif diff < 0:
            eq_str = f"{abs(diff)}  stop"
        else:
            eq_str = "0"
        status_line = f"وضعیت {tp_c}  tp  {st_c} stop  خروجی {eq_str}\n"
    msg = f"{int(critical_num)} tp بحرانی  سود {pnl_int} ٪ نام: {name}\n"
    msg += f"{growth_line}\n"
    msg += f"شروع: {start_date_str} پایان: {end_date_str} مدت {duration_str}\n"
    msg += market_state_block()
    msg += status_line
    msg += f"Entri: {fmt_price(entry)} tp: {fmt_price(tp)} stop  {fmt_price(stop)} low: {fmt_price(low)} hi: {fmt_price(high)}\n"
    msg += f"حجم: {vol}"
    return msg

PLUS_100_CATS = {"100_plus", "100_200", "200_300", "300_400", "400_plus"}
CASCADE_TIMEOUT_SECONDS = 12 * 3600  # فیلتر تایم ۱۲ ساعته برای فعال شدن تی‌پی بعدی

def is_plus_100_cat(cat_id):
    return cat_id in PLUS_100_CATS

def get_100plus_cat(growth):
    if growth >= 400:
        return "400_plus"
    elif growth >= 300:
        return "300_400"
    elif growth >= 200:
        return "200_300"
    return "100_200"

def get_valid_categories(growth):
    cats = []
    if growth >= 400:
        cats = ["400_plus", "300_400", "200_300", "100_200", "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif growth >= 300:
        cats = ["300_400", "200_300", "100_200", "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif growth >= 200:
        cats = ["200_300", "100_200", "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif growth >= 100:
        cats = ["100_200", "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 90 <= growth < 100:
        cats = ["90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 80 < growth <= 90:
        cats = ["80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 70 < growth <= 80:
        cats = ["70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 60 < growth <= 70:
        cats = ["60_70", "50_60", "40_50", "30_40"]
    elif 50 < growth <= 60:
        cats = ["50_60", "40_50", "30_40"]
    elif 40 < growth <= 50:
        cats = ["40_50", "30_40"]
    elif 30 < growth <= 40:
        cats = ["30_40"]
    # ارزهایی که رشد آنها از صفر تابلو تا مثبت 30 درصد بوده کلاً غیرفعال هستند و هیچی اضافه نمی‌شود
    return cats

def get_category_for_growth(growth_val):
    if growth_val >= 400:
        return "400_plus"
    elif growth_val >= 300:
        return "300_400"
    elif growth_val >= 200:
        return "200_300"
    elif growth_val >= 100:
        return "100_200"
    elif growth_val >= 90:
        return "90_100"
    elif growth_val >= 80:
        return "80_90"
    elif growth_val >= 70:
        return "70_80"
    elif growth_val >= 60:
        return "60_70"
    elif growth_val >= 50:
        return "50_60"
    elif growth_val >= 40:
        return "40_50"
    elif growth_val >= 30:
        return "30_40"
    else:
        return "30_40"

CAT_ORDER = ["400_plus", "300_400", "200_300", "100_200", "100_plus", "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]

def get_tp_blocked_categories(trades, symbol, current_ts):
    """دسته‌هایی که برای این ارز در ۲۴ ساعت اخیر تی‌پی داشته‌اند و نباید در همان دسته ورود تکراری اولیه باز شود."""
    sym = symbol.upper()
    last_stop_ts = 0.0
    for t in trades:
        if t.get('symbol', '').upper() != sym:
            continue
        if str(t.get('status', '')).lower() != 'stop':
            continue
        try:
            sts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            sts = 0.0
        if sts > last_stop_ts:
            last_stop_ts = sts

    blocked = set()
    for t in trades:
        if t.get('symbol', '').upper() != sym:
            continue
        if str(t.get('status', '')).lower() not in ('tp', 'critical_tp'):
            continue
        cat = t.get('category_id')
        if cat not in CAT_ORDER:
            continue
        try:
            ref_ts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if last_stop_ts > 0 and ref_ts > 0 and ref_ts <= last_stop_ts:
            continue
        if ref_ts > 0:
            in_24h = (current_ts - ref_ts) < (24 * 3600)
        else:
            in_24h = (t.get('close_time') == today_str)
        if not in_24h:
            continue
        # فقط همان دسته مسدود می‌شود تا در همان روز دوباره ورود اولیه تکراری نزند (استثنا: 100_plus)
        if not is_plus_100_cat(cat):
            blocked.add(cat)
    return blocked

def is_critical_tp_locked_24h(trades, symbol, current_ts):
    """اگر این ارز در ۲۴ ساعت اخیر به صورت بحرانی (critical_tp) بسته شده باشد، تا ۲۴ ساعت هیچ معامله جدیدی روی آن باز نمی‌شود."""
    sym = symbol.upper()
    t_day = str(today_str).replace(' ', '/')
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        if str(t.get('status', '')).lower() != 'critical_tp':
            continue
        try:
            ref_ts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if ref_ts > 0:
            if (current_ts - ref_ts) < (24 * 3600):
                return True
        elif str(t.get('close_time') or '').replace(' ', '/') == t_day:
            return True
    return False

def entry_level_cat_name(entry_price, low_24h, cat_id):
    """نام دسته بر اساس دستهٔ معامله"""
    return CATEGORIES.get(cat_id, {}).get('name_fa', '')

# حداکثر تعداد tp هر زنجیره، بر اساس دستهٔ شروع زنجیره
CATEGORY_TP_CAP = {
    '30_40': 2,
    '40_50': 2,
    '50_60': 3,
    '60_70': 3,
    '70_80': 3,
    '80_90': 3,
    '90_100': 3,
    '100_plus': 3,
    '100_200': 3,
    '200_300': 4,
    '300_400': 5,
    '400_plus': 6,
}

def get_chain_tp_cap(start_cat, release_flag=None):
    """سقف تعداد تی‌پی برای هر دسته (و دسته w با ۳ تی‌پی).
    دسته‌های z، y و x نیز دقیقاً از همین قانون تبعیت می‌کنند."""
    tags = parse_release_tags(release_flag)
    if 'w' in tags:
        return 3
    return CATEGORY_TP_CAP.get(start_cat, 3)

def is_cascade_trade(trades, trade):
    """آیا این معامله در «پشتبند» معاملهٔ قبلی باز شده (نه ورود اول)؟
    پشتبند یعنی نقطهٔ ورودش برابر tp یا stop یک معاملهٔ قبلیِ همان ارز است."""
    if trade.get('leg') in ('tp', 'stop'):
        return True
    try:
        entry = float(trade.get('entry') or 0)
    except Exception:
        entry = 0.0
    if entry <= 0:
        return False
    symbol = trade.get('symbol', '').upper()
    try:
        open_ts = float(trade.get('open_timestamp') or 0)
    except Exception:
        open_ts = 0.0
    for t in trades:
        if t is trade:
            continue
        if t.get('symbol', '').upper() != symbol:
            continue
        if str(t.get('status', '')).lower() not in ('tp', 'stop'):
            continue
        try:
            close_ts = float(t.get('close_timestamp') or 0)
        except Exception:
            close_ts = 0.0
        # فقط معامله‌ای که قبل از این معامله بسته شده
        if open_ts > 0 and close_ts > 0 and close_ts > open_ts + 60:
            continue
        for key in ('tp', 'stop'):
            try:
                level = float(t.get(key) or 0)
            except Exception:
                level = 0.0
            if level > 0 and (
                abs(entry - level) / level <= 0.005
                or abs(entry - level * 1.05) / (level * 1.05) <= 0.005
                or abs(entry - level * 1.10) / (level * 1.10) <= 0.005
            ):
                return True
    return False

def get_chain_info(trades, symbol, trade):
    """(طول زنجیره تا این معامله، دستهٔ شروع زنجیره)"""
    lst = [t for t in trades
           if (t.get('symbol') or '').upper() == symbol.upper()]
    lst.sort(key=lambda x: float(x.get('open_timestamp') or 0))
    try:
        i = lst.index(trade)
    except ValueError:
        return 1, trade.get('category_id')
    j = i
    while j > 0 and (lst[j].get('leg') == 'tp' or is_cascade_trade(trades, lst[j])):
        if str(lst[j-1].get('status', '')).lower() == 'stop':
            break
        try:
            gap = float(lst[j].get('open_timestamp') or 0) - float(lst[j-1].get('open_timestamp') or 0)
            if gap > 24 * 3600:
                break
        except Exception:
            pass
        j -= 1
    return i - j + 1, lst[j].get('category_id')

def cascade_bump(start_cat, step, release_flag=None):
    """ضریب بالاتر بودن نقطهٔ ورود پشتبند از tp معاملهٔ قبلی:
    - برای دسته w (ریزش ۳ تی‌پی): در هر دو پله پشتبند ۵٪ بالاتر از تی‌پی قبلی (1.05)
    - برای آخرین تی‌پی سایر دسته‌بندی‌ها (step >= cap): ۱۰٪ بالاتر از تی‌پی قبلی (1.10)
    - برای سایر پله‌های میانی: ۵٪ بالاتر از تی‌پی قبلی (1.05)"""
    if 'w' in parse_release_tags(release_flag):
        return 1.05
    cap = get_chain_tp_cap(start_cat, release_flag)
    if cap is not None and int(step) >= int(cap):
        return 1.10
    return 1.05

def chain_cap_reached(trades, symbol, trade):
    """آیا زنجیرهٔ این ارز به سقف tp خود رسیده است؟
    دسته‌های w، z، y و x نیز دقیقاً همان سقف تی‌پی دسته خود را دارند."""
    n, start_cat = get_chain_info(trades, symbol, trade)
    cap = get_chain_tp_cap(start_cat, trade.get('release_entry'))
    if cap is None:
        return False
    return n >= cap

def post_lock_new_peak(df, stop_ts_iran, last_high, min_rise=0.30):
    """آیا بعد از پایان قفل ۲۴ ساعته، سقف تازه‌ای حداقل ۳۰ درصد بالاتر از سقفِ زمان استاپ زده شده؟"""
    try:
        if not last_high or float(last_high) <= 0:
            return False
        if df is None or len(df) == 0:
            return False
        times = df['time'].astype(float) if 'time' in df.columns else None
        highs = df['high'].astype(float) if 'high' in df.columns else None
        if highs is None or len(highs) == 0:
            return False
        cur_max = 0.0
        if times is not None and len(times) > 0:
            if float(times.max()) > 1e12:
                times = times / 1000.0
            lock_end_utc = float(stop_ts_iran) + 24 * 3600 - 12600
            mask = times >= lock_end_utc
            if bool(mask.any()):
                cur_max = float(highs[mask].max())
        if cur_max <= 0:
            cur_max = float(highs.max())
        return cur_max >= (float(last_high) * (1.0 + min_rise))
    except Exception:
        return False

def is_bottom_to_top_move(df):
    """بررسی اینکه حرکت ۲۴ ساعته از پایین به بالا بوده است (کف قبل از سقف شکل گرفته باشد)،
    نه اینکه ارز از بالا به پایین ریخته و کف جدید زده باشد."""
    try:
        if df is None or len(df) == 0:
            return False
        low_idx = int(df['low'].astype(float).idxmin())
        high_idx = int(df['high'].astype(float).idxmax())
        if low_idx < high_idx:
            return True
        if low_idx == high_idx:
            return float(df.loc[high_idx, 'close']) >= float(df.loc[high_idx, 'open'])
        return False
    except Exception:
        return False

def has_normal_pumped_trade_24h(trades, symbol, current_ts):
    """آیا این ارز در ۲۴ ساعت اخیر (یا امروز) به عنوان ارز رشد کرده عادی (۳۰٪ تا ۱۰۰٪ به بالا، غیر w) معامله شده است؟"""
    sym = symbol.upper()
    t_day = str(today_str).replace(' ', '/')
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        if t.get('category_id') not in CAT_ORDER:
            continue
        if 'w' in parse_release_tags(t.get('release_entry')):
            continue
        try:
            ref_ts = float(t.get('open_timestamp') or t.get('close_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if ref_ts > 0:
            recent = (current_ts - ref_ts) < (24 * 3600)
        else:
            o_time = str(t.get('open_time') or '').replace(' ', '/')
            c_time = str(t.get('close_time') or '').replace(' ', '/')
            recent = (o_time == t_day or c_time == t_day)
        if recent:
            return True
    return False

def is_w_sudden_drop(df, max_pre_range=10.0, min_drop=15.0):
    """تشخیص دسته w (ریزش فاندامنتالی):
    ۱) حرکت از سقف به سمت پایین باشد (قله قبل از کف شکل گرفته باشد)
    ۲) اختلاف کمترین و بیشترین قیمت قبل از ریزش کمتر از ۱۰٪ بوده باشد (رنج/بدون پامپ قبلی)
    ۳) ریزش از سقف حداقل ۱۵٪ باشد."""
    try:
        if df is None or len(df) < 2:
            return False
        low_idx = int(df['low'].astype(float).idxmin())
        high_idx = int(df['high'].astype(float).idxmax())
        if low_idx <= high_idx:
            return False
        high_val = float(df.loc[high_idx, 'high'])
        low_val = float(df.loc[low_idx, 'low'])
        if high_val <= 0 or low_val <= 0:
            return False
        drop_pct = ((high_val - low_val) / high_val) * 100.0
        if drop_pct < min_drop:
            return False
        pre_low = float(df.loc[:high_idx, 'low'].min())
        pre_range = ((high_val - pre_low) / pre_low) * 100.0 if pre_low > 0 else 0.0
        return pre_range < max_pre_range
    except Exception:
        return False

def get_symbol_stop_state(trades, symbol, current_ts, high_24h=None, growth=None, df=None):
    """وضعیت قفل و دسته‌بندی‌های بعد از استاپ (y / z / x):
    خروجی: (locked, only_100plus, equality_required, release_tag, base_floor)

    قوانین جدید:
    ۱) دسته y: اگر ارزی در معامله عادی استاپ بخورد، ۲۴ ساعت قفل می‌شود؛
       اگر در همان ۲۴ ساعت رشد بالای ۱۰۰٪ داشته باشد وارد دسته y می‌شود:
       - با برچسب 'y'، فقط دسته 100_plus
       - اهرم ۴، ورود منفی ۲۵٪، تی‌پی ۲۵٪، استاپ ۲۵٪ و حداکثر ۲ تی‌پی
       - شرط برابری قیمت ورود با قیمت بازار (equality_required = True)
       - اگر در دسته y حتی یک‌بار استاپ بخورد وارد دسته x شده و تا ۲۴ ساعت کاملاً قفل می‌شود.
    ۲) دسته z: اگر ارزی در معامله عادی استاپ بخورد و رشد زیر ۱۰۰٪ باشد، تا ۲۴ ساعت قفل می‌ماند
       مگر اینکه در همان روز (همان ۲۴ ساعت) قله جدید بالاتر از قله قبلی بزند:
       - با برچسب 'z' وارد معامله می‌شود
       - نقطه ورود منفی ۲۰ درصد از قله (entry_drop = 0.20)، تی‌پی ۱۵٪، استاپ ۱۴٪، اهرم ۷
       - شرط برابری قیمت ورود با قیمت بازار (equality_required = True)
       - اگر در دسته z مجدداً یک‌بار استاپ بخورد وارد دسته x شده و ۲۴ ساعت کاملاً قفل می‌شود.
       - در صورت عدم استاپ مجدد، قفل کل ۲۴ ساعت است (نه ۴۸ ساعت) و پس از ۲۴ ساعت به حالت عادی برمی‌گردد.
    ۳) دسته x (استاپ در y یا z یا استاپ در x):
       - تا ۲۴ ساعت کاملاً قفل است و هیچ حق معامله‌ای ندارد (حتی بالای ۱۰۰٪).
       - پس از ۲۴ ساعت (ساعت ۲۴ تا ۴۸) با شرط زدن قله جدید بالاتر از قله قبلی و برابری قیمت،
         با برچسب 'x' وارد معامله می‌شود.
       - اگر در دسته x دوباره یک‌بار استاپ بخورد مجدداً ۲۴ ساعت دیگر قفل می‌شود (و به همین ترتیب).
       - پس از پایان چرخه ۲۴ ساعته بدون استاپ جدید، دوباره وارد چرخه معامله عادی می‌شود.
    """
    sym = symbol.upper()
    stop_trades = []
    for t in trades:
        if t.get('symbol', '').upper() != sym:
            continue
        if str(t.get('status', '')).lower() != 'stop':
            continue
        try:
            ts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            ts = 0.0
        if ts > 0:
            stop_trades.append((ts, t))

    if not stop_trades:
        return False, False, False, '', 0.0

    stop_trades.sort(key=lambda x: x[0])
    last_ts, last_stop_trade = stop_trades[-1]

    age = current_ts - last_ts
    if age < 0:
        return False, False, False, '', 0.0

    last_x_close_ts = 0.0
    last_x_high = 0.0
    for t in trades:
        if t.get('symbol', '').upper() != sym:
            continue
        if 'x' in parse_release_tags(t.get('release_entry')) and str(t.get('status', '')).lower() in ('tp', 'stop'):
            try:
                cts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
            except Exception:
                cts = 0.0
            if cts > last_x_close_ts:
                last_x_close_ts = cts
                try:
                    last_x_high = max(
                        float(t.get('stop_high') or 0),
                        float(t.get('high') or 0),
                        float(t.get('stop') or 0),
                        float(t.get('entry') or 0),
                    )
                except Exception:
                    last_x_high = 0.0

    # اگر معامله دسته x استاپ خورده باشد یا زنجیره تی‌پی آن کامل/منقضی شده باشد، تا ۲۴ ساعت قفل است
    last_x_trade = None
    for t in reversed(trades):
        if t.get('symbol', '').upper() == sym and 'x' in parse_release_tags(t.get('release_entry')) and str(t.get('status', '')).lower() in ('tp', 'stop'):
            last_x_trade = t
            break
    if last_x_close_ts > 0 and (current_ts - last_x_close_ts) < 24 * 3600:
        x_still_cascading = (
            last_x_trade is not None
            and str(last_x_trade.get('status', '')).lower() == 'tp'
            and not chain_cap_reached(trades, sym, last_x_trade)
            and (current_ts - last_x_close_ts) <= CASCADE_TIMEOUT_SECONDS
        )
        if not x_still_cascading:
            return True, False, True, 'x', 0.0

    cur_growth = 0.0
    try:
        if growth is not None:
            cur_growth = float(growth)
    except Exception:
        pass

    cur_high = 0.0
    try:
        if high_24h is not None and float(high_24h) > 0:
            cur_high = float(high_24h)
    except Exception:
        pass
    if cur_high <= 0 and df is not None and 'high' in df.columns and len(df) > 0:
        try:
            cur_high = float(df['high'].astype(float).max())
        except Exception:
            pass

    try:
        last_high = max(
            float(last_stop_trade.get('stop_high') or 0),
            float(last_stop_trade.get('high') or 0),
            float(last_stop_trade.get('stop') or 0),
            float(last_stop_trade.get('entry') or 0),
        )
    except Exception:
        last_high = 0.0

    last_stop_tags = parse_release_tags(last_stop_trade.get('release_entry'))
    has_w_origin = ('w' in last_stop_tags)

    def _tag_with_origin(base_tag):
        if has_w_origin and base_tag:
            return f"w{base_tag}"
        return base_tag

    # تشخیص حالت دسته x (یا wx):
    # آخرین استاپ روی معامله‌ای با برچسب y یا z یا x (یا wz / wx) بوده باشد،
    # یا دو استاپ در فاصله کمتر از ۲۴ ساعت خورده باشد
    prev_stop_within_24h = (len(stop_trades) >= 2 and (last_ts - stop_trades[-2][0]) <= 24 * 3600)
    was_100plus_stop = (
        is_plus_100_cat(last_stop_trade.get('category_id'))
        or float(last_stop_trade.get('growth') or 0) >= 100
    )
    is_x_mode = (
        bool(last_stop_tags & {'y', 'z', 'x'})
        or prev_stop_within_24h
    )

    # ---------- حالت ۳: دسته x / wx (استاپ مجدد پس از y یا z یا x یا wz) ----------
    if is_x_mode:
        # تا ۱ روز (۲۴ ساعت) بعد از استاپ کاملاً قفل است و هیچ حق معامله‌ای ندارد
        if age < 24 * 3600:
            return True, False, True, _tag_with_origin('x'), 0.0

        # اگر ۲۴ ساعت پس از پایان قفل x (جمعاً ۴۸ ساعت از آخرین استاپ) استاپ جدیدی نخورد، به حالت عادی برمی‌گردد
        if age >= 48 * 3600:
            return False, False, False, '', 0.0

        # بعد از گذشت ۲۴ ساعت، شرط ورود مجدد: زدن قله جدید بالاتر از قله معامله قبلی + برابری قیمت ورود با قیمت بازار
        ref_high = max(last_high, last_x_high)
        has_new_peak = (ref_high <= 0) or (cur_high > ref_high * 1.0001) or post_lock_new_peak(df, max(last_ts, last_x_close_ts), ref_high, min_rise=0.001)
        if not has_new_peak:
            return True, False, True, _tag_with_origin('x'), 0.0

        return False, False, True, _tag_with_origin('x'), 0.0

    # ---------- حالت ۱ و ۲: بعد از استاپ اول (فقط در بازه ۲۴ ساعته، نه ۴۸ ساعته) ----------
    if age >= 24 * 3600:
        return False, False, False, '', 0.0

    # ارز دسته w اصلاً وارد دسته ۱۰۰٪ و y نمی‌شود؛ بعد از استاپ اول فقط وارد wz می‌شود
    if has_w_origin:
        return False, False, True, 'wz', 0.0

    # اگر استاپ اول روی دسته زیر ۱۰۰٪ بوده و در همان ۲۴ ساعت بالای ۱۰۰٪ رشد کند: دسته y
    # اما اگر استاپ اول خودِ دسته ۱۰۰+ بوده، وارد دسته y نمی‌شود و با شرط قله جدید وارد دسته z می‌شود
    if (not was_100plus_stop) and cur_growth >= 100 and (df is None or is_bottom_to_top_move(df)):
        return False, True, True, 'y', 0.0

    # اگر زیر ۱۰۰٪ باشد: قفل می‌ماند مگر اینکه در همان روز قله جدیدی بالاتر از قله قبلی بزند → دسته z
    has_new_peak = (last_high <= 0) or (cur_high > last_high * 1.0001)
    if not has_new_peak:
        return True, False, True, '', 0.0

    return False, False, True, 'z', 0.0

def price_returned_to_level(df, since_ts_utc, level):
    """آیا قیمت بعد از زمان داده‌شده (ثانیه UTC) دوباره به این سطح رسیده است؟"""
    try:
        if df is None or 'time' not in df.columns:
            return False
        times = df['time'].astype(float)
        if float(times.max()) > 1e12:
            times = times / 1000.0
        highs = df['high'].astype(float)
        # ۶۰ ثانیه حاشیه: کندلِ ساعتِ خودِ تی‌پی (که سقفش ممکن است قبل از تی‌پی باشد) حساب نشود
        mask = times > (float(since_ts_utc) + 60)
        if not bool(mask.any()):
            return False
        return float(highs[mask].max()) >= float(level)
    except Exception:
        return False

def count_recent_sub_trades(trades, symbol, current_ts, hours=24):
    """تعداد معاملات پایین‌دست (غیر ۱۰۰+) این ارز در ۲۴ ساعت گذشته"""
    n = 0
    for t in trades:
        if t.get('symbol', '').upper() != symbol.upper():
            continue
        if is_plus_100_cat(t.get('category_id')):
            continue
        try:
            ref_ts = float(t.get('open_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if ref_ts > 0:
            recent = (current_ts - ref_ts) < (hours * 3600)
        else:
            recent = (t.get('open_time') == today_str)
        if recent:
            n += 1
    return n

def get_overall_market_trend(market_overview):
    up_count = 0
    down_count = 0
    for ticker in market_overview.values():
        try:
            rate = float(ticker.get('riseFallRate', 0))
            if rate > 0:
                up_count += 1
            elif rate < 0:
                down_count += 1
        except Exception:
            pass
            
    total = up_count + down_count
    if total == 0:
        return "ranging"
        
    up_pct = (up_count / total) * 100
    down_pct = (down_count / total) * 100
    
    if up_pct >= 60.0:
        return "bullish"   # صعودی
    elif down_pct >= 60.0:
        return "bearish"   # نزولی
    else:
        return "ranging"   # رنج

def get_market_summary_string(market_overview=None):
    if not market_overview:
        market_overview = get_market_overview()
    up_count = 0
    down_count = 0
    for ticker in market_overview.values():
        try:
            rate = float(ticker.get('riseFallRate', 0))
            if rate > 0:
                up_count += 1
            elif rate < 0:
                down_count += 1
        except Exception:
            pass
            
    total = up_count + down_count
    if total == 0:
        return "حال بازار رنج\nتعداد ارزهای مثبت 0\nتعداد ارزهای منفی 0\n\n"
        
    up_pct = int(round((up_count / total) * 100))
    down_pct = int(round((down_count / total) * 100))
    
    if up_pct >= 60:
        return f"حال بازار صعودی +{up_pct} %\nتعداد ارزهای مثبت {up_count}\nتعداد ارزهای منفی {down_count}\n\n"
    elif down_pct >= 60:
        return f"حال بازار نزولی -{down_pct} %\nتعداد ارزهای مثبت {up_count}\nتعداد ارزهای منفی {down_count}\n\n"
    else:
        return f"حال بازار رنج\nتعداد ارزهای مثبت {up_count}\nتعداد ارزهای منفی {down_count}\n\n"

# ---------- فیلتر هم‌خوانی قیمت ورود با قیمت بازار ----------
# قیمت محاسبه‌شدهٔ ورود باید با قیمت لحظهٔ بازار (کلوز) یکی باشد؛
# اختلاف مجاز ۰.۵ درصد است (برای صفر کردن دقیقاً، مقدار را کمتر کن)
ENTRY_MATCH_TOL = 0.005

# ---------- حال بازار (همان روش ربات «حال بازار») ----------
# شمارش مثبت/منفی بر اساس ۲۴ ساعت واقعی: کلوز الان نسبت به کلوز ۲۴ ساعت قبل.
# قیمت‌های مرجع هر ساعت کش می‌شوند اما شمارش در هر اجرای ۵ دقیقه‌ای با قیمت زنده به‌روز می‌شود.
MARKET_STATE_MAX_AGE = 240
# حداقل پوشش: اگر کمتر از این نسبت از ارزها حساب شوند، عدد ناقص است و نمایش داده نمی‌شود
MARKET_MIN_COVERAGE = 0.80
HAAL_DATA_URL = "https://raw.githubusercontent.com/mamal1366mamali/nobitex-bot/main/haal_data.json"
_MARKET_STATE = {'up': 0, 'down': 0, 'ts': 0.0}
_MARKET_CTX = {'app_data': None, 'overview': None}

def _ref_24h_pair(pair, tries=2, sleep_base=0.3):
    """کلوز ۲۴ ساعت قبل از کندل ۵ دقیقه‌ای فیوچرز توبیت"""
    toobit_sym = to_toobit_symbol(pair)
    if not toobit_sym or not toobit_sym.endswith('-SWAP-USDT'):
        return None
    target = time.time() - 24 * 3600
    for i in range(tries):
        try:
            r = requests.get(
                f"{BASE_URL}?symbol={toobit_sym}&interval=5m&limit=300",
                headers={"User-Agent": "Mozilla/5.0"}, timeout=20
            )
            res = r.json()
            raw_candles = res if isinstance(res, list) else (res.get("data", []) if isinstance(res, dict) else [])
            best = None
            first = None
            for k in raw_candles:
                if not isinstance(k, list) or len(k) < 5:
                    continue
                try:
                    t = float(k[0])
                    cv = float(k[4])
                except Exception:
                    continue
                if t > 1e11:
                    t /= 1000.0
                if first is None and cv > 0:
                    first = cv
                if t <= target:
                    best = cv
                else:
                    break
            if best and best > 0:
                return best
            # ارزهای تازه‌لیست‌شده که ۲۴ ساعت سابقه ندارند: قدیمی‌ترین کندل موجود
            if first and first > 0:
                return first
        except Exception:
            pass
        if i < tries - 1:
            time.sleep(sleep_base * (i + 1))
    return None

def _fetch_refs_24h(pairs, workers=12, tries=2, sleep_base=0.3):
    if not pairs:
        return {}
    out = {}
    try:
        with ThreadPoolExecutor(max_workers=workers) as ex:
            res = list(ex.map(lambda p: _ref_24h_pair(p, tries, sleep_base), pairs))
        for p, v in zip(pairs, res):
            if v:
                out[p] = v
    except Exception:
        pass
    return out

def _fetch_refs_staged(pairs):
    """چند مرحله تلاش: اول پرسرعت، بعد آهسته‌تر برای ارزهایی که جواب ندادند
    (صرافی درخواست‌های هم‌زمان زیاد را محدود می‌کند؛ با تلاش دوباره تقریباً همه شمرده می‌شوند)"""
    refs = {}
    missing = list(pairs)
    for workers, tries, pause in ((10, 2, 0.4), (6, 3, 0.8), (3, 4, 1.5)):
        if not missing:
            break
        got = _fetch_refs_24h(missing, workers=workers, tries=tries, sleep_base=pause)
        refs.update(got)
        missing = [p for p in missing if not refs.get(p)]
    return refs

def _haal_refs(now):
    """مراجع ۲۴ ساعتهٔ ربات حال بازار، اگر مربوط به همین ساعت باشد
    (اول فایل محلی، اگر ناقص بود نسخهٔ گیت‌هاب) — این‌طوری بیشتر وقت‌ها بدون درخواست حساب می‌شود"""
    hour = int(now // 3600)
    out = {}
    try:
        with open('haal_data.json', encoding='utf-8') as f:
            rc = (json.load(f) or {}).get('ref_cache') or {}
        if int(rc.get('hour') or 0) == hour:
            out = {str(k).upper(): v for k, v in (rc.get('prices') or {}).items()}
    except Exception:
        pass
    if len(out) > 300:
        return out
    try:
        r = requests.get(HAAL_DATA_URL, timeout=20)
        rc = (r.json() or {}).get('ref_cache') or {}
        if int(rc.get('hour') or 0) == hour:
            remote = {str(k).upper(): v for k, v in (rc.get('prices') or {}).items()}
            if len(remote) > len(out):
                out = remote
    except Exception:
        pass
    return out

def build_market_trend_line(up_count, down_count):
    total = up_count + down_count
    if total <= 0:
        return ""
    up_pct = int(round((up_count / total) * 100))
    if up_count * 3 <= total:
        return f"نزولی {up_pct} %"
    if up_count * 3 >= total * 2:
        return f"صعودی {up_pct} %"
    return f"رنج {up_pct} %"

def _cached_state_ok(cached):
    """آیا عدد حال بازارِ ذخیره‌شده قابل اعتماد است؟ (پوشش کافی داشته باشد)"""
    try:
        up = int(cached.get('up') or 0)
        down = int(cached.get('down') or 0)
        if up + down <= 0:
            return False
        total = int(cached.get('total') or 0)
        counted = int(cached.get('counted') or 0)
        if total > 0:
            return counted >= total * MARKET_MIN_COVERAGE
        # ذخیره‌های قدیمی که تعداد کل را ندارند
        return (up + down) >= 500
    except Exception:
        return False

def ensure_market_state():
    """حال بازار را (در صورت کهنه بودن) حساب می‌کند؛ حداکثر یک‌بار در ساعت"""
    global _MARKET_STATE
    now = time.time()
    if _MARKET_STATE.get('ts') and (now - _MARKET_STATE['ts']) < MARKET_STATE_MAX_AGE:
        return _MARKET_STATE

    app_data = _MARKET_CTX.get('app_data')
    if not isinstance(app_data, dict):
        app_data = {}
    cached = app_data.get('market_state') or {}
    try:
        if cached and (now - float(cached.get('ts') or 0)) < MARKET_STATE_MAX_AGE:
            if _cached_state_ok(cached):
                _MARKET_STATE = {
                    'up': int(cached.get('up') or 0),
                    'down': int(cached.get('down') or 0),
                    'ts': float(cached.get('ts') or now),
                }
                return _MARKET_STATE
    except Exception:
        pass

    overview = _MARKET_CTX.get('overview') or get_market_overview()
    if not overview:
        return _MARKET_STATE

    total = len(overview)
    refs = _haal_refs(now)

    def _key(sym):
        return sym.split('_')[0].upper()

    missing = [s for s in overview.keys() if not refs.get(_key(s))]
    if missing:
        got = _fetch_refs_staged(missing)
        for s, v in got.items():
            refs[_key(s)] = v

    up = 0
    down = 0
    for sym, item in overview.items():
        ref = refs.get(_key(sym))
        try:
            last = float(item.get('lastPrice') or 0)
        except Exception:
            last = 0.0
        if not ref or last <= 0:
            continue
        if last > float(ref):
            up += 1
        elif last < float(ref):
            down += 1

    counted = up + down

    # اگر بخش زیادی از ارزها حساب نشده باشند، عدد ناقص و گمراه‌کننده است:
    # یا از مقدار قبلی استفاده می‌شود یا دو خط حال بازار نمایش داده نمی‌شود
    if total > 0 and counted < total * MARKET_MIN_COVERAGE:
        print(f"market state incomplete: {counted}/{total}")
        prev_up = int(cached.get('up') or 0)
        prev_down = int(cached.get('down') or 0)
        if prev_up + prev_down > 0:
            _MARKET_STATE = {'up': prev_up, 'down': prev_down, 'ts': float(cached.get('ts') or 0)}
            return _MARKET_STATE
        return {'up': 0, 'down': 0, 'ts': 0.0}

    _MARKET_STATE = {'up': up, 'down': down, 'ts': now}
    if isinstance(app_data, dict):
        app_data['market_state'] = {'up': up, 'down': down, 'ts': now, 'total': total, 'counted': counted}
    return _MARKET_STATE

def market_state_block():
    """یک خط حال بازار برای انتهای پیام سیگنال"""
    st = ensure_market_state()
    up = int(st.get('up') or 0)
    down = int(st.get('down') or 0)
    trend = build_market_trend_line(up, down)
    if not trend:
        return ""
    return f"روند بازار {trend} تعداد ارزهای مثبت {up} تعداد ارزهای منفی {down}\n"

# ---------- پایش اعلانات «حذف ارز» در صرافی ----------
DELIST_SECTION_URL = "https://support.toobit.com/api/v2/help_center/en-us/articles/search.json?query=delist&per_page=20"
DELIST_ARTICLE_URL = "https://support.toobit.com/api/v2/help_center/en-us/articles/{id}.json"
DELIST_CHECK_INTERVAL = 6 * 3600     # هر ۶ ساعت یک‌بار اعلانات چک می‌شود
DELIST_CLOSE_BEFORE = 3 * 3600       # سه ساعت مانده به زمان حذف، معامله بسته می‌شود
DELIST_MAX_PER_RUN = 8

_MONTHS_EN = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
    'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
}


def real_now_ts():
    """زمان واقعی UTC به epoch (مستقل از ساعت داخلی برنامه)"""
    return datetime.now(timezone.utc).timestamp()


def ts_to_iran_str(ts):
    """epoch واقعی → تاریخ شمسی و ساعت تهران"""
    try:
        dt = datetime.fromtimestamp(float(ts), timezone(timedelta(hours=3, minutes=30)))
        jd = jdatetime.date.fromgregorian(date=dt.date())
        return f"{jd.year}/{jd.month:02d}/{jd.day:02d} ساعت {dt.hour:02d}:{dt.minute:02d}"
    except Exception:
        return "-"


def fetch_delist_announcements():
    """لیست اعلان‌های بخش «حذف ارز فیوچرز» صرافی توبیت: [(id, title)]"""
    try:
        r = requests.get(DELIST_SECTION_URL, headers={'User-Agent': 'Mozilla/5.0'}, timeout=25)
        if r.status_code != 200:
            return []
        j = r.json() or {}
        results = j.get('results') or j.get('articles') or []
        items = []
        for a in results:
            title = a.get('title') or ''
            # فقط اعلانات حذف قراردادهای فیوچرز (اعلانات اسپات نادیده گرفته می‌شوند)
            if (a.get('id') and re.search(r'delist', title, re.I)
                    and re.search(r'(future|perpetual|contract|swap)', title, re.I)):
                items.append((str(a['id']), title))
        return items
    except Exception:
        return []


def parse_delist_deadline_utc(text):
    """زمان حذف از متن اعلان (UTC) → epoch واقعی"""
    m = re.search(r'(\d{1,2}):(\d{2})\s*,?\s*([A-Za-z]+)\s+(\d{1,2})\s*,?\s*(\d{4})\s*\(UTC\)', text)
    if m:
        try:
            month = _MONTHS_EN.get(m.group(3).lower())
            if month:
                dt = datetime(int(m.group(5)), month, int(m.group(4)),
                              int(m.group(1)), int(m.group(2)), tzinfo=timezone.utc)
                return dt.timestamp()
        except Exception:
            pass
    m2 = re.search(r'(\d{4})-(\d{2})-(\d{2})\s+(\d{1,2}):(\d{2})(?::\d{2})?\s*\(?UTC\)?', text, re.I)
    if m2:
        try:
            dt = datetime(int(m2.group(1)), int(m2.group(2)), int(m2.group(3)),
                          int(m2.group(4)), int(m2.group(5)), tzinfo=timezone.utc)
            return dt.timestamp()
        except Exception:
            pass
    return None


def fetch_delist_symbols(article_id):
    """نمادهای اعلان حذف فیوچرز توبیت + زمان حذف (None یعنی خطا)"""
    try:
        r = requests.get(DELIST_ARTICLE_URL.format(id=article_id),
                         headers={'User-Agent': 'Mozilla/5.0'}, timeout=25)
        if r.status_code != 200:
            return None
        j = r.json() or {}
        body = ((j.get('article') or {}).get('body')) or ''
        if not body:
            return None
        text = re.sub(r'<[^>]+>', ' ', body)
        for a, b in (('&nbsp;', ' '), ('&#39;', "'"), ('&amp;', '&'), ('&quot;', '"')):
            text = text.replace(a, b)
        upper_text = text.upper()
        symbols = set(re.findall(r'\b([A-Z0-9]{2,15})-SWAP-USDT\b', upper_text))
        symbols.update(re.findall(r'\b([A-Z0-9]{2,15})USDT\b', upper_text))
        return symbols, parse_delist_deadline_utc(text)
    except Exception:
        return None


def check_delist_announcements(app_data, trades, current_ts):
    """هر ۶ ساعت اعلانات حذف ارز خوانده می‌شود؛ برای معاملهٔ بازِ در خطر، زمان حذف ذخیره می‌شود"""
    now = real_now_ts()
    try:
        last_check = float(app_data.get('delist_last_check') or 0)
    except Exception:
        last_check = 0.0
    if now - last_check < DELIST_CHECK_INTERVAL:
        return

    announcements = fetch_delist_announcements()
    if not announcements:
        return  # صفحه در دسترس نبود؛ دفعهٔ بعد تلاش می‌شود

    app_data['delist_last_check'] = int(now)
    seen = set(str(x) for x in (app_data.get('delist_seen_ids') or []))
    open_trades = [t for t in trades if t.get('status') == 'OPEN']

    processed = 0
    for aid, title in announcements:
        if aid in seen or processed >= DELIST_MAX_PER_RUN:
            continue
        processed += 1
        result = fetch_delist_symbols(aid)
        if result is None:
            continue  # خطا → «دیده‌شده» علامت نمی‌شود تا بعداً دوباره تلاش شود
        symbols, deadline = result
        seen.add(aid)
        # فقط اعلان‌هایی که زمان حذفشان مشخص و مربوط به آیندهٔ نزدیک است
        if deadline is None or deadline < real_now_ts() - 86400:
            continue
        for trade in open_trades:
            base = (trade.get('symbol') or '').upper().replace('_USDT', '')
            if not base or base not in symbols or trade.get('delist_ts'):
                continue
            trade['delist_ts'] = float(deadline)
            trade['delist_announce_title'] = title
            name = clean_symbol(trade.get('symbol', '')).lower()
            when = ts_to_iran_str(deadline)
            msg = (
                "اعلان حذف ارز در صرافی\n"
                f"{name}\n"
                f"زمان حذف : {when}\n"
                "برنامه : تا ۳ ساعت مانده به حذف نگه داشته می‌شود تا شاید tp بخورد،\n"
                "اگر tp نخورد ۳ ساعت قبل از حذف بسته می‌شود"
            )
            send_telegram_message(REPORT_BOT_TOKEN, [PERSONAL_ID], msg)

    app_data['delist_seen_ids'] = list(seen)[-300:]


# ================== مدیریت سرمایه جدید (۱۸ دسته - ۵۰ پله‌ای - فعلاً غیرفعال) ==================
# برای فعال‌سازی هنگام شروع ترید واقعی فقط CAPITAL_MANAGEMENT_ENABLED را True کن.
CAPITAL_MANAGEMENT_ENABLED = False

# قانون معاملات بحرانی: با رسیدن معاملات باز به ۴۸، ۳ معامله قدیمی پرسود بسته می‌شود
CRITICAL_CLOSE_ENABLED = False
W_CATEGORY_ENABLED = False
CRITICAL_OPEN_LIMIT = 48
CRITICAL_CLOSE_COUNT = 3

CONTRACT_DETAIL_URL = "https://api.toobit.com/api/v1/exchangeInfo"

CAPITAL_SETTINGS = {
    'total_capital': 10.0,         # شروع دسته اول از ۱۰ دلار
    'max_trades': 50,              # سرمایه روی ۵۰ معامله تقسیم می‌شود
    'min_per_trade': 0.20,         # کف مارجین هر معامله (۲۰ سنت)
    'max_per_trade': 10000.0,      # سقف مارجین هر معامله (۱۰,۰۰۰ دلار)
    'default_leverage': 6,
    'allow_tier_downgrade': False, # False: پس از ورود به دسته بالاتر مبلغ کم نمی‌شود | True: فقط با لمس کف دسته قبلی برمی‌گردد
}

# جدول ۱۸ دسته مدیریت سرمایه ۵۰ پله‌ای: (کف سرمایه، سقف سرمایه، مارجین هر معامله به دلار)
CAPITAL_TIERS = [
    (10.0, 25.0, 0.20),            # دسته 1:  10 الی 25 دلار -> 20 سنت
    (25.0, 50.0, 0.50),            # دسته 2:  25 الی 50 دلار -> 50 سنت
    (50.0, 100.0, 1.0),            # دسته 3:  50 الی 100 دلار -> 1 دلار
    (100.0, 200.0, 2.0),           # دسته 4:  100 الی 200 دلار -> 2 دلار
    (200.0, 400.0, 4.0),           # دسته 5:  200 الی 400 دلار -> 4 دلار
    (400.0, 800.0, 8.0),           # دسته 6:  400 الی 800 دلار -> 8 دلار
    (800.0, 1600.0, 16.0),         # دسته 7:  800 الی 1600 دلار -> 16 دلار
    (1600.0, 3200.0, 32.0),        # دسته 8:  1600 الی 3200 دلار -> 32 دلار
    (3200.0, 6400.0, 64.0),        # دسته 9:  3200 الی 6400 دلار -> 64 دلار
    (6400.0, 12800.0, 128.0),      # دسته 10: 6400 الی 12800 دلار -> 128 دلار
    (12800.0, 25600.0, 256.0),     # دسته 11: 12800 الی 25600 دلار -> 256 دلار
    (25600.0, 51200.0, 512.0),     # دسته 12: 25600 الی 51200 دلار -> 512 دلار
    (51200.0, 102400.0, 1024.0),   # دسته 13: 51200 الی 102400 دلار -> 1024 دلار
    (102400.0, 204800.0, 2048.0),  # دسته 14: 102400 الی 204800 دلار -> 2048 دلار
    (204800.0, 409600.0, 4096.0),  # دسته 15: 204800 الی 409600 دلار -> 4096 دلار
    (409600.0, 819200.0, 8192.0),  # دسته 16: 409600 الی 819200 دلار -> 8192 دلار
    (819200.0, 1638400.0, 10000.0),# دسته 17: 819200 الی 1638400 دلار -> 10000 دلار
    (1638400.0, float('inf'), 10000.0),  # دسته 18: بالای 1638400 دلار -> ثابت 10000 دلار
]

_contract_details_cache = {}


def get_contract_details():
    """جزئیات قراردادهای فیوچرز USDT-M توبیت (فقط contracts و بدون بازار اسپات) — یک‌بار خوانده و کش می‌شود"""
    global _contract_details_cache
    if _contract_details_cache:
        return _contract_details_cache
    try:
        r = requests.get(CONTRACT_DETAIL_URL, headers={'User-Agent': 'Mozilla/5.0'}, timeout=20)
        data = (r.json() or {}).get('contracts') or []
        cache = {}
        for c in data:
            if not isinstance(c, dict):
                continue
            raw_sym = str(c.get('symbol') or '').strip().upper()
            status = str(c.get('status') or '').strip().upper()
            quote_asset = str(c.get('quoteAsset') or '').strip().upper()
            # فقط قراردادهای فعال فیوچرز USDT-M (-SWAP-USDT) و حذف کامل اسپات
            sym = from_toobit_symbol(raw_sym)
            if not sym:
                continue
            if quote_asset and quote_asset != 'USDT':
                continue
            if status and status != 'TRADING':
                continue
            min_vol = 1.0
            for flt in (c.get('filters') or []):
                if isinstance(flt, dict) and flt.get('filterType') == 'LOT_SIZE':
                    try:
                        min_vol = float(flt.get('minQty') or 1.0)
                    except Exception:
                        min_vol = 1.0
                    break
            try:
                contract_size = float(c.get('contractMultiplier') or c.get('contractSize') or 1.0)
            except Exception:
                contract_size = 1.0
            _TOOBIT_SYMBOL_MAP[sym] = raw_sym
            cache[sym] = {
                'symbol': sym,
                'exchangeSymbol': raw_sym,
                'contractSize': contract_size,
                'minVol': min_vol,
                'status': status or 'TRADING',
            }
        if cache:
            _contract_details_cache = cache
    except Exception:
        pass
    return _contract_details_cache


def get_wallet_capital(settings=None):
    """موجودی کل"""
    s = settings or CAPITAL_SETTINGS
    try:
        return max(0.0, float(s.get('total_capital', 0)))
    except Exception:
        return 0.0


def get_capital_tier_index(capital=None, app_data=None, settings=None):
    """تعیین اندیس دسته فعلی از ۱۸ دسته مدیریت سرمایه (با حفظ دسته تاچ‌شده)"""
    s = settings or CAPITAL_SETTINGS
    if capital is None:
        capital = get_wallet_capital(s)
    try:
        capital = float(capital)
    except Exception:
        return 0

    raw_idx = 0
    for i, (lo, hi, _val) in enumerate(CAPITAL_TIERS):
        if capital >= lo:
            raw_idx = i
        else:
            break

    if not isinstance(app_data, dict):
        return raw_idx

    saved_idx = app_data.get('capital_tier_index')
    if saved_idx is None:
        app_data['capital_tier_index'] = raw_idx
        return raw_idx

    try:
        cur_idx = max(0, min(len(CAPITAL_TIERS) - 1, int(saved_idx)))
    except Exception:
        cur_idx = raw_idx

    # ارتقا به دسته بالاتر به محض لمس کف دسته جدید
    while cur_idx + 1 < len(CAPITAL_TIERS) and capital >= CAPITAL_TIERS[cur_idx + 1][0]:
        cur_idx += 1

    # در صورت فعال بودن allow_tier_downgrade، فقط با لمس کف دسته قبلی برمی‌گردد
    if s.get('allow_tier_downgrade', False):
        while cur_idx > 0 and capital <= CAPITAL_TIERS[cur_idx - 1][0]:
            cur_idx -= 1

    app_data['capital_tier_index'] = cur_idx
    return cur_idx


def get_margin_per_trade(capital=None, app_data=None, settings=None):
    """مارجین هر معامله بر اساس ۱۸ دسته مدیریت سرمایه (سقف ۱۰,۰۰۰ دلار)"""
    s = settings or CAPITAL_SETTINGS
    if capital is None:
        capital = get_wallet_capital(s)
    try:
        capital = float(capital)
    except Exception:
        return 0.0
    if capital <= 0:
        return 0.0

    min_per = float(s.get('min_per_trade', 0.20))
    max_per = float(s.get('max_per_trade', 10000.0))

    tier_idx = get_capital_tier_index(capital, app_data=app_data, settings=s)
    size = float(CAPITAL_TIERS[tier_idx][2])
    return min(max(size, min_per), max_per)


def get_total_slots(capital=None, app_data=None, settings=None):
    """حداکثر تعداد معاملات همزمان مجاز (سقف ۵۰ معامله)"""
    s = settings or CAPITAL_SETTINGS
    if capital is None:
        capital = get_wallet_capital(s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    if per <= 0:
        return 0
    try:
        affordable = int(math.floor(float(capital) / per))
    except Exception:
        return 0
    return max(0, min(int(s.get('max_trades', 50)), affordable))


def count_open_trades(trades):
    """تعداد معاملات باز"""
    return len([t for t in trades if t.get('status') == 'OPEN'])


def get_free_slots(trades, app_data=None, settings=None):
    """ظرفیت خالی برای معاملهٔ جدید"""
    s = settings or CAPITAL_SETTINGS
    capital = get_wallet_capital(s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    if per <= 0:
        return 0
    return max(0, get_total_slots(capital, app_data=app_data, settings=s) - count_open_trades(trades))


def get_available_margin(trades, app_data=None, settings=None):
    """مارجین آزاد = موجودی − مارجین معاملات باز"""
    s = settings or CAPITAL_SETTINGS
    capital = get_wallet_capital(s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    if per <= 0:
        return 0.0
    locked = 0.0
    for t in trades:
        if t.get('status') == 'OPEN':
            try:
                locked += float(t.get('cap_margin') or per)
            except Exception:
                locked += per
    return max(0.0, capital - locked)


def get_min_order_notional(symbol, price):
    """کوچک‌ترین سفارش ممکن این ارز به دلار (۱ قرارداد)"""
    c = get_contract_details().get(symbol)
    if not c or not price:
        return None
    try:
        min_vol = float(c.get('minVol') or 1)
        contract_size = float(c.get('contractSize') or 0)
        if contract_size <= 0:
            return None
        return min_vol * contract_size * float(price)
    except Exception:
        return None


def get_position_size(symbol, price, leverage=None, margin=None, app_data=None, settings=None):
    """تعداد قرارداد و مارجین لازم برای یک معامله طبق سهم تعیین‌شده"""
    s = settings or CAPITAL_SETTINGS
    lev = float(leverage or s.get('default_leverage', 6))
    if lev <= 0:
        lev = float(s.get('default_leverage', 6))
    if margin is None:
        margin = get_margin_per_trade(get_wallet_capital(s), app_data=app_data, settings=s)
    margin = float(margin)
    c = get_contract_details().get(symbol)
    if not c or not price or float(price) <= 0 or margin <= 0:
        return None
    try:
        contract_size = float(c.get('contractSize') or 0)
        min_vol = float(c.get('minVol') or 1)
        if contract_size <= 0:
            return None
        budget = margin * lev
        min_notional = min_vol * contract_size * float(price)
        if budget < min_notional:
            return {'contracts': 0, 'notional': 0.0, 'margin_used': 0.0, 'leverage': lev}
        raw_contracts = budget / (contract_size * float(price))
        if min_vol >= 1:
            contracts = int(math.floor(raw_contracts))
        else:
            contracts = round(math.floor(raw_contracts / min_vol) * min_vol, 8)
        if contracts < min_vol:
            return {'contracts': 0, 'notional': 0.0, 'margin_used': 0.0, 'leverage': lev}
        notional = contracts * contract_size * float(price)
        return {
            'contracts': contracts,
            'notional': notional,
            'margin_used': notional / lev,
            'leverage': lev,
        }
    except Exception:
        return None


def capital_check(symbol, price, trades, leverage=None, app_data=None, settings=None):
    """آیا از نظر مدیریت سرمایه می‌توان این معامله را گرفت؟
    ارزهایی که حداقل سفارششان از سهم ما بیشتر است رد می‌شوند.
    خروجی: (allowed, reason, size_info)"""
    s = settings or CAPITAL_SETTINGS
    capital = get_wallet_capital(s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    if per <= 0:
        return False, 'سرمایه صفر است', None
    if get_free_slots(trades, app_data=app_data, settings=s) <= 0:
        return False, 'ظرفیت معاملات باز پر است', None
    if get_available_margin(trades, app_data=app_data, settings=s) < per:
        return False, 'مارجین آزاد کافی نیست', None
    if not get_contract_details():
        return True, 'ok', None
    size = get_position_size(symbol, price, leverage, per, app_data=app_data, settings=s)
    if not size or size.get('contracts', 0) <= 0:
        return False, 'حداقل سفارش این ارز از سهم ما بیشتر است', None
    return True, 'ok', size


def capital_summary(trades, app_data=None, settings=None):
    """خلاصهٔ وضعیت سرمایه برای گزارش"""
    s = settings or CAPITAL_SETTINGS
    capital = get_wallet_capital(s)
    tier_idx = get_capital_tier_index(capital, app_data=app_data, settings=s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    total_slots = get_total_slots(capital, app_data=app_data, settings=s)
    return {
        'capital': capital,
        'tier_number': tier_idx + 1,
        'margin_per_trade': per,
        'usable_slots': total_slots,
        'open_trades': count_open_trades(trades),
        'free_slots': get_free_slots(trades, app_data=app_data, settings=s),
        'available_margin': get_available_margin(trades, app_data=app_data, settings=s),
    }


def handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=None):
    """اگر تعداد معاملات باز (گذشته + امروز) به مرز ۴۸ برسد،
    هر بار ۳ تا از قدیمی‌ترین معاملات در سود (با بیشترین سود مثبت) بسته می‌شوند.
    خروجی این معاملات با وضعیت critical_tp ثبت می‌شود و در محاسبات tp/stop روزانه شمرده نمی‌شود."""
    if not CRITICAL_CLOSE_ENABLED:
        return 0
    if count_open_trades(trades) < CRITICAL_OPEN_LIMIT:
        return 0

    candidates = []
    today_norm = today_str.replace(' ', '/')
    for t in trades:
        if t.get('status') != 'OPEN':
            continue
        sym = t.get('symbol')
        ticker = (market_overview or {}).get(sym) or {}
        cur_price = 0.0
        try:
            cur_price = float(ticker.get('lastPrice') or 0)
        except Exception:
            cur_price = 0.0
        if cur_price <= 0:
            try:
                df_c = get_candles(sym, resolution=60, num_candles=1)
                if df_c is not None and len(df_c) > 0:
                    cur_price = float(df_c['close'].iloc[-1])
            except Exception:
                cur_price = 0.0
        if cur_price <= 0:
            continue

        cat_id = t.get('category_id') or '30_40'
        cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
        trade_type = cat_info.get('trade_type', 'short')
        t_lev = t.get('leverage') or cat_info.get('leverage', 6)
        try:
            entry_p = float(t.get('entry') or 0)
        except Exception:
            entry_p = 0.0
        if entry_p <= 0:
            continue

        if trade_type == 'short':
            live_pnl = calculate_short_pnl(entry_p, cur_price, leverage=t_lev)
        else:
            live_pnl = calculate_long_pnl(entry_p, cur_price, leverage=t_lev)

        # فقط معاملاتی که واقعاً در سود مثبت هستند بسته می‌شوند
        if live_pnl <= 0:
            continue

        open_norm = str(t.get('open_time') or '').replace(' ', '/')
        is_today = (open_norm == today_norm)
        try:
            open_ts = float(t.get('open_timestamp') or current_ts)
        except Exception:
            open_ts = float(current_ts)

        vol_val = 0.0
        try:
            vol_val = float(ticker.get('amount24') or 0)
        except Exception:
            vol_val = 0.0

        candidates.append({
            'trade': t,
            'price': cur_price,
            'live_pnl': live_pnl,
            'is_today': is_today,
            'open_ts': open_ts,
            'vol_str': format_volume(vol_val),
        })

    if not candidates:
        return 0

    # اولویت با معاملات روزهای گذشته، سپس بیشترین سود مثبت، و در سود برابر قدیمی‌ترین معامله
    candidates.sort(key=lambda x: (x['is_today'], -x['live_pnl'], x['open_ts']))
    to_close = candidates[:CRITICAL_CLOSE_COUNT]

    closed_count = 0
    for item in to_close:
        t = item['trade']
        cat_id = t.get('category_id') or '30_40'
        cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
        exit_price = round_price(item['price'])
        pnl = round(float(item['live_pnl']), 2)

        t['status'] = 'critical_tp'
        t['close_reason'] = 'critical_limit'
        t['close_time'] = today_str
        t['close_timestamp'] = int(current_ts)
        t['close_date_str'] = current_date_str
        t['close_price'] = exit_price
        t['pnl'] = pnl

        start_ts = t.get('open_timestamp', int(current_ts))
        start_date_str = t.get('open_date_str') or format_shamsi_from_timestamp(start_ts)
        duration_str = calculate_duration_str(start_ts, int(current_ts))
        t['duration_str'] = duration_str

        # شمارنده معاملات بحرانی امروز (جدا از tp/stop عادی)
        today_crit_trades = [
            x for x in trades
            if str(x.get('close_time') or '').replace(' ', '/') == today_norm
            and x.get('status') == 'critical_tp'
        ]
        critical_num = len(today_crit_trades)

        # وضعیت tp و stop عادی امروز (معاملات بحرانی در این شمارش لحاظ نمی‌شوند)
        today_normal_closed = [
            x for x in trades
            if str(x.get('close_time') or '').replace(' ', '/') == today_norm
            and x.get('status') in ['tp', 'stop']
        ]
        daily_tp_count = len([x for x in today_normal_closed if x.get('status') == 'tp'])
        daily_stop_count = len([x for x in today_normal_closed if x.get('status') == 'stop'])

        msg_crit = generate_critical_exit_message(
            t['symbol'],
            entry_level_cat_name(t['entry'], t['low'], cat_id),
            t.get('growth', 0.0),
            t.get('low', 0.0),
            t.get('high', 0.0),
            t.get('entry', 0.0),
            t.get('tp', 0.0),
            t.get('stop', 0.0),
            item['vol_str'],
            start_date_str,
            current_date_str,
            duration_str,
            critical_num,
            pnl,
            daily_tp_count=daily_tp_count,
            daily_stop_count=daily_stop_count,
            release_flag=t.get('release_entry'),
            close_price=exit_price,
        )
        if isinstance(pending_cascades, dict):
            pending_cascades.pop((t.get('symbol') or '').upper(), None)
        send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], msg_crit)
        send_telegram_message(get_exit_token(), [cat_info['report_channel']], msg_crit)
        closed_count += 1

    return closed_count


def process_markets(app_data):
    trades = app_data.get('trades', [])
    is_paused = bool(app_data.get('bot_paused', False))
    market_overview = get_market_overview()
    _MARKET_CTX['app_data'] = app_data
    _MARKET_CTX['overview'] = market_overview
    market_trend = get_overall_market_trend(market_overview)
    symbols = list(market_overview.keys())
    
    current_ts = iran_time.timestamp()
    pending_cascades = app_data.setdefault('pending_cascades', {})
    # پاک‌سازی خودکار پشتبندهایی که از مهلت ۱۲ ساعته آن‌ها گذشته است
    for _pk in list(pending_cascades.keys()):
        try:
            _exp = float(pending_cascades[_pk].get('expires_ts') or 0)
        except Exception:
            _exp = 0.0
        if _exp <= 0 or current_ts > _exp:
            pending_cascades.pop(_pk, None)
    open_symbols = set([t['symbol'] for t in trades if t['status'] == 'OPEN'])

    # پایش اعلانات حذف ارز در صرافی (هر ۶ ساعت)
    check_delist_announcements(app_data, trades, current_ts)

    # ارزهایی که اعلان حذف دارند: معاملهٔ جدید روی آن‌ها باز نمی‌شود
    delist_symbols = set()
    for t in trades:
        dts = t.get('delist_ts')
        if dts and float(dts) + 86400 > real_now_ts():
            delist_symbols.add((t.get('symbol') or '').upper())

    # اگر ارزی از صرافی حذف شود (قیمت نداشته باشد) معاملهٔ بازِ آن بسته می‌شود
    if len(symbols) > 100:
        symbol_set = set(symbols)
        closed_delisted = 0
        for t in trades:
            if t.get('status') == 'OPEN' and t.get('symbol') not in symbol_set:
                t['status'] = 'closed'
                t['close_reason'] = 'delisted'
                t['close_price'] = t.get('entry', 0)
                t['pnl'] = 0.0
                t['close_time'] = today_str
                t['close_timestamp'] = int(current_ts)
                closed_delisted += 1
        if closed_delisted:
            print(f"delisted open trades closed: {closed_delisted}")
            open_symbols = set([t['symbol'] for t in trades if t['status'] == 'OPEN'])
    
    for symbol in symbols:
        ticker = market_overview[symbol]
        
        # Fast pre-filter: skip coins with <15% 24h change unless they have an open trade or pending cascade
        if symbol not in open_symbols and symbol.upper() not in pending_cascades:
            try:
                t_high = float(ticker.get('high24Price', 0))
                t_low = float(ticker.get('lower24Price', 0))
                if t_low <= 0 or (((t_high - t_low) / t_low) * 100) < 15.0:
                    continue
            except Exception:
                continue

        df = get_candles(symbol)
        if df is None or len(df) < 2:
            continue
            
        current_close = float(df['close'].iloc[-1])
        low_24h = float(df['low'].min())
        high_24h = float(df['high'].max())
        total_volume_usdt = df['volume'].sum()
        vol_str = format_volume(total_volume_usdt)
        
        growth = 0
        if low_24h > 0:
            growth = ((high_24h - low_24h) / low_24h) * 100

        valid_cats = get_valid_categories(growth)
        open_trades_for_symbol = [t for t in trades if t['symbol'] == symbol and t['status'] == 'OPEN']
        
        for trade in open_trades_for_symbol:
            cat_id = trade.get('category_id') or '30_40'
            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            
            exit_type = None
            exit_price = None

            # بررسی برخورد قیمت لحظه‌ای (close) و همچنین سقف و کف (high / low) در زمان خاموشی ربات با tp یا stop
            try:
                start_iran_check = float(trade.get('last_seen_ts') or trade.get('open_timestamp') or current_ts)
            except Exception:
                start_iran_check = float(current_ts)
            start_utc_check = start_iran_check - 12600

            candle_low_hit = current_close
            candle_high_hit = current_close
            try:
                if 'time' in df.columns:
                    c_times = df['time'].astype(float)
                    if float(c_times.max()) > 1e11:
                        c_times = c_times / 1000.0
                    # کندل ساعتی جاری که بازهٔ زمان خاموشی را پوشش می‌دهد
                    c_mask = (c_times + 3600) >= start_utc_check
                    if bool(c_mask.any()):
                        # برای کندل‌هایی که قبل از باز شدن معامله شروع شده‌اند، فقط اگر کل کندل بعد از باز شدن معامله است از سقف/کف ساعتی مستقیم استفاده کن
                        open_utc_ts = float(trade.get('open_timestamp') or current_ts) - 12600
                        after_open_mask = c_times >= open_utc_ts
                        if bool(after_open_mask.any()):
                            candle_low_hit = min(candle_low_hit, float(df.loc[after_open_mask, 'low'].min()))
                            candle_high_hit = max(candle_high_hit, float(df.loc[after_open_mask, 'high'].max()))
            except Exception:
                pass
            
            if trade_type == 'short':
                if current_close <= trade['tp'] or candle_low_hit <= trade['tp']:
                    exit_type = 'tp'
                    exit_price = trade['tp']
                elif current_close >= trade['stop'] or candle_high_hit >= trade['stop']:
                    exit_type = 'stop'
                    exit_price = trade['stop']
            else: # long
                if current_close >= trade['tp'] or candle_high_hit >= trade['tp']:
                    exit_type = 'tp'
                    exit_price = trade['tp']
                elif current_close <= trade['stop'] or candle_low_hit <= trade['stop']:
                    exit_type = 'stop'
                    exit_price = trade['stop']

            # اگر در کندل ساعتی جاری (که قبل از باز شدن معامله شروع شده) یا در فاصلهٔ خاموشی ۵ دقیقه‌ای،
            # سقف یا کف کندل به tp یا stop نزدیک/برخورد کرده ولی از روی کندل ۱ ساعته مشخص نبود، با کندل ۱ دقیقه‌ای دقیق چک کن
            if exit_type is None:
                try:
                    last_c_low = float(df['low'].iloc[-1])
                    last_c_high = float(df['high'].iloc[-1])
                    possible_touch = (
                        (last_c_low <= trade['tp'] or last_c_high >= trade['stop'])
                        if trade_type == 'short'
                        else (last_c_high >= trade['tp'] or last_c_low <= trade['stop'])
                    )
                    if possible_touch:
                        touch_res = first_touch_after(symbol, trade['tp'], trade['stop'], start_utc_check, trade_type)
                        if touch_res in ('tp', 'stop'):
                            exit_type = touch_res
                            exit_price = trade['tp'] if touch_res == 'tp' else trade['stop']
                except Exception:
                    pass

            # ارزی که اعلان حذف دارد: ۳ ساعت مانده به زمان حذف با قیمت بازار بسته می‌شود
            if exit_type is None and trade.get('delist_ts') is not None:
                deadline_ts = float(trade.get('delist_ts') or 0)
                close_at = deadline_ts - DELIST_CLOSE_BEFORE if deadline_ts > 0 else real_now_ts()
                if real_now_ts() >= close_at:
                    exit_type = 'delist'
                    exit_price = current_close

            if exit_type == 'delist':
                trade['status'] = 'closed'
                trade['close_reason'] = 'delist_announcement'
                trade['close_time'] = today_str
                trade['close_timestamp'] = int(current_ts)
                trade['close_date_str'] = current_date_str
                trade['close_price'] = exit_price

                trade_lev = trade.get('leverage') or cat_info.get('leverage', 6)
                if trade_type == 'short':
                    pnl = calculate_short_pnl(trade['entry'], exit_price, leverage=trade_lev)
                else:
                    pnl = calculate_long_pnl(trade['entry'], exit_price, leverage=trade_lev)
                trade['pnl'] = pnl
                trade['duration_str'] = calculate_duration_str(trade.get('open_timestamp', int(current_ts)), int(current_ts))

                name = clean_symbol(symbol).lower()
                pnl_str = f"+{pnl:.0f} %" if pnl > 0 else f"{pnl:.0f} %"
                pnl_kind = "سود" if pnl > 0 else ("ضرر" if pnl < 0 else "بدون سود و ضرر")
                when = ts_to_iran_str(trade['delist_ts']) if float(trade.get('delist_ts') or 0) > 0 else 'نامشخص'
                msg_delist = (
                    f"ارز {name} به دلیل حذف از صرافی با {pnl_kind} {pnl_str} بسته شد\n"
                    f"دسته بندی {cat_info['name_fa'].replace('+','')}\n"
                    f"قیمت بسته شدن : {exit_price}\n"
                    f"زمان حذف در صرافی : {when}\n"
                    f"پایان :\n{current_date_str}"
                )
                send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN, CHANNEL_REPORT_MAIN], msg_delist)
                continue

                    
            if exit_type:
                # اگر در فاصلهٔ خوابِ گیت‌هاب هم tp و هم stop رد شده باشند،
                # ترتیب واقعی برخورد را از کندل‌های ۱ دقیقه‌ای می‌گیریم
                # (این درخواست فقط برای معاملاتی زده می‌شود که همین حالا خروج می‌خورند)
                try:
                    start_iran = float(trade.get('last_seen_ts') or trade.get('open_timestamp') or current_ts)
                except Exception:
                    start_iran = float(current_ts)
                real_order = first_touch_after(
                    symbol, trade['tp'], trade['stop'], start_iran - 12600, trade_type)
                if real_order and real_order != exit_type:
                    exit_type = real_order
                    exit_price = trade['tp'] if real_order == 'tp' else trade['stop']

                trade['status'] = exit_type
                trade['close_time'] = today_str
                trade['close_timestamp'] = int(current_ts)
                trade['close_date_str'] = current_date_str
                trade['close_price'] = exit_price
                if exit_type == 'stop':
                    trade['stop_high'] = max(
                        float(trade.get('high') or 0),
                        float(high_24h or 0),
                        float(exit_price or 0),
                    )
                
                start_date_str = trade.get('open_date_str') or format_shamsi_from_timestamp(trade.get('open_timestamp'))
                end_date_str = current_date_str
                start_ts = trade.get('open_timestamp', int(current_ts))
                end_ts = int(current_ts)
                duration_str = calculate_duration_str(start_ts, end_ts)
                trade['duration_str'] = duration_str
                
                trade_lev = trade.get('leverage') or cat_info.get('leverage', 6)
                if trade_type == 'short':
                    pnl = calculate_short_pnl(trade['entry'], exit_price, leverage=trade_lev)
                else:
                    pnl = calculate_long_pnl(trade['entry'], exit_price, leverage=trade_lev)
                trade['pnl'] = pnl
                
                neg_pct = trade.get('neg_pct') or (round(cat_info['entry_drop'] * 100, 1) if (cat_info['entry_drop'] * 100) % 1 != 0 else int(cat_info['entry_drop'] * 100))
                
                # تعداد خروجی‌های امروز در کانال اصلی (از ساعت ۰۰:۰۰ نیمه‌شب تا ۲۴ ساعت بعد):
                today_closed_trades = [
                    t for t in trades 
                    if str(t.get('close_time') or '').replace(' ', '/') == today_str.replace(' ', '/')
                    and t.get('status') in ['tp', 'stop']
                ]
                global_exit_count = len(today_closed_trades)
                daily_tp_count = len([t for t in today_closed_trades if t.get('status') == 'tp'])
                daily_stop_count = len([t for t in today_closed_trades if t.get('status') == 'stop'])
                exit_label_global = f"{global_exit_count}"
                
                # شماره ورود این معامله در دسته بندی + عدد ۱ برای کانال دسته بندی:
                entry_num_cat = trade.get('cat_entry_num')
                if not entry_num_cat:
                    same_day_trades = [t for t in trades if t.get('category_id') == cat_id and t.get('open_time') == trade.get('open_time')]
                    try:
                        entry_num_cat = same_day_trades.index(trade) + 1
                    except ValueError:
                        entry_num_cat = 1
                
                exit_label_cat = exit_label_global
                
                coin_num = trade.get('coin_trade_num') or get_coin_day_number(trades, trade, today_str, status=None)
                
                msg_main = generate_exit_message(
                    exit_type, symbol, entry_level_cat_name(trade['entry'], trade['low'], cat_id), trade['growth'], neg_pct, 
                    trade['low'], trade['high'], trade['entry'], trade['tp'], trade['stop'], 
                    vol_str, start_date_str, end_date_str, duration_str, exit_label_global, trade_type, coin_num,
                    trade.get('release_entry'), daily_tp_count=daily_tp_count, daily_stop_count=daily_stop_count
                )
                
                msg_cat = generate_exit_message(
                    exit_type, symbol, entry_level_cat_name(trade['entry'], trade['low'], cat_id), trade['growth'], neg_pct, 
                    trade['low'], trade['high'], trade['entry'], trade['tp'], trade['stop'], 
                    vol_str, start_date_str, end_date_str, duration_str, exit_label_cat, trade_type, coin_num,
                    trade.get('release_entry'), daily_tp_count=daily_tp_count, daily_stop_count=daily_stop_count
                )
                
                send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], msg_main)
                send_telegram_message(get_exit_token(), [cat_info['report_channel']], msg_cat)

                # در صورت استاپ، هر پشتبند در انتظار برای این ارز لغو می‌شود
                if exit_type == 'stop':
                    pending_cascades.pop(symbol.upper(), None)

                # اگر خروج با TP بود و معامله short بود: پشتبند با فیلتر تایم ۱۲ ساعته ثبت می‌شود
                # تا فقط در صورت فعال شدن نقطه ورود ظرف ۱۲ ساعت وارد معامله بعدی شود
                if exit_type == 'tp' and trade_type == 'short' and not is_paused:
                    cat_order = CAT_ORDER
                    if cat_id in cat_order:
                        t_tags = parse_release_tags(trade.get('release_entry'))
                        if is_plus_100_cat(cat_id):
                            # دسته‌های ۱۰۰٪ به بالا در همان دسته خود ادامه می‌دهند و خروجی‌ها در کانال +۱۰۰٪ می‌آید
                            next_cat_id = cat_id
                        elif 'w' in t_tags:
                            if not W_CATEGORY_ENABLED:
                                next_cat_id = None
                            elif cat_id == '30_40':
                                next_cat_id = '40_50'
                            elif cat_id == '40_50':
                                next_cat_id = '50_60'
                            else:
                                next_cat_id = None
                        else:
                            curr_idx = cat_order.index(cat_id)
                            next_idx = curr_idx + 1
                            next_cat_id = cat_order[next_idx] if next_idx < len(cat_order) else '30_40'

                        if next_cat_id:
                            next_already_traded = any(
                                t.get('symbol', '').upper() == symbol.upper()
                                and t.get('status') == 'OPEN'
                                for t in trades
                            )
                            next_cat_info = CATEGORIES[next_cat_id]
                            next_cat_enabled = next_cat_info.get('enabled', True)

                            _c_locked, _c_only, _c_eq, _c_blow, *_ = get_symbol_stop_state(
                                trades, symbol, current_ts, high_24h=high_24h, growth=growth, df=df)
                            c_plus100 = bool((_c_eq and growth >= 100) or is_plus_100_cat(next_cat_id))
                            if c_plus100:
                                c_tp_drop = 0.25
                                c_stop_rise = 0.225
                            else:
                                c_tp_drop = next_cat_info['tp_drop']
                                c_stop_rise = next_cat_info['stop_rise']

                            if (not next_already_traded and next_cat_enabled
                                    and not chain_cap_reached(trades, symbol, trade)):
                                _chain_n, _chain_cat = get_chain_info(trades, symbol, trade)
                                _bump = cascade_bump(_chain_cat, _chain_n + 1, trade.get('release_entry'))
                                next_entry = round_price(exit_price * _bump)
                                next_tp = round_price(next_entry * (1 - c_tp_drop))
                                next_stop = round_price(next_entry * (1 + c_stop_rise))
                                next_neg_pct = drop_to_percent(next_cat_info['entry_drop'])
                                c_leverage = (4 if c_plus100 else next_cat_info.get('leverage', 6))

                                pending_cascades[symbol.upper()] = {
                                    'symbol': symbol,
                                    'category_id': next_cat_id,
                                    'start_cat': _chain_cat,
                                    'step': _chain_n + 1,
                                    'growth': trade.get('growth', growth),
                                    'low': trade.get('low', low_24h),
                                    'high': trade.get('high', high_24h),
                                    'entry': next_entry,
                                    'tp': next_tp,
                                    'stop': next_stop,
                                    'neg_pct': next_neg_pct,
                                    'leverage': c_leverage,
                                    'release_entry': trade.get('release_entry') or '',
                                    'tp_close_ts': int(current_ts),
                                    'expires_ts': int(current_ts) + CASCADE_TIMEOUT_SECONDS,
                                }

            # آخرین زمانی که این معاملهٔ باز چک شد (برای تشخیص ترتیب tp/stop بعد از خوابِ ربات)
            if trade.get('status') == 'OPEN':
                trade['last_seen_ts'] = int(current_ts)

        if is_paused:
            continue

        # ---------- بررسی پشتبند در انتظار (فیلتر تایم ۱۲ ساعته) ----------
        p_key = symbol.upper()
        if p_key in pending_cascades:
            p_item = pending_cascades[p_key]
            p_exp = float(p_item.get('expires_ts') or 0)
            if current_ts > p_exp:
                # بیش از ۱۲ ساعت گذشته و تی‌پی بعدی فعال نشده → دیگر وارد این معامله نمی‌شود
                pending_cascades.pop(p_key, None)
            else:
                has_open_now = any(
                    t.get('symbol', '').upper() == p_key and t.get('status') == 'OPEN'
                    for t in trades
                )
                if is_critical_tp_locked_24h(trades, symbol, current_ts):
                    pending_cascades.pop(p_key, None)
                    continue
                if not has_open_now and p_key not in delist_symbols:
                    p_entry = float(p_item['entry'])
                    p_tp = float(p_item['tp'])
                    p_stop = float(p_item['stop'])
                    p_tp_close_utc = float(p_item.get('tp_close_ts') or 0) - 12600
                    p_tags = parse_release_tags(p_item.get('release_entry'))
                    if 'w' in p_tags:
                        if not W_CATEGORY_ENABLED:
                            pending_cascades.pop(p_key, None)
                            continue
                        p_gap = abs(current_close - p_entry) / p_entry if p_entry > 0 else 999.0
                        p_reached = (p_entry > 0 and p_gap <= ENTRY_MATCH_TOL)
                    else:
                        p_reached = (current_close >= p_entry) or price_returned_to_level(df, p_tp_close_utc, p_entry)
                    if p_reached and (p_tp < current_close < p_stop):
                        p_cat_id = p_item['category_id']
                        p_cat_info = CATEGORIES.get(p_cat_id, CATEGORIES['30_40'])
                        p_lev = p_item.get('leverage') or p_cat_info.get('leverage', 6)

                        if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
                            handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)

                        p_cap_ok = True
                        p_cap_size = None
                        if CAPITAL_MANAGEMENT_ENABLED:
                            p_cap_ok, _p_cap_reason, p_cap_size = capital_check(
                                symbol, p_entry, trades, leverage=p_lev, app_data=app_data)

                        if p_cap_ok:
                            cascade_trade = {
                                'symbol': symbol,
                                'category_id': p_cat_id,
                                'growth': p_item.get('growth', growth),
                                'low': p_item.get('low', low_24h),
                                'high': p_item.get('high', high_24h),
                                'entry': p_entry,
                                'tp': p_tp,
                                'stop': p_stop,
                                'neg_pct': p_item.get('neg_pct', drop_to_percent(p_cat_info['entry_drop'])),
                                'status': 'OPEN',
                                'open_time': today_str,
                                'open_timestamp': int(current_ts),
                                'open_date_str': current_date_str,
                                'close_time': '',
                                'close_price': 0.0,
                                'pnl': 0.0,
                                'leverage': p_lev,
                                'leg': 'tp'
                            }
                            trades.append(cascade_trade)

                            if CAPITAL_MANAGEMENT_ENABLED and p_cap_size:
                                cascade_trade['cap_contracts'] = p_cap_size['contracts']
                                cascade_trade['cap_margin'] = round(p_cap_size['margin_used'], 4)
                                cascade_trade['cap_notional'] = round(p_cap_size['notional'], 4)

                            c_tag = p_item.get('release_entry') or ''
                            if c_tag:
                                cascade_trade['release_entry'] = c_tag

                            today_trades = [t for t in trades if (t.get('open_time') or '').replace(' ', '/') == today_str.replace(' ', '/')]
                            existing_global = [int(t['global_entry_num']) for t in today_trades if t.get('global_entry_num') is not None]
                            global_entry_count = (max(existing_global) + 1) if existing_global else len(today_trades)

                            existing_cat = [int(t['cat_entry_num']) for t in today_trades if t.get('category_id') == p_cat_id and t.get('cat_entry_num') is not None]
                            cat_entry_count = (max(existing_cat) + 1) if existing_cat else 1

                            cascade_trade['cat_entry_num'] = cat_entry_count
                            cascade_trade['global_entry_num'] = global_entry_count

                            c_coin_num = get_coin_day_number(trades, cascade_trade, today_str)
                            cascade_trade['coin_trade_num'] = c_coin_num
                            c_zflag = cascade_trade.get('release_entry')
                            c_msg_main = generate_entry_message(
                                'short', symbol, entry_level_cat_name(p_entry, cascade_trade['low'], p_cat_id),
                                cascade_trade['growth'], cascade_trade['neg_pct'],
                                cascade_trade['low'], cascade_trade['high'], p_entry, p_tp, p_stop, vol_str, current_date_str,
                                coin_num=c_coin_num, daily_count=global_entry_count, release_flag=c_zflag
                            )
                            c_msg_cat = generate_entry_message(
                                'short', symbol, entry_level_cat_name(p_entry, cascade_trade['low'], p_cat_id),
                                cascade_trade['growth'], cascade_trade['neg_pct'],
                                cascade_trade['low'], cascade_trade['high'], p_entry, p_tp, p_stop, vol_str, current_date_str,
                                coin_num=c_coin_num, daily_count=global_entry_count, release_flag=c_zflag
                            )

                            send_telegram_message(SELL_BOT_TOKEN, [PERSONAL_ID, p_cat_info['entry_channel']], c_msg_main)
                            send_telegram_message(SELL_BOT_TOKEN, [p_cat_info['report_channel']], c_msg_cat)
                            pending_cascades.pop(p_key, None)
                            continue
                # تا زمانی که پشتبند در مهلت ۱۲ ساعته منتظر فعال شدن است، ورود عادی جدید باز نمی‌شود
                if p_key in pending_cascades:
                    continue

        # تفکیک حرکت از پایین به بالا (معاملات عادی) از ریزش فاندامنتالی (دسته w)
        # ارزهایی که قبلاً در ۲۴ ساعت اخیر به عنوان ارز رشد کرده (۳۰٪ تا ۱۰۰٪ به بالا) معامله شده‌اند، وارد w نمی‌شوند
        is_up_move = is_bottom_to_top_move(df)
        is_w_mode = (
            W_CATEGORY_ENABLED
            and (not is_up_move)
            and (not has_normal_pumped_trade_24h(trades, symbol, current_ts))
            and is_w_sudden_drop(df, max_pre_range=10.0, min_drop=15.0)
        )
        if not is_up_move and not is_w_mode:
            continue

        # قانون قفل بعد از استاپ:
        # - تا ۱ روز (۲۴ ساعت): قفل کامل، مگر اینکه رشد بالای ۱۰۰٪ باشد و وارد دسته +۱۰۰٪ شود (نشان z)
        # - روز دوم (۲۴ تا ۴۸ ساعت): قفل کامل، مگر با زدن قله جدید (حداقل ۳۰٪ بالاتر از سقف قبلی):
        #   * قله قدیم می‌شود کف جدید (base_floor)، و رشد نسبت به آن سنجیده می‌شود
        #   * اگر قله جدید زیر ۱۰۰٪ باشد: نشان y، فقط ۱ تی‌پی (بدون پشتبند آبشاری)
        #   * اگر بالای ۱۰۰٪ باشد: نشان z
        # - بعد از ۴۸ ساعت: محدودیت تمام شده و محاسبات به روال کاملاً عادی برمی‌گردد
        locked, only_100plus, equality_required, release_tag, base_floor = get_symbol_stop_state(
            trades, symbol, current_ts, high_24h=high_24h, growth=growth, df=df)
        if locked:
            continue

        eff_low = float(low_24h)
        eff_high = float(high_24h)
        eff_growth = float(growth)
        active_growth = growth

        # ارزی که اعلان حذف دارد، معاملهٔ جدید روی آن باز نمی‌شود
        if symbol.upper() in delist_symbols:
            continue

        # ارزی که در ۲۴ ساعت اخیر به صورت بحرانی (critical_tp) بسته شده تا ۲۴ ساعت تکرار ارسال نمی‌شود
        if is_critical_tp_locked_24h(trades, symbol, current_ts):
            continue

        # قانون ۲۴ ساعتهٔ TP: بعد از TP در یک دسته، همان دسته و تمام دسته‌های بالاتر
        # تا ۲۴ ساعت ممنوع‌اند و معامله فقط در دسته‌های پایین‌تر مجاز است
        tp_blocked_cats = get_tp_blocked_categories(trades, symbol, current_ts)

        # بررسی وضعیت معاملات باز این ارز:
        # برای هر ارز همزمان حداکثر یک معامله باز مجاز است تا دو استاپ همزمان در یک روز رخ ندهد
        has_open_any = any(
            t.get('symbol', '').upper() == symbol.upper() and t.get('status') == 'OPEN'
            for t in trades
        )
        if has_open_any:
            continue

        active_cats = (['30_40'] if is_w_mode else valid_cats)
        for cat_id in active_cats:
            cascade_src = None
            # در مدت قفلِ بعد از استاپِ ورود اول، فقط دستهٔ ۱۰۰+ اجازهٔ ورود دارد
            if only_100plus and not is_plus_100_cat(cat_id):
                continue
            # ۲. فقط اگر همین دسته در همین لحظه معامله‌ی باز داشته باشد، دوباره باز نمی‌شود.
            #    کول‌داون استاپ (کل ارز، ۲۴ ساعت) در بالای همین حلقه اعمال می‌شود.
            #    بعد از TP در یک دسته، همان دسته و بالاترها تا ۲۴ ساعت ممنوع‌اند (tp_blocked_cats)
            #    و فقط دسته‌های پایین‌تر مجاز هستند.
            if cat_id in tp_blocked_cats:
                continue

            cat_already_traded = any(
                t.get('symbol', '').upper() == symbol.upper()
                and t.get('category_id') == cat_id
                and t.get('status') == 'OPEN'
                for t in trades
            )

            if cat_already_traded:
                continue

            # ۳. بررسی معامله باز همزمان:
            if has_open_any:
                break

            cat_info = CATEGORIES[cat_id]
            # دستهٔ غیرفعال هیچ معامله‌ای باز نمی‌کند (فعلاً ۲۰ تا ۳۰ غیرفعال است)
            if not cat_info.get('enabled', True):
                continue
            trade_type = cat_info.get('trade_type', 'short')
            
            rel_tags = parse_release_tags(release_tag)
            is_fixed = cat_info.get('is_fixed', False)
            if is_w_mode:
                # دسته w (و wz / wx): ورود ۱۵٪ پایین‌تر از سقف (در wz بیست درصد)، تی‌پی ۱۷٪، استاپ ۱۴.۵٪، اهرم ۶
                # قانون مهم: قیمت محاسبه ورود باید با قیمت لحظه بازار یکی باشد (در بازه مجاز ENTRY_MATCH_TOL)
                w_entry_drop = 0.20 if ('z' in rel_tags) else 0.15
                w_tp_drop = cat_info['tp_drop']
                w_stop_rise = cat_info['stop_rise']
                entry_price = round_price(high_24h * (1 - w_entry_drop))
                tp_price = round_price(entry_price * (1 - w_tp_drop))
                stop_price = round_price(entry_price * (1 + w_stop_rise))
                neg_pct = drop_to_percent(w_entry_drop)
                w_price_gap = abs(current_close - entry_price) / entry_price if entry_price > 0 else 999.0
                should_enter = (
                    entry_price > 0
                    and w_price_gap <= ENTRY_MATCH_TOL
                    and current_close > tp_price
                    and current_close < stop_price
                )
                if not release_tag:
                    release_tag = 'w'
                    rel_tags = {'w'}
            elif is_fixed:
                target_ratio = 1.0 + cat_info['fixed_growth_target']
                entry_price = round_price(low_24h * target_ratio)
                tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                should_enter = (current_close >= entry_price)
            else:
                # در دسته z (یا w z) زیر ۱۰۰٪ بعد از استاپ، نقطه ورود منفی ۲۰ درصد است
                entry_drop = 0.20 if ('z' in rel_tags and not is_plus_100_cat(cat_id)) else cat_info['entry_drop']
                if trade_type == 'short':
                    cat_order = CAT_ORDER

                    active_growth = eff_growth if ('y' in rel_tags) else growth
                    if active_growth >= 100:
                        target_100_cat = get_100plus_cat(active_growth)
                        drop_price_25 = round_price(high_24h * (1 - 0.25))
                        drop_growth = ((drop_price_25 - low_24h) / low_24h) * 100 if low_24h > 0 else 0
                        drop_cat = get_100plus_cat(drop_growth) if drop_growth >= 100 else get_category_for_growth(drop_growth)
                        drop_cat_idx = cat_order.index(drop_cat)
                        current_cat_idx = cat_order.index(cat_id) if cat_id in cat_order else 999

                        if is_plus_100_cat(cat_id):
                            # فقط دسته دقیق متناظر با میزان رشد بالای ۱۰۰٪ (100_200, 200_300, 300_400, 400_plus)
                            if cat_id != target_100_cat:
                                continue
                            # ورود اولیه مثبت ۱۰۰ به بالا: منفی ۲۵ درصد سقف، تی‌پی منفی ۲۵ درصد ورود، استاپ مثبت ۲۲.۵ درصد ورود
                            entry_price = drop_price_25
                            tp_price = round_price(entry_price * (1 - 0.25))
                            stop_price = round_price(entry_price * (1 + 0.225))
                            neg_pct = 25
                            should_enter = (current_close <= entry_price and current_close > tp_price)

                            # اگر قبلاً در دسته‌های بالای ۱۰۰٪ tp خورده، ورود مجدد فقط در مهلت ۱۲ ساعته و مشروط به نرسیدن به سقف tp
                            if should_enter:
                                prev_tps = [
                                    t for t in trades
                                    if t.get('symbol', '').upper() == symbol.upper()
                                    and is_plus_100_cat(t.get('category_id'))
                                    and str(t.get('status', '')).lower() == 'tp'
                                    and (
                                        t.get('open_time') == today_str or t.get('close_time') == today_str or
                                        (current_ts - float(t.get('open_timestamp') or 0)) < (24 * 3600)
                                    )
                                    and (not release_tag or t.get('release_entry') == release_tag)
                                ]
                                tp_cap_100 = get_chain_tp_cap(cat_id, release_tag)
                                if len(prev_tps) >= tp_cap_100:
                                    should_enter = False
                                elif prev_tps:
                                    last_tp = max(prev_tps, key=lambda t: float(t.get('close_timestamp') or 0))
                                    tp_ts = float(last_tp.get('close_timestamp') or 0)
                                    if tp_ts > 0 and (current_ts - tp_ts) > CASCADE_TIMEOUT_SECONDS:
                                        should_enter = False
                                    else:
                                        tp_ts_utc = (tp_ts - 12600) if tp_ts > 0 else 0
                                        if not price_returned_to_level(df, tp_ts_utc, entry_price):
                                            should_enter = False
                        else:
                            # دسته‌های زیر ۱۰۰ درصد برای ارز با رشد بالای ۱۰۰:
                            # اگر ارز بعد از استاپ در بازهٔ قفل/z باشد → همهٔ دسته‌ها با شرایط ۱۰۰+
                            # (ورود منفی ۲۵٪، tp ۲۵٪، stop ۲۵٪، اهرم ۴)
                            if equality_required and growth >= 100:
                                sub_tp_drop = 0.25
                                sub_stop_rise = 0.225
                                sub_entry_drop = 0.25
                            else:
                                sub_tp_drop = cat_info['tp_drop']
                                sub_stop_rise = cat_info['stop_rise']
                                sub_entry_drop = cat_info['entry_drop']
                            # الف) دسته‌های بالاتر و دسته‌ای که افت ۲۵ درصدی در آن واقع شده، کاملاً مسدود هستند (در همان دسته که هیچ)
                            if current_cat_idx <= drop_cat_idx:
                                continue

                            first_cascade_cat = cat_order[drop_cat_idx + 1]

                            # بررسی معاملات قبلی آبشاری زیر ۱۰۰ درصد برای این ارز در چرخه اخیر (امروز یا ۲۴ ساعت گذشته)
                            prev_sub_trades = [
                                t for t in trades 
                                if t.get('symbol', '').upper() == symbol.upper() and t.get('category_id') in cat_order and not is_plus_100_cat(t.get('category_id')) and (
                                    t.get('open_time') == today_str or t.get('close_time') == today_str or
                                    (current_ts - float(t.get('open_timestamp') or 0)) < (24 * 3600)
                                )
                            ]

                            chain_reset = (not prev_sub_trades) or (
                                str(prev_sub_trades[-1].get('status', '')).lower() == 'stop')
                            if chain_reset:
                                # دسته ۲۰ تا ۳۰ هرگز با رشد ۲۰-۳۰ درصدی باز نمی‌شود؛ فقط پشتبندِ دستهٔ بالایی
                                if cat_id == '20_30':
                                    continue
                                # اولین معامله آبشار فقط در دسته بلافاصله زیر افت مجاز است (مثلاً ۷۰-۸۰)
                                if cat_id != first_cascade_cat:
                                    continue

                                cat_targets = {
                                    "90_100": 2.00,
                                    "80_90": 1.90,
                                    "70_80": 1.80,
                                    "60_70": 1.70,
                                    "50_60": 1.60,
                                    "40_50": 1.50,
                                    "30_40": 1.40,
                                    "20_30": 1.30
                                }
                                target_ratio = cat_targets.get(cat_id, 1.30)
                                entry_price = round_price(low_24h * target_ratio * (1 - sub_entry_drop))
                                tp_price = round_price(entry_price * (1 - sub_tp_drop))
                                stop_price = round_price(entry_price * (1 + sub_stop_rise))
                                neg_pct = drop_to_percent(sub_entry_drop)
                                should_enter = (current_close <= entry_price and current_close > tp_price)
                            else:
                                # اگر قبلاً معامله آبشاری انجام شده و TP خورده باشد، معامله بعدی از طریق پشتبند TP باز می‌شود
                                last_sub = prev_sub_trades[-1]
                                if last_sub.get('status') == 'tp':
                                    # سقف tp زنجیره بر اساس دستهٔ شروع
                                    if chain_cap_reached(trades, symbol, last_sub):
                                        continue
                                    _last_tp_ts = float(last_sub.get('close_timestamp') or last_sub.get('open_timestamp') or 0)
                                    if _last_tp_ts > 0 and (current_ts - _last_tp_ts) > CASCADE_TIMEOUT_SECONDS:
                                        continue
                                    cascade_src = last_sub
                                    last_cat = last_sub.get('category_id')
                                    if is_plus_100_cat(last_cat):
                                        if cat_id != get_category_for_growth(growth):
                                            continue
                                    else:
                                        last_cat_idx = cat_order.index(last_cat)
                                        expected_idx = min(last_cat_idx + 1, len(cat_order) - 1)
                                        if current_cat_idx != expected_idx:
                                            continue
                                    # ورود پشتبند: آخرین تی‌پی ۱۰٪ و سایر پله‌ها ۵٪ بالاتر از tp قبلی
                                    _cn2, _start_cat = get_chain_info(trades, symbol, last_sub)
                                    _bump2 = cascade_bump(_start_cat, _cn2 + 1, last_sub.get('release_entry'))
                                    entry_price = round_price(float(last_sub['tp']) * _bump2)
                                    tp_price = round_price(entry_price * (1 - sub_tp_drop))
                                    stop_price = round_price(entry_price * (1 + sub_stop_rise))
                                    neg_pct = drop_to_percent(sub_entry_drop)
                                    _reached2 = (current_close >= entry_price) or price_returned_to_level(df, _last_tp_ts - 12600, entry_price)
                                    should_enter = (_reached2 and tp_price < current_close < stop_price)
                                else:
                                    continue
                    else:
                        # منطق ارزهای با رشد زیر ۱۰۰ درصد:
                        current_cat_idx = cat_order.index(cat_id) if cat_id in cat_order else 999
                        cat_targets = {
                            "90_100": 2.00,
                            "80_90": 1.90,
                            "70_80": 1.80,
                            "60_70": 1.70,
                            "50_60": 1.60,
                            "40_50": 1.50,
                            "30_40": 1.40,
                            "20_30": 1.30
                        }

                        # بررسی معاملات قبلی آبشاری زیر ۱۰۰ درصد برای این ارز در چرخه اخیر (امروز یا ۲۴ ساعت گذشته)
                        prev_sub_trades = [
                            t for t in trades 
                            if t.get('symbol', '').upper() == symbol.upper() and t.get('category_id') in cat_order and (
                                t.get('open_time') == today_str or t.get('close_time') == today_str or
                                (current_ts - float(t.get('open_timestamp') or 0)) < (24 * 3600)
                            )
                        ]

                        chain_reset = (not prev_sub_trades) or (
                            str(prev_sub_trades[-1].get('status', '')).lower() == 'stop')
                        if chain_reset:
                            # دسته ۲۰ تا ۳۰ هرگز با رشد ۲۰-۳۰ درصدی باز نمی‌شود؛ فقط پشتبندِ دستهٔ بالایی
                            if cat_id == '20_30':
                                continue
                            # ورود اول به معامله فقط در بالاترین دسته مجاز رشد (دسته قله) مجاز است
                            # دسته‌های پایین‌تر فقط به صورت پشتبند آبشاری (فروش ۲ و فروش ۳) بعد از TP باز می‌شوند
                            if cat_id != valid_cats[0]:
                                continue
                            entry_price = round_price(high_24h * (1 - entry_drop))

                            tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                            stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                            neg_pct = drop_to_percent(entry_drop)
                            should_enter = (current_close <= entry_price and current_close > tp_price)
                        else:
                            last_sub = prev_sub_trades[-1]
                            if last_sub.get('status') == 'tp':
                                # سقف tp زنجیره بر اساس دستهٔ شروع
                                if chain_cap_reached(trades, symbol, last_sub):
                                    continue
                                _last_tp_ts = float(last_sub.get('close_timestamp') or last_sub.get('open_timestamp') or 0)
                                if _last_tp_ts > 0 and (current_ts - _last_tp_ts) > CASCADE_TIMEOUT_SECONDS:
                                    continue
                                cascade_src = last_sub
                                last_cat = last_sub.get('category_id')
                                if is_plus_100_cat(last_cat):
                                    if cat_id != get_category_for_growth(growth):
                                        continue
                                else:
                                    last_cat_idx = cat_order.index(last_cat)
                                    expected_idx = min(last_cat_idx + 1, len(cat_order) - 1)
                                    if current_cat_idx != expected_idx:
                                        continue
                                # ورود پشتبند: آخرین تی‌پی ۱۰٪ و سایر پله‌ها ۵٪ بالاتر از tp قبلی
                                _cn2, _start_cat = get_chain_info(trades, symbol, last_sub)
                                _bump2 = cascade_bump(_start_cat, _cn2 + 1, last_sub.get('release_entry'))
                                entry_price = round_price(float(last_sub['tp']) * _bump2)
                                tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                                stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                                neg_pct = drop_to_percent(cat_info['entry_drop'])
                                _reached2 = (current_close >= entry_price) or price_returned_to_level(df, _last_tp_ts - 12600, entry_price)
                                should_enter = (_reached2 and tp_price < current_close < stop_price)
                            else:
                                continue
                else: # long
                    entry_price = round_price(high_24h * (1 - entry_drop))
                    tp_price = round_price(entry_price * (1 + cat_info['tp_rise']))
                    stop_price = round_price(entry_price * (1 - cat_info['stop_drop']))
                    neg_pct = round(cat_info['entry_drop'] * 100, 1) if (cat_info['entry_drop'] * 100) % 1 != 0 else int(cat_info['entry_drop'] * 100)
                    should_enter = (current_close >= entry_price and current_close < tp_price)



            # شرط ارزی که اخیراً استاپ خورده (باگ تی‌پی الکی):
            # قیمت محاسبه‌شدهٔ ورود باید با قیمت لحظهٔ بازار (کلوز) یکی باشد؛
            # اگر قیمت از سطح ورود فاصله گرفته باشد، این معامله انجام نمی‌شود
            if should_enter and entry_price > 0 and equality_required:
                price_gap = abs(current_close - entry_price) / entry_price
                if price_gap > ENTRY_MATCH_TOL:
                    should_enter = False

            if should_enter:
                # سقف پشتبند (برای اطمینان مضاعف: اگر پشتبند به سقف رسیده هرگز معامله جدید باز نشود)
                if cascade_src and chain_cap_reached(trades, symbol, cascade_src):
                    should_enter = False
                    continue

                # ---------- قانون معاملات بحرانی (مرز ۴۸ معامله باز) ----------
                if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
                    handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)

                entry_leverage = (cat_info.get('leverage', 6) if ('w' in rel_tags) else (4 if ('y' in rel_tags or is_plus_100_cat(cat_id)) else cat_info.get('leverage', 6)))

                # ---------- مدیریت سرمایه و بررسی حداقل سفارش (فعلاً غیرفعال) ----------
                cap_size = None
                if CAPITAL_MANAGEMENT_ENABLED:
                    cap_ok, cap_reason, cap_size = capital_check(
                        symbol, entry_price, trades, leverage=entry_leverage, app_data=app_data)
                    if not cap_ok:
                        continue

                new_trade = {
                    'symbol': symbol,
                    'category_id': cat_id,
                    # در پشتبند، کف/سقف/رشد همان معاملهٔ اول زنجیره حفظ می‌شود
                    'growth': (cascade_src.get('growth', eff_growth) if cascade_src else eff_growth),
                    'low': (cascade_src.get('low', eff_low) if cascade_src else eff_low),
                    'high': (cascade_src.get('high', high_24h) if cascade_src else high_24h),
                    'leg': ('tp' if cascade_src else None),
                    'entry': entry_price,
                    'tp': tp_price,
                    'stop': stop_price,
                    'neg_pct': neg_pct,
                    'status': 'OPEN',
                    'open_time': today_str,
                    'open_timestamp': int(current_ts),
                    'open_date_str': current_date_str,
                    'close_time': '',
                    'close_price': 0.0,
                    'pnl': 0.0,
                    'leverage': entry_leverage
                }
                trades.append(new_trade)

                # اگر این معامله دارای برچسب آزادسازی استاپ باشد (x یا y یا z)
                rel_tag = release_tag or (cascade_src.get('release_entry') if cascade_src else '')
                if rel_tag:
                    new_trade['release_entry'] = rel_tag

                # اطلاعات حجم پیشنهادی مدیریت سرمایه (فقط اگر فعال باشد)
                if CAPITAL_MANAGEMENT_ENABLED and cap_size:
                    new_trade['cap_contracts'] = cap_size['contracts']
                    new_trade['cap_margin'] = round(cap_size['margin_used'], 4)
                    new_trade['cap_notional'] = round(cap_size['notional'], 4)
                
                today_trades = [t for t in trades if (t.get('open_time') or '').replace(' ', '/') == today_str.replace(' ', '/')]
                existing_global = [int(t['global_entry_num']) for t in today_trades if t.get('global_entry_num') is not None]
                global_entry_count = (max(existing_global) + 1) if existing_global else len(today_trades)
                
                existing_cat = [int(t['cat_entry_num']) for t in today_trades if t.get('category_id') == cat_id and t.get('cat_entry_num') is not None]
                cat_entry_count = (max(existing_cat) + 1) if existing_cat else 1

                new_trade['cat_entry_num'] = cat_entry_count
                new_trade['global_entry_num'] = global_entry_count
                
                coin_num = get_coin_day_number(trades, new_trade, today_str)
                new_trade['coin_trade_num'] = coin_num
                release_flag = new_trade.get('release_entry')
                
                trade_growth = new_trade['growth']
                trade_low = new_trade['low']
                msg_main = generate_entry_message(
                    trade_type, symbol, entry_level_cat_name(entry_price, trade_low, cat_id), trade_growth, neg_pct, trade_low, high_24h, 
                    entry_price, tp_price, stop_price, vol_str, current_date_str,
                    coin_num=coin_num, daily_count=global_entry_count, release_flag=release_flag
                )
                
                msg_cat = generate_entry_message(
                    trade_type, symbol, entry_level_cat_name(entry_price, trade_low, cat_id), trade_growth, neg_pct, trade_low, high_24h, 
                    entry_price, tp_price, stop_price, vol_str, current_date_str,
                    coin_num=coin_num, daily_count=global_entry_count, release_flag=release_flag
                )
                
                bot_token = SELL_BOT_TOKEN if trade_type == 'short' else BUY_BOT_TOKEN
                
                send_telegram_message(bot_token, [PERSONAL_ID, cat_info['entry_channel']], msg_main)
                send_telegram_message(bot_token, [cat_info['report_channel']], msg_cat)
                
                has_open_any = True
                break
                    
    # بررسی نهایی مرز ۴۸ معامله باز در پایان هر اجرا
    if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
        handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)

    app_data['trades'] = trades
    return app_data

def shamsi_days_back(date_str, n):
    """تاریخ شمسی n روز قبل از date_str (فرمت 1405/07/29)"""
    try:
        y, m, d = [int(x) for x in date_str.split('/')]
        return (jdatetime.date(y, m, d) - timedelta(days=n)).strftime('%Y/%m/%d')
    except Exception:
        return ''


def pnl_word(value):
    """متن سود/ضرر: سود +75 %  یا  ضرر -150 %"""
    iv = int(value)
    if iv > 0:
        return f"سود +{iv} %"
    if iv < 0:
        return f"ضرر {iv} %"
    return "0 %"


def cat_display_name(cat_id):
    """نام فارسی دسته‌بندی برای گزارش (مثل: 40 50 ٪)"""
    c_name = CATEGORIES[cat_id]['name_fa'].replace('+', '').replace('الی', ' ').strip()
    c_name = " ".join(c_name.split()).replace('%', '٪')
    if '٪' not in c_name:
        c_name = f"{c_name} ٪"
    return c_name


def build_counts_totals(cat_stats, week=False, month=False, critical_count=0, critical_pnl=0.0):
    """بخش جمع کل: تعداد تمامی معاملات + tp + stop + open + بازهای روزهای گذشته"""
    is_period = week or month

    def open_count(st):
        return st['opening'] if is_period else st.get('opening_today', st['opening'])

    def open_pnl_of(st):
        return st['open_pnl'] if is_period else st.get('open_pnl_today', st['open_pnl'])

    total_all = sum(s['tp'] + s['stop'] + open_count(s) for s in cat_stats.values())
    if total_all <= 0 and not (not is_period and critical_count > 0):
        return ''

    sum_tp = sum(s['tp'] for s in cat_stats.values())
    sum_stop = sum(s['stop'] for s in cat_stats.values())
    sum_open = sum(open_count(s) for s in cat_stats.values())
    sum_open_pnl = sum(open_pnl_of(s) for s in cat_stats.values())

    label = ' ماه' if month else (' هفته' if week else '')
    out = ''
    if month:
        out += f"محاسبات معاملات این ماه {pnl_word((sum_tp - sum_stop) * 100)}\n"
    elif week:
        out += f"محاسبات معاملات این هفته {pnl_word((sum_tp - sum_stop) * 100)}\n"
    out += f"تعداد تمامی معاملات{label} {total_all}\n"
    out += f"tp {sum_tp}\n"
    out += f"stop {sum_stop}\n"
    out += f"open {sum_open} {pnl_word(sum_open_pnl)}\n"

    # معاملات باز مانده از روزهای گذشته (جمع تمام دسته‌بندی‌ها)
    if not is_period:
        past_count = sum(s.get('opening_past', 0) for s in cat_stats.values())
        if past_count > 0:
            past_pnl = sum(s.get('open_pnl_past', 0.0) for s in cat_stats.values())
            past_line = f"opening روزهای گذشته : {past_count} {pnl_word(past_pnl)}"

            oldest_candidates = [(s.get('oldest_open_date'), s.get('oldest_open_ts') or 0)
                                 for s in cat_stats.values() if s.get('oldest_open_date')]
            if oldest_candidates:
                oldest_candidates.sort(key=lambda x: x[0])
                oldest_date, oldest_ts = oldest_candidates[0]
                past_line += f" قدیمی ترین {oldest_date.replace('/', ' ')}"
                if oldest_ts:
                    elapsed_days = int((iran_time.timestamp() - oldest_ts) / 86400)
                    if elapsed_days < 0:
                        elapsed_days = 0
                    past_line += f" مدت {elapsed_days} روز"

            out += past_line + "\n"

        # خط معاملات بحرانی فقط در صورت وجود معامله بحرانی در آن روز
        if critical_count > 0:
            crit_pnl_int = int(round(float(critical_pnl or 0)))
            out += f"تعداد معاملات بحرانی {critical_count} میزان  سود {crit_pnl_int} ٪\n"

    return out


def build_counts_categories(cat_stats, week=False, month=False):
    """بخش دسته‌بندی‌ها: tp / stop / open هر دسته از بیشترین به کمترین"""
    is_period = week or month

    def open_count(st):
        return st['opening'] if is_period else st.get('opening_today', st['opening'])

    ranked = [(cid, st) for cid, st in cat_stats.items()
              if (st['tp'] + st['stop'] + open_count(st)) > 0]
    ranked.sort(key=lambda x: (x[1]['tp'] + x[1]['stop'] + open_count(x[1])), reverse=True)

    out = ''
    for cat_id, st in ranked:
        line = f"دسته بندی {cat_display_name(cat_id)} tp {st['tp']} stop {st['stop']} open {open_count(st)}"
        if is_period:
            line += f" {pnl_word((st['tp'] - st['stop']) * 100)}"
        out += line + "\n"

    return out


def build_counts_block(cat_stats, week=False, month=False):
    """بخش تعداد معاملات (جمع کل + دسته‌بندی‌ها) — برای گزارش هفتگی و ماهانه"""
    return build_counts_totals(cat_stats, week=week, month=month) + build_counts_categories(cat_stats, week=week, month=month)


def generate_and_send_daily_report(app_data, target_date=None):
    if not target_date:
        target_date = today_str
    trades = app_data.get('trades', [])
    # گزارش از لحظهٔ شروع تازه (اگر ثبت شده باشد) — قبل از آن شمرده نمی‌شود
    report_start_ts = int(app_data.get('report_start_ts') or 0)
    
    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'opening_today': 0, 'opening_past': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0, 'open_pnl_today': 0.0, 'open_pnl_past': 0.0, 'oldest_open_date': None, 'oldest_open_ts': 0, 'closed_strings': [], 'open_strings': [], 'excel': []} for cat in CATEGORIES.keys()}
    all_excel_data = []
    critical_count = 0
    critical_pnl = 0.0

    for t in trades:
        cat_id = t.get('category_id') or '30_40'
        if cat_id not in cat_stats:
            cat_id = '30_40'
            
        name = clean_symbol(t['symbol']).lower()
        stats = cat_stats[cat_id]
        
        if t['status'] == 'OPEN':
            # ارزی که قیمت ندارد (حذف یا متوقف شده) از گزارش حذف می‌شود و ربات هم کرش نمی‌کند
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1
            is_today = (t.get('open_time') == target_date)
            if is_today:
                stats['opening_today'] += 1
            else:
                stats['opening_past'] += 1
                open_ts = int(t.get('open_timestamp') or 0)
                if not stats['oldest_open_date'] or (open_ts and open_ts < stats['oldest_open_ts']):
                    stats['oldest_open_date'] = t.get('open_time')
                    stats['oldest_open_ts'] = open_ts

            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            
            t_lev = t.get('leverage') or cat_info.get('leverage', 6)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)
                
            stats['open_pnl'] += live_pnl
            if is_today:
                stats['open_pnl_today'] += live_pnl
            else:
                stats['open_pnl_past'] += live_pnl

            live_int = int(live_pnl)
            pnl_str = f"+{live_int} %" if live_int > 0 else f"{live_int} %"
            stats['open_strings'].append(f"{name} : opening {pnl_str}")
            
            row = {'دسته': CATEGORIES[cat_id]['name_fa'], 'وضعیت عرض': 'opening', 'نام': name, 'کمترین قیمت': t['low'], 'بیشترین قیمت': t['high'], 'قیمت باز شدن معامله': t['entry'], 'قیمت بسته شدن': current_close}
            stats['excel'].append(row)
            all_excel_data.append(row)
            
        elif t['status'] == 'critical_tp':
            close_ts_c = float(t.get('close_timestamp') or 0)
            if t.get('close_time') == target_date and close_ts_c >= report_start_ts:
                critical_count += 1
                critical_pnl += float(t.get('pnl') or 0.0)

        elif t['status'] in ['tp', 'stop']:
            close_ts_d = float(t.get('close_timestamp') or 0)
            if t.get('close_time') == target_date and close_ts_d >= report_start_ts:
                # سود/ضرر رُند: هر tp = +۱۰۰٪ و هر stop = -۱۰۰٪
                trade_pnl = 100.0 if t['status'] == 'tp' else -100.0
                stats['closed_pnl'] += trade_pnl
                pnl_int = int(trade_pnl)
                pnl_str = f"+{pnl_int} %" if pnl_int > 0 else f"{pnl_int} %"
                
                if t['status'] == 'tp':
                    stats['tp'] += 1
                    stats['closed_strings'].append(f"{name} tp {pnl_str}")
                else:
                    stats['stop'] += 1
                    stats['closed_strings'].append(f"{name} stop {pnl_str}")
            
            row = {'دسته': CATEGORIES[cat_id]['name_fa'], 'وضعیت عرض': t['status'], 'نام': name, 'کمترین قیمت': t['low'], 'بیشترین قیمت': t['high'], 'قیمت باز شدن معامله': t['entry'], 'قیمت بسته شدن': t['close_price']}
            stats['excel'].append(row)
            all_excel_data.append(row)

    total_all_transactions = 0

    # ---------- محاسبات از دو روز پیش تا امروز ----------
    hist_start_date = shamsi_days_back(target_date, 2)
    cat_closed_history = {cat: {'pnl': 0.0, 'count': 0} for cat in CATEGORIES.keys()}

    for t in trades:
        if t.get('status') not in ('tp', 'stop'):
            continue
        cid = t.get('category_id') or '30_40'
        if cid not in cat_closed_history:
            cid = '30_40'
        close_time = t.get('close_time') or ''
        if not close_time or not hist_start_date:
            continue
        # معاملات قبل از شروع تازه در گزارش شمرده نمی‌شوند
        if float(t.get('close_timestamp') or 0) < report_start_ts:
            continue
        if close_time < hist_start_date or close_time > target_date:
            continue
        hist = cat_closed_history[cid]
        hist['pnl'] += 100.0 if t['status'] == 'tp' else -100.0
        hist['count'] += 1

    for cat_id, stats in cat_stats.items():
        total = stats['tp'] + stats['stop'] + stats['opening']
        total_all_transactions += total

        cat_info = CATEGORIES[cat_id]
        report_date_str = f"{target_date.replace('/', ' ')} ساعت {time_str} دقیقه"

        # دسته‌ای که هیچ معامله‌ای نداشته، هیچ خروجی‌ای نمی‌فرستد
        if total == 0:
            continue
        if not cat_info.get('enabled', True):
            continue

        closed_pnl_str_with_word = pnl_word(stats['closed_pnl'])
        open_pnl_word = pnl_word(stats['open_pnl'])

        total_today_trades = stats['tp'] + stats['stop'] + stats['opening_today']

        msg = f"گزارش روز\nمیزان رشد مثبت {cat_info['name_fa'].replace('+','')}\n"
        msg += f"محاسبات معاملات بسته شده امروز : {closed_pnl_str_with_word}\n"
        if stats['opening_today'] > 0:
            msg += f"محاسبات معاملات باز امروز : {pnl_word(stats['open_pnl_today'])}\n"
        else:
            msg += "محاسبات معاملات باز امروز : 0 \n"
        msg += f"تعداد معاملات : {total_today_trades}\n"
        msg += f"tp : {stats['tp']}\n"
        msg += f"stop : {stats['stop']}\n"
        msg += f"opening امروز : {stats['opening_today']}"
        if stats['opening_today'] > 0:
            msg += f" {pnl_word(stats['open_pnl_today'])}"
        msg += "\n"
        if stats['opening_past'] > 0:
            past_open_line = f"opening روزهای گذشته : {stats['opening_past']} {pnl_word(stats['open_pnl_past'])}"
            if stats.get('oldest_open_date'):
                past_open_line += f" تاریخ قدیمیترین {stats['oldest_open_date'].replace('/', ' ')}"
            oldest_ts = stats.get('oldest_open_ts') or 0
            if oldest_ts:
                elapsed_days = int((iran_time.timestamp() - oldest_ts) / 86400)
                if elapsed_days < 0:
                    elapsed_days = 0
                past_open_line += f" مدت {elapsed_days} روز"
            msg += past_open_line + "\n"
        else:
            msg += "opening روزهای گذشته : 0\n"

        # ---------- جمع سود/ضرر از دو روز پیش تا امروز ----------
        hist = cat_closed_history.get(cat_id, {})
        if hist.get('count', 0) > 0:
            days_count = 3
            try:
                y1, m1, d1 = [int(x) for x in hist_start_date.split('/')]
                y2, m2, d2 = [int(x) for x in target_date.split('/')]
                days_count = (jdatetime.date(y2, m2, d2) - jdatetime.date(y1, m1, d1)).days + 1
            except Exception:
                days_count = 3
            msg += (f"محاسبات معاملات روزهای گذشته از {hist_start_date.replace('/', ' ')} تا امروز "
                    f"مدت {days_count} روز : {pnl_word(hist['pnl'])}\n")

        msg += "نام عرض معاملات بسته و باز همراه سود یا ضرر\n"
        
        for i, s in enumerate(stats['closed_strings'] + stats['open_strings']):
            msg += f"{i+1} {s}\n"

        msg += f"\nتاریخ\n{report_date_str}"

        chats = [PERSONAL_ID, CHANNEL_REPORT_CATEGORIES, cat_info['report_channel']]
        send_telegram_message(REPORT_BOT_TOKEN, chats, msg)


    # خروجی جمع‌بندی روزانه: محاسبات امروز + بیشترین سوددهی + تعداد معاملات
    active_ranking = []
    for cat_id, stats in cat_stats.items():
        if (stats['tp'] + stats['stop']) > 0 or stats['closed_pnl'] != 0:
            active_ranking.append((cat_id, stats))

    # اگر معامله بسته‌شده‌ای نبود، دسته‌های فعال را بر اساس معاملات باز قرار بده
    if not active_ranking:
        for cat_id, stats in cat_stats.items():
            if stats['opening'] > 0:
                active_ranking.append((cat_id, stats))

    total_all_trades = sum(s['tp'] + s['stop'] + s['opening'] for s in cat_stats.values())

    if active_ranking or total_all_trades > 0 or critical_count > 0:
        # جمع سود/ضرر تمام معاملات بسته‌شدهٔ امروز در همهٔ دسته‌ها
        total_today_pnl = sum(s['closed_pnl'] for s in cat_stats.values())
        tt = int(total_today_pnl)
        if tt > 0:
            total_today_str = f"سود +{tt} ٪"
        elif tt < 0:
            total_today_str = f"ضرر {tt} ٪"
        else:
            total_today_str = "0 ٪"

        msg_rank = f"محاسبات معاملات امروز {total_today_str}\n"
        msg_rank += build_counts_totals(cat_stats, critical_count=critical_count, critical_pnl=critical_pnl)

        if active_ranking:
            active_ranking.sort(key=lambda x: x[1]['closed_pnl'], reverse=True)
            msg_rank += "بیشترین سوددهی :\n"
            for cat_id, stats in active_ranking:
                pnl_val = round(stats['closed_pnl'], 2)
                if pnl_val.is_integer():
                    pnl_str = f"+{int(pnl_val)} ٪" if pnl_val > 0 else f"{int(pnl_val)} ٪"
                else:
                    pnl_str = f"+{pnl_val:.2f} ٪" if pnl_val > 0 else f"{pnl_val:.2f} ٪"

                msg_rank += f"دسته بندی {cat_display_name(cat_id)} {pnl_str}\n"

        msg_rank += build_counts_categories(cat_stats)

        report_date_str = f"{target_date.replace('/', ' ')} ساعت {time_str} دقیقه"
        msg_rank += f"\nتاریخ {report_date_str}"

        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN, GROUP_PAYANNAMEH], msg_rank)
        send_telegram_message(get_exit_token() or REPORT_BOT_TOKEN, [CHANNEL_EXIT_MAIN], msg_rank)

    # ارسال فایل اکسل طبق درخواست غیرفعال شد
    return

def generate_and_send_weekly_report(app_data):
    trades = app_data.get('trades', [])
    current_ts = iran_time.timestamp()
    seven_days_ago_ts = current_ts - (7 * 86400)
    # گزارش از لحظهٔ شروع تازه (اگر ثبت شده باشد)
    report_start_ts = int(app_data.get('report_start_ts') or 0)
    
    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0, 'strings': []} for cat in CATEGORIES.keys()}

    for t in trades:
        cat_id = t.get('category_id') or '30_40'
        if cat_id not in cat_stats:
            cat_id = '30_40'
            
        name = clean_symbol(t['symbol']).lower()
        stats = cat_stats[cat_id]
        
        if t['status'] == 'OPEN':
            # ارزی که قیمت ندارد (حذف یا متوقف شده) از گزارش حذف می‌شود
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1

            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            
            t_lev = t.get('leverage') or cat_info.get('leverage', 6)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)
                
            stats['open_pnl'] += live_pnl
            pnl_str = f"+{live_pnl:.2f} %" if live_pnl > 0 else f"{live_pnl:.2f} %"
            stats['strings'].append(f"{name} : opening {pnl_str}")
            
        elif t['status'] in ['tp', 'stop']:
            close_ts = float(t.get('close_timestamp') or 0)
            if close_ts >= seven_days_ago_ts and close_ts >= report_start_ts:
                # مثل گزارش روز: هر tp = +۱۰۰٪ و هر stop = -۱۰۰٪
                trade_pnl = 100.0 if t['status'] == 'tp' else -100.0
                stats['closed_pnl'] += trade_pnl
                pnl_int = int(trade_pnl)
                pnl_str = f"+{pnl_int} %" if pnl_int > 0 else f"{pnl_int} %"
                
                if t['status'] == 'tp':
                    stats['tp'] += 1
                    stats['strings'].append(f"{name} tp {pnl_str}")
                else:
                    stats['stop'] += 1
                    stats['strings'].append(f"{name} stop {pnl_str}")

    # جمع‌بندی هفتگی در ابتدای گزارش: محاسبات کل، تعدادها و دسته‌بندی‌ها
    weekly_counts = build_counts_block(cat_stats, week=True)
    if weekly_counts:
        weekly_counts += f"\nتاریخ {today_str.replace('/', ' ')}"
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], weekly_counts)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], weekly_counts)

    total_all_transactions = 0
    for cat_id, stats in cat_stats.items():
        total = stats['tp'] + stats['stop'] + stats['opening']
        total_all_transactions += total
        
        if total == 0:
            continue
            
        cat_info = CATEGORIES[cat_id]
        closed_pnl_str = f"+{int(stats['closed_pnl'])} %" if stats['closed_pnl'] > 0 else f"{int(stats['closed_pnl'])} %"
        open_pnl_str = f"+{stats['open_pnl']:.2f} %" if stats['open_pnl'] > 0 else f"{stats['open_pnl']:.2f} %"

        msg = f"گزارش هفتگی\nمیزان رشد مثبت {cat_info['name_fa'].replace('+','')}\n"
        msg += f"2 تعداد معاملات هفته : {total}\n"
        msg += f"2 1 تعداد tp : {stats['tp']}\n"
        msg += f"2 2 تعداد stop : {stats['stop']}\n"
        msg += f"2 3 تعداد opening : {stats['opening']}\n"
        msg += f"3 میزان سود یا ضرر تمامی معاملات بسته شده هفته : {closed_pnl_str}\n"
        msg += f"4 میزان سود یا ضرر تمامی معاملات باز {open_pnl_str}\n"
        msg += "5 نام عرض معاملات بسته و باز همراه سود یا ضرر\n"
        
        for i, s in enumerate(stats['strings']):
            msg += f"{i+1} {s}\n"
            
        msg += f"\n6 تاریخ\n{current_date_str}"

        chats = [PERSONAL_ID, CHANNEL_WEEKLY_REPORT_CATEGORIES, cat_info['report_channel']]
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, chats, msg)

    if total_all_transactions == 0:
        msg = f"گزارش هفتگی\nتعداد معاملات هفته 0\nتاریخ {current_date_str}"
        chats = [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, CHANNEL_WEEKLY_REPORT_CATEGORIES, GROUP_PAYANNAMEH]
        for c in CATEGORIES.values():
            chats.append(c['report_channel'])
        chats = list(set(chats))
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, chats, msg)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], msg)

def generate_and_send_monthly_report(app_data):
    """محاسبات ماهانه (۴ هفته = ۲۸ روز) و ارسال فقط به کانال گزارش هفتگی"""
    trades = app_data.get('trades', [])
    current_ts = iran_time.timestamp()
    period_start_ts = float(app_data.get('monthly_period_start_ts') or (current_ts - (28 * 86400)))
    # گزارش از لحظهٔ شروع تازه (اگر ثبت شده باشد)
    report_start_ts = int(app_data.get('report_start_ts') or 0)

    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0} for cat in CATEGORIES.keys()}

    for t in trades:
        cat_id = t.get('category_id') or '30_40'
        if cat_id not in cat_stats:
            cat_id = '30_40'

        stats = cat_stats[cat_id]

        if t['status'] == 'OPEN':
            # ارزی که قیمت ندارد (حذف یا متوقف شده) از گزارش حذف می‌شود
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1

            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')

            t_lev = t.get('leverage') or cat_info.get('leverage', 6)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)

            stats['open_pnl'] += live_pnl

        elif t['status'] in ['tp', 'stop']:
            close_ts = float(t.get('close_timestamp') or 0)
            if close_ts >= period_start_ts and close_ts >= report_start_ts:
                # مثل گزارش هفتگی: هر tp = +۱۰۰٪ و هر stop = -۱۰۰٪
                trade_pnl = 100.0 if t['status'] == 'tp' else -100.0
                stats['closed_pnl'] += trade_pnl

                if t['status'] == 'tp':
                    stats['tp'] += 1
                else:
                    stats['stop'] += 1

    # جمع‌بندی ماهانه (۴ هفته): محاسبات کل، تعدادها و دسته‌بندی‌ها
    monthly_counts = build_counts_block(cat_stats, month=True)
    if monthly_counts:
        monthly_counts += f"\nتاریخ {today_str.replace('/', ' ')}"
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], monthly_counts)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], monthly_counts)
    else:
        msg = f"محاسبات معاملات این ماه 0 %\nتعداد تمامی معاملات ماه 0\n\nتاریخ {today_str.replace('/', ' ')}"
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], msg)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], msg)

def detect_failed_part(err_title, err_details, stage_hint=""):
    """تشخیص دقیق بخش دارای خطا و توضیح فارسی مشابه ساختار فایل run_bot.yml"""
    tb = (err_details or "").lower()
    err = (err_title or "").lower()
    
    if stage_hint:
        failed_part = stage_hint
    elif "load_data" in tb:
        failed_part = "بخش خواندن و بارگذاری فایل اطلاعات معاملات (load_data / trades.json)"
    elif "save_data" in tb:
        failed_part = "بخش ذخیره اطلاعات معاملات در فایل (save_data / trades.json)"
    elif "check_delist_announcements" in tb or "fetch_delist" in tb:
        failed_part = "بخش بررسی اعلانات حذف ارز در صرافی (Delist Announcements)"
    elif "ensure_market_state" in tb or "_haal_refs" in tb or "_fetch_refs" in tb:
        failed_part = "بخش محاسبه روند و حال بازار (Market State / Haal Data)"
    elif "get_market_overview" in tb or "get_candles" in tb or "first_touch_after" in tb:
        failed_part = "بخش دریافت قیمت‌ها و کندل‌ها از سرور صرافی توبیت (Toobit Futures API)"
    elif "generate_and_send_daily_report" in tb:
        failed_part = "بخش محاسبه و ارسال گزارش روزانه (Daily Report)"
    elif "generate_and_send_weekly_report" in tb:
        failed_part = "بخش محاسبه و ارسال گزارش هفتگی (Weekly Report)"
    elif "generate_and_send_monthly_report" in tb:
        failed_part = "بخش محاسبه و ارسال گزارش ماهانه (Monthly Report)"
    elif "process_markets" in tb:
        failed_part = "بخش بررسی بازار، فیلتر ارزها و مدیریت معاملات (process_markets)"
    elif "send_telegram" in tb:
        failed_part = "بخش ارتباط و ارسال پیام به سرورهای تلگرام (Telegram API)"
    else:
        failed_part = "بخش اجرای اصلی کد پایتون (Main Execution)"

    if "timeout" in err or "connection" in err or "requests" in tb or "read timed out" in err or "max retries" in err:
        explanation = "این خطا به دلیل کندی اینترنت سرور گیت‌هاب یا عدم پاسخگویی موقت سرور صرافی/تلگرام رخ داده است."
    elif "jsondecodeerror" in err or "expecting value" in err:
        explanation = "این خطا به دلیل پاسخ ناقص یا غیرمجاز از سمت سرور صرافی یا خرابی ساختار فایل JSON رخ داده است."
    elif "keyerror" in err or "indexerror" in err or "typeerror" in err or "valueerror" in err:
        explanation = "این خطا به دلیل تغییر ساختار داده‌های دریافتی یا نبودن یک مقدار مورد انتظار در محاسبات کد رخ داده است."
    else:
        explanation = "این خطا در حین اجرای دستورات داخلی فایل پایتون (bot.py) رخ داده است."

    return failed_part, explanation

def send_error_to_channels(err_title, err_details, stage_hint=""):
    """ارسال متن کامل خطا و بخش دارای خطا به کانال فروش و پی‌وی ادمین"""
    failed_part, explanation = detect_failed_part(err_title, err_details, stage_hint)
    msg = (
        f"⚠️ گزارش خطا در اجرای ربات (bot.py)\n"
        f"ربات: Toobit Futures Filter Bot\n"
        f"زمان: {current_date_str}\n"
        f"بخش دارای خطا: {failed_part}\n"
        f"توضیح: {explanation}\n"
        f"نوع خطا: {err_title}\n\n"
        f"جزئیات فنی خطا:\n{err_details}"
    )
    if len(msg) > 4000:
        msg = msg[:4000] + "\n...(ادامه خطا کوتاه شد)"
    
    # ارسال فقط به کانال فروش اصلی (-1004290922830) و عدم ارسال به هیچ کانال دیگر
    sell_channel = "-1004290922830"
    sell_tok = SELL_BOT_TOKEN or REPORT_BOT_TOKEN
    
    send_telegram_message(sell_tok, [sell_channel], msg)

if __name__ == '__main__':
    import traceback
    current_stage = "بخش خواندن اولیه فایل اطلاعات معاملات (load_data)"
    try:
        app_data = load_data()
    except Exception as e:
        tb_str = traceback.format_exc()
        send_error_to_channels(str(e), tb_str, stage_hint=current_stage)
        raise

    try:
        # حذف یک‌بارهٔ معاملهٔ بازِ اشتباه (دستور کاربر): فقط همان معامله، بدون اثر روی بقیه
        try:
            current_stage = "بخش حذف معاملات باز مشخص‌شده (remove_bad_open_trades)"
            app_data['trades'] = remove_bad_open_trades(app_data.get('trades', []))
        except Exception as e:
            print(f"purge error: {e}")

        current_stage = "بخش بررسی بازار، دریافت قیمت‌ها از صرافی و مدیریت معاملات (process_markets)"
        app_data = process_markets(app_data)

        # گزارش روزانه هر شب راس ساعت ۱۲:۰۰ (۰۰:۰۰ نیمه‌شب)
        # تاریخ گزارش دقیقاً کل معاملات ۲۴ ساعته روز گذشته است (از ۰۰:۰۰ تا ۲۳:۵۹)
        if iran_time.hour == 0:
            target_date = jdatetime.datetime.fromgregorian(datetime=iran_time - timedelta(hours=1)).strftime('%Y/%m/%d')
            if app_data.get('last_report_date') != target_date:
                current_stage = "بخش محاسبه و ارسال گزارش روزانه (generate_and_send_daily_report)"
                generate_and_send_daily_report(app_data, target_date=target_date)
                app_data['last_report_date'] = target_date

            # گزارش هفتگی بامداد شنبه ساعت ۰۰:۰۰ (پایان هفته جمعه)
            j_now = jdatetime.datetime.fromgregorian(datetime=iran_time)
            if j_now.weekday() == 0: # شنبه بامداد
                if app_data.get('last_weekly_report_date') != target_date:
                    current_stage = "بخش محاسبه و ارسال گزارش هفتگی (generate_and_send_weekly_report)"
                    generate_and_send_weekly_report(app_data)
                    app_data['last_weekly_report_date'] = target_date

                    # شمارش هفته‌ها برای گزارش ماهانه (۴ هفته از همین هفته)
                    if not app_data.get('monthly_period_start_ts'):
                        week1_start = iran_time.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=7)
                        app_data['monthly_period_start_ts'] = int(week1_start.timestamp())
                    app_data['monthly_week_counter'] = int(app_data.get('monthly_week_counter') or 0) + 1

                # گزارش ماهانه بعد از هر ۴ هفته (بامداد شنبه پایان هفته چهارم)
                if int(app_data.get('monthly_week_counter') or 0) >= 4 and app_data.get('last_monthly_report_date') != target_date:
                    current_stage = "بخش محاسبه و ارسال گزارش ماهانه (generate_and_send_monthly_report)"
                    generate_and_send_monthly_report(app_data)
                    app_data['last_monthly_report_date'] = target_date
                    app_data['monthly_week_counter'] = 0
                    app_data['monthly_period_start_ts'] = int(iran_time.timestamp())
    except Exception as e:
        tb_str = traceback.format_exc()
        print(f"Error occurred:\n{tb_str}")
        send_error_to_channels(str(e), tb_str, stage_hint=current_stage)
        raise
    finally:
        # ذخیره‌ی نهایی — حتی اگر وسط اجرا خطایی پیش بیاید.
        # دلیل: پیام خروج/ورود *قبل* از ذخیره ارسال می‌شود؛ پس اگر اجرا نیمه‌کاره بمیرد،
        # اجرای بعدی همان معامله را «باز» می‌بیند و همان پیام را دوباره می‌فرستد.
        try:
            save_data(app_data)
        except Exception as save_err:
            send_error_to_channels(
                str(save_err),
                traceback.format_exc(),
                stage_hint="بخش ذخیره نهایی فایل اطلاعات معاملات (save_data در بلوک پایانی)"
            )
