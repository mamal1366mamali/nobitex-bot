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
        "tp_drop": 0.085,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6,
        "enabled": True
    },
    "40_50": {
        "name_fa": "+40 الی 50 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003945753248",
        "entry_drop": 0.17,
        "tp_drop": 0.13,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "50_60": {
        "name_fa": "+50 الی 60 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003781040656",
        "entry_drop": 0.20,
        "tp_drop": 0.13,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "60_70": {
        "name_fa": "+60 الی 70 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004379515603",
        "entry_drop": 0.20,
        "tp_drop": 0.21,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "70_80": {
        "name_fa": "+70 الی 80 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003820960180",
        "entry_drop": 0.20,
        "tp_drop": 0.21,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "80_90": {
        "name_fa": "+80 الی 90 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004310315552",
        "entry_drop": 0.20,
        "tp_drop": 0.21,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "90_100": {
        "name_fa": "+90 الی 100 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004452909288",
        "entry_drop": 0.20,
        "tp_drop": 0.21,
        "stop_rise": 0.20,
        "trade_type": "short",
        "leverage": 4,
        "enabled": True
    },
    "100_200": {
        "name_fa": "+100 الی 200 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "200_300": {
        "name_fa": "+200 الی 300 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "300_400": {
        "name_fa": "+300 الی 400 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "400_500": {
        "name_fa": "+400 الی 500 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "500_600": {
        "name_fa": "+500 الی 600 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "600_700": {
        "name_fa": "+600 الی 700 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "700_800": {
        "name_fa": "+700 الی 800 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "800_900": {
        "name_fa": "+800 الی 900 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "900_1000": {
        "name_fa": "+900 الی 1000 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "1000_plus": {
        "name_fa": "+1000 % به بالا",
        "entry_channel": "-1004290922830",
        "report_channel": "-1004458729980",
        "entry_drop": 0.25,
        "tp_drop": 0.34,
        "stop_rise": 0.28,
        "trade_type": "short",
        "leverage": 3,
        "enabled": True
    },
    "w_drop": {
        "name_fa": "ریزش منفی 15 %",
        "entry_channel": "-1004290922830",
        "report_channel": "-1003733086854",
        "entry_drop": 0.15,
        "tp_drop": 0.085,
        "stop_rise": 0.145,
        "trade_type": "short",
        "leverage": 6,
        "enabled": True
    },
    "u_drop": {
        "name_fa": "ریزش منفی 25 %",
        "entry_channel": "-1004290922830",
        "report_channel": "",
        "entry_drop": 0.25,
        "tp_rise": 0.17,
        "stop_drop": 0.145,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "long",
        "leverage": 6,
        "enabled": False
    },
    "u_rise": {
        "name_fa": "رشدی 1 الی 60 %",
        "entry_channel": "-1004290922830",
        "report_channel": "",
        "entry_drop": 0.25,
        "tp_rise": 0.17,
        "stop_drop": 0.145,
        "tp_drop": 0.17,
        "stop_rise": 0.145,
        "trade_type": "long",
        "leverage": 6,
        "enabled": False
    }
}

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
TRADES_FILE = os.path.join(SCRIPT_DIR, "trades.json")
BASE_URL = 'https://api.toobit.com/quote/v1/contract/klines'
ORDERBOOK_URL = 'https://api.toobit.com/quote/v1/contract/ticker/24hr'
FUNDING_HISTORY_URL = 'https://api.toobit.com/api/v1/futures/fundingRateHistory'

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

def get_iran_ts():
    """زمان فعلی بر مبنای UTC + 3:30 (مستقل از تایم‌زون سرور برای جلوگیری از باگ ساعت روی VPS/ویندوز)"""
    return time.time() + 12600.0

iran_time = datetime.now(timezone.utc) + timedelta(hours=3, minutes=30)
shamsi_date = jdatetime.datetime.fromgregorian(datetime=iran_time.replace(tzinfo=None)).strftime('%Y %m %d')
today_str = jdatetime.datetime.fromgregorian(datetime=iran_time.replace(tzinfo=None)).strftime('%Y/%m/%d')
time_str = iran_time.strftime('%H : %M')
current_date_str = f"{shamsi_date} ساعت {time_str} دقیقه"

def load_data():
    if os.path.exists(TRADES_FILE) and os.path.getsize(TRADES_FILE) > 0:
        with open(TRADES_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            all_trades = [t for t in data.get('trades', []) if t.get('symbol', '').endswith('_USDT')]

            seen_open = set()
            deduped = []
            for t in reversed(all_trades):
                if t.get('status') == 'OPEN':
                    key = t.get('symbol', '').upper()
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

BAD_OPEN_TRADES = []
FRESH_START_ID = "fresh_start_1405_08_12"

def remove_bad_open_trades(trades):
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
    if not trades or not retention_days or retention_days <= 0:
        return trades
    cutoff_ts = get_iran_ts() - (retention_days * 86400)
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

LOCK_FILE = os.path.join(SCRIPT_DIR, "bot.lock")
_LOCK_FH = None

def acquire_process_lock():
    """جلوگیری از اجرای همزمان چند نسخه از ربات و ارسال سیگنال‌های تکراری در کانال فروش"""
    global _LOCK_FH
    try:
        fh = open(LOCK_FILE, 'a+', encoding='utf-8')
        if os.name == 'nt':
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        fh.seek(0)
        fh.truncate()
        fh.write(str(os.getpid()))
        fh.flush()
        _LOCK_FH = fh
        return True
    except Exception:
        try:
            fh.close()
        except Exception:
            pass
        return False

def release_process_lock():
    global _LOCK_FH
    if _LOCK_FH is None:
        return
    try:
        if os.name == 'nt':
            import msvcrt
            _LOCK_FH.seek(0)
            msvcrt.locking(_LOCK_FH.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(_LOCK_FH.fileno(), fcntl.LOCK_UN)
    except Exception:
        pass
    try:
        _LOCK_FH.close()
    except Exception:
        pass
    _LOCK_FH = None

def save_data(data):
    if isinstance(data, dict) and isinstance(data.get('trades'), list):
        data['trades'] = prune_old_trades(data['trades'])
    tmp_path = TRADES_FILE + ".tmp"
    with open(tmp_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    os.replace(tmp_path, TRADES_FILE)

def send_telegram_message(token, chat_ids, text):
    if not token:
        return
    for chat_id in chat_ids:
        if not chat_id:
            continue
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
        if not chat_id:
            continue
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

def crossed_entry_in_recent_1m(symbol, entry_price, current_close=None, lookback_minutes=8):
    """بررسی کراس واقعی نقطه ورود در کندل‌های ۱ دقیقه‌ای ۵ تا ۶ دقیقه اخیر (جایگزین فیلتر سخت ۰.۵٪).
    اگر قیمت لحظه‌ای در بازه ۰.۵٪ باشد مستقیم True می‌دهد؛ در غیر این صورت کندل‌های ۱ دقیقه‌ای اخیر را چک می‌کند."""
    try:
        ep = float(entry_price or 0)
        if ep <= 0:
            return False
        if current_close is not None and float(current_close) > 0:
            if abs(float(current_close) - ep) / ep <= ENTRY_MATCH_TOL:
                return True
        df_1m = get_candles(symbol, resolution=1, num_candles=max(int(lookback_minutes), 2))
        if df_1m is None or len(df_1m) == 0:
            return False
        cutoff = time.time() - (int(lookback_minutes) * 60) - 60
        for _, row in df_1m.iterrows():
            if float(row['time']) < cutoff:
                continue
            lo = float(row['low'])
            hi = float(row['high'])
            if lo <= ep <= hi:
                return True
        return False
    except Exception:
        return False


def check_recent_1m_entry_and_exit(symbol, entry_price, tp_price, stop_price, lookback_minutes=8, trade_type='short'):
    """بررسی دوطرفه در کندل‌های ۱ دقیقه‌ای اخیر (بازه خاموشی ۵ دقیقه‌ای ربات):
    اگر قیمت ابتدا نقطه ورود را لمس کرده و سپس به تی‌پی یا استاپ رسیده باشد،
    خروجی: (True, 'tp') یا (True, 'stop')؛ در غیر این صورت (entered, None)."""
    try:
        ep = float(entry_price or 0)
        tp = float(tp_price or 0)
        st = float(stop_price or 0)
        if ep <= 0 or tp <= 0 or st <= 0:
            return False, None
        df_1m = get_candles(symbol, resolution=1, num_candles=max(int(lookback_minutes) + 2, 10))
        if df_1m is None or len(df_1m) == 0:
            return False, None
        cutoff = time.time() - (int(lookback_minutes) * 60) - 60
        entered = False
        prev_hi = None
        prev_lo = None
        for _, row in df_1m.iterrows():
            t_val = float(row['time'])
            lo = float(row['low'])
            hi = float(row['high'])
            op = float(row['open'])
            cl = float(row['close'])
            if t_val < cutoff:
                prev_hi = hi
                prev_lo = lo
                continue
            if not entered:
                if trade_type == 'short':
                    if (lo <= ep <= hi) or (prev_hi is not None and prev_hi >= ep and lo <= ep):
                        entered = True
                else:
                    if (lo <= ep <= hi) or (prev_lo is not None and prev_lo <= ep and hi >= ep):
                        entered = True
            if entered:
                if trade_type == 'short':
                    hit_tp = (lo <= tp)
                    hit_st = (hi >= st)
                    if hit_tp and hit_st:
                        return True, ('tp' if cl <= op else 'stop')
                    if hit_tp:
                        return True, 'tp'
                    if hit_st:
                        return True, 'stop'
                else:
                    hit_tp = (hi >= tp)
                    hit_st = (lo <= st)
                    if hit_tp and hit_st:
                        return True, ('tp' if cl >= op else 'stop')
                    if hit_tp:
                        return True, 'tp'
                    if hit_st:
                        return True, 'stop'
            prev_hi = hi
            prev_lo = lo
        return entered, None
    except Exception:
        return False, None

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

def calculate_short_pnl(entry, exit_price, leverage=4):
    pnl = ((entry - exit_price) / entry) * 100 * leverage
    return round(pnl, 2)

def calculate_long_pnl(entry, exit_price, leverage=4):
    pnl = ((exit_price - entry) / entry) * 100 * leverage
    return round(pnl, 2)

def get_coin_day_number(trades, trade, today_str=None, status=None):
    sym = (trade.get('symbol') or '').upper()
    if not sym:
        return 1
    if is_w_cat(trade.get('category_id'), trade.get('release_entry')):
        return 1
    n, _ = get_chain_info(trades, sym, trade)
    return max(1, int(n))

def is_release_entry(trades, symbol, current_ts, lock_hours=24, window_hours=48):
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
    if not val:
        return set()
    if val is True:
        return {'z'}
    s = str(val).strip().lower()
    tags = set()
    for token in s.split():
        if token in ('w', 'x', 'y', 'z', 'u'):
            tags.add(token)
        elif token in ('u_drop', 'u_rise'):
            tags.add('u')
            tags.add(token)
        elif token in ('wz', 'wx', 'wy'):
            tags.add('w')
            tags.add(token[1])
        else:
            tags.add(token)
    return tags

def get_u_rise_entry_drop(growth):
    try:
        g = float(growth or 0)
    except Exception:
        g = 0.0
    if g >= 50.0:
        return 0.33
    elif g >= 40.0:
        return 0.30
    return 0.25

def format_u_rise_bracket(growth):
    try:
        g = float(growth or 0)
    except Exception:
        g = 0.0
    if g < 10.0:
        return "مثبت 1 الی 10 درصد"
    elif g < 20.0:
        return "مثبت 10 الی 20 درصد"
    elif g < 30.0:
        return "مثبت 20 الی 30 درصد"
    elif g < 40.0:
        return "مثبت 30 الی 40 درصد"
    elif g < 50.0:
        return "مثبت 40 الی 50 درصد"
    return "مثبت 50 الی 60 درصد"

def format_head_line(daily_count, word, coin_num=1, release_flag=False):
    prefix = str(int(daily_count)) if (daily_count and int(daily_count) >= 1) else ""
    tag = ""
    if release_flag:
        rf = str(release_flag).strip().lower()
        if rf == 'true':
            tag = 'z'
        elif rf:
            tag = rf
    parts = []
    if prefix:
        parts.append(prefix)
    if tag in ('u_drop', 'u_rise', 'u'):
        w_str = str(word).strip().lower()
        if w_str in ('tp', 'stop'):
            parts.append(f"u خرید {word}")
        else:
            mode_fa = "ریزشی" if tag == 'u_drop' else "رشدی"
            parts.append(f"u خرید {mode_fa}")
    elif tag == 'w':
        parts.append("w")
        parts.append(str(word))
    elif tag == 'v':
        parts.append("v")
        parts.append(str(word))
        if coin_num and int(coin_num) > 1:
            parts.append(str(int(coin_num)))
    elif tag:
        seq_num = int(coin_num) if (coin_num and int(coin_num) >= 1) else 1
        parts.append(f"{tag}{seq_num}")
        parts.append(str(word))
    else:
        parts.append(str(word))
        if coin_num and int(coin_num) > 1:
            parts.append(str(int(coin_num)))
    return " ".join(parts)

def get_display_tag(cat_id, release_flag=None):
    """برگرداندن تگ نمایشی سرخط پیام: اگر معامله تگ خاص (w, u, x, y, z) نداشته باشد و جزو دسته v (30 تا 60%) باشد، تگ 'v' برمی‌گرداند."""
    if release_flag:
        return release_flag
    if is_v_cat(cat_id):
        return 'v'
    return False

def coin_is_z(trades, symbol, current_ts, today_str):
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

def compute_w_context(symbol, df_24h, peak_idx, current_utc_ts=None):
    """محاسبه روند ۲۴ ساعت قبل از قله (گاوی/خرسی + درصد) و مدت زمان ریزش از قله تا لحظه ورود برای دسته w"""
    result = {'pre_trend': '', 'drop_duration': ''}
    try:
        if df_24h is None or len(df_24h) == 0 or 'time' not in df_24h.columns:
            return result
        now_utc = float(current_utc_ts) if current_utc_ts else time.time()
        p_idx = int(peak_idx) if (peak_idx is not None and int(peak_idx) >= 0 and int(peak_idx) in df_24h.index) else int(df_24h['high'].astype(float).idxmax())
        peak_ts = float(df_24h.loc[p_idx, 'time'])
        if peak_ts > 1e11:
            peak_ts /= 1000.0

        # ۱. محاسبه روند ۲۴ کندل قبل از قله از روی ۴۸ کندل ۱ ساعته
        df_48 = get_candles(symbol, resolution=60, num_candles=48)
        if df_48 is not None and len(df_48) >= 2 and 'time' in df_48.columns:
            times_48 = df_48['time'].astype(float)
            if float(times_48.max()) > 1e11:
                times_48 = times_48 / 1000.0
            pre_df = df_48.loc[times_48 < peak_ts].tail(24)
            if len(pre_df) >= 2:
                pre_lows = pre_df['low'].astype(float)
                pre_highs = pre_df['high'].astype(float)
                low_i = int(pre_lows.idxmin())
                high_i = int(pre_highs.idxmax())
                pre_low = float(pre_lows.loc[low_i])
                pre_high = float(pre_highs.loc[high_i])
                if pre_low > 0 and pre_high > 0:
                    if low_i < high_i:
                        is_bull = True
                    elif low_i > high_i:
                        is_bull = False
                    else:
                        is_bull = float(pre_df.loc[high_i, 'close']) >= float(pre_df.loc[high_i, 'open'])
                    if is_bull:
                        pct = ((pre_high - pre_low) / pre_low) * 100.0
                        result['pre_trend'] = f"گاوی +{pct:.2f}٪"
                    else:
                        pct = ((pre_high - pre_low) / pre_high) * 100.0
                        result['pre_trend'] = f"خرسی -{pct:.2f}٪"

        # ۲. محاسبه مدت زمان ریزش از قله تا لحظه ورود
        exact_peak_ts = peak_ts
        elapsed_sec = max(0, int(now_utc - exact_peak_ts))
        if elapsed_sec < 7200:
            df_1m = get_candles(symbol, resolution=1, num_candles=120)
            if df_1m is not None and len(df_1m) > 0 and 'time' in df_1m.columns:
                t1m = df_1m['time'].astype(float)
                if float(t1m.max()) > 1e11:
                    t1m = t1m / 1000.0
                sub_1m = df_1m.loc[t1m >= peak_ts]
                if len(sub_1m) > 0:
                    m_idx = int(sub_1m['high'].astype(float).idxmax())
                    m_ts = float(sub_1m.loc[m_idx, 'time'])
                    if m_ts > 1e11:
                        m_ts /= 1000.0
                    exact_peak_ts = m_ts
                    elapsed_sec = max(0, int(now_utc - exact_peak_ts))

        hours = elapsed_sec // 3600
        mins = (elapsed_sec % 3600) // 60
        if hours > 0 and mins > 0:
            result['drop_duration'] = f"{hours} ساعت و {mins} دقیقه"
        elif hours > 0:
            result['drop_duration'] = f"{hours} ساعت"
        elif mins > 0:
            result['drop_duration'] = f"{mins} دقیقه"
        else:
            result['drop_duration'] = "کمتر از ۱ دقیقه"
    except Exception:
        pass
    return result

def format_growth_or_drop_line(cat_name, growth, low, high, release_flag=False, entry=None, tp=None, exit_price=None, w_info=None):
    tags = parse_release_tags(release_flag)
    if 'u_drop' in tags:
        return "دسته بندی ریزش منفی 25 %"
    if 'u_rise' in tags:
        bracket = format_u_rise_bracket(growth)
        return f"دسته بندی رشد {bracket} میزان رشد +{float(growth or 0):.2f} %"
    if 'w' in tags:
        parts = []
        if isinstance(w_info, dict):
            pre_str = str(w_info.get('pre_trend') or '').strip()
            dur_str = str(w_info.get('drop_duration') or '').strip()
            if pre_str:
                parts.append(f"قبل ریزش: {pre_str}")
            if dur_str:
                parts.append(f"مدت ریزش: {dur_str}")
        parts.append("ریزش منفی 15 %")
        return " | ".join(parts)
    return f"دسته بندی رشد: {cat_name} میزان رشد: +{growth:.2f} %"

def generate_entry_message(trade_type, symbol, cat_name, growth, neg_percent, low, high, entry, tp, stop, vol, date_str, coin_num=1, daily_count=0, release_flag=False, w_info=None):
    name = clean_symbol(symbol).lower()
    type_str = "فروش" if trade_type == 'short' else "خرید"
    head = format_head_line(daily_count, type_str, coin_num=coin_num, release_flag=release_flag)
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp, w_info=w_info)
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
        dt = datetime.fromtimestamp(float(ts) - 12600.0, timezone(timedelta(hours=3, minutes=30)))
        s_date = jdatetime.datetime.fromgregorian(datetime=dt.replace(tzinfo=None)).strftime('%Y %m %d')
        s_time = dt.strftime('%H : %M')
        return f"{s_date} ساعت {s_time} دقیقه"
    except Exception:
        return current_date_str

def generate_exit_message(exit_type, symbol, cat_name, growth, neg_percent, low, high, entry, tp, stop, vol, start_date_str, end_date_str, duration_str, daily_count, trade_type, coin_num=1, release_flag=False, daily_tp_count=None, daily_stop_count=None, daily_net_pnl=None, w_info=None):
    name = clean_symbol(symbol).lower()
    status_fa = str(exit_type)
    head = format_head_line(daily_count, status_fa, coin_num=coin_num, release_flag=release_flag)
    actual_exit = tp if str(exit_type).lower() == 'tp' else stop
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp, exit_price=actual_exit, w_info=w_info)
    status_line = ""
    if daily_tp_count is not None and daily_stop_count is not None:
        tp_c = int(daily_tp_count)
        st_c = int(daily_stop_count)
        if daily_net_pnl is not None:
            diff_units = round(float(daily_net_pnl) / 100.0, 2)
        else:
            diff_units = float(tp_c - st_c)
        if diff_units > 0:
            val_str = str(int(diff_units)) if float(diff_units).is_integer() else f"{diff_units:g}"
            eq_str = f"{val_str}  tp"
        elif diff_units < 0:
            abs_u = abs(diff_units)
            val_str = str(int(abs_u)) if float(abs_u).is_integer() else f"{abs_u:g}"
            eq_str = f"{val_str}  stop"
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

def generate_critical_exit_message(symbol, cat_name, growth, low, high, entry, tp, stop, vol, start_date_str, end_date_str, duration_str, critical_num, pnl_val, daily_tp_count=None, daily_stop_count=None, release_flag=False, close_price=None, daily_net_pnl=None, w_info=None):
    name = clean_symbol(symbol).lower()
    pnl_int = int(round(float(pnl_val or 0)))
    growth_line = format_growth_or_drop_line(cat_name, growth, low, high, release_flag=release_flag, entry=entry, tp=tp, exit_price=close_price, w_info=w_info)
    status_line = ""
    if daily_tp_count is not None and daily_stop_count is not None:
        tp_c = int(daily_tp_count)
        st_c = int(daily_stop_count)
        if daily_net_pnl is not None:
            diff_units = round(float(daily_net_pnl) / 100.0, 2)
        else:
            diff_units = float(tp_c - st_c)
        if diff_units > 0:
            val_str = str(int(diff_units)) if float(diff_units).is_integer() else f"{diff_units:g}"
            eq_str = f"{val_str}  tp"
        elif diff_units < 0:
            abs_u = abs(diff_units)
            val_str = str(int(abs_u)) if float(abs_u).is_integer() else f"{abs_u:g}"
            eq_str = f"{val_str}  stop"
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

PLUS_100_CATS = {
    "100_200", "200_300", "300_400", "400_500", "500_600",
    "600_700", "700_800", "800_900", "900_1000", "1000_plus"
}
V_CATS = {"30_40", "40_50", "50_60"}
CASCADE_TIMEOUT_SECONDS = 12 * 3600  # فیلتر تایم ۱۲ ساعته برای فعال شدن تی‌پی‌های دوم به بعد
V_CASCADE_TIMEOUT_SECONDS = 12 * 3600  # فیلتر تایم ۱۲ ساعته برای معامله دوم در دسته‌های v (30 تا 60%)

def get_cascade_timeout(cat_id):
    return V_CASCADE_TIMEOUT_SECONDS if is_v_cat(cat_id) else CASCADE_TIMEOUT_SECONDS

def is_plus_100_cat(cat_id):
    return cat_id in PLUS_100_CATS

def is_v_cat(cat_id):
    return cat_id in V_CATS

U_CATS = {"u_drop", "u_rise"}

def is_w_cat(cat_id, release_flag=None):
    if cat_id == "w_drop":
        return True
    if release_flag and 'w' in parse_release_tags(release_flag):
        return True
    return False

def is_u_cat(cat_id, release_flag=None):
    if cat_id in U_CATS:
        return True
    if release_flag and 'u' in parse_release_tags(release_flag):
        return True
    return False

def get_closed_trade_pnl_rounded(cat_id, status, release_flag=None):
    """سود و ضرر گرد شده برای محاسبات و خروجی:
    - دسته v (30، 40، 50) و دسته w (ریزش -15٪): هر tp = +50% و هر stop = -100%
    - سایر دسته‌ها (عادی 60+): هر tp = +100% و هر stop = -100%"""
    st = str(status or '').lower()
    if st == 'tp':
        return 50.0 if (is_v_cat(cat_id) or is_w_cat(cat_id, release_flag)) else 100.0
    elif st == 'stop':
        return -100.0
    return 0.0

def get_100plus_cat(growth):
    if growth >= 1000:
        return "1000_plus"
    elif growth >= 900:
        return "900_1000"
    elif growth >= 800:
        return "800_900"
    elif growth >= 700:
        return "700_800"
    elif growth >= 600:
        return "600_700"
    elif growth >= 500:
        return "500_600"
    elif growth >= 400:
        return "400_500"
    elif growth >= 300:
        return "300_400"
    elif growth >= 200:
        return "200_300"
    return "100_200"

_SUB_100_ORDER = ["90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
_PLUS_100_LADDER = [
    (1000, "1000_plus"), (900, "900_1000"), (800, "800_900"), (700, "700_800"),
    (600, "600_700"), (500, "500_600"), (400, "400_500"), (300, "300_400"),
    (200, "200_300"), (100, "100_200"),
]

def get_valid_categories(growth):
    if growth >= 100:
        top_cats = [cid for thresh, cid in _PLUS_100_LADDER if growth >= thresh]
        return top_cats + _SUB_100_ORDER
    elif 90 <= growth < 100:
        return ["90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 80 <= growth < 90:
        return ["80_90", "70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 70 <= growth < 80:
        return ["70_80", "60_70", "50_60", "40_50", "30_40"]
    elif 60 <= growth < 70:
        return ["60_70", "50_60", "40_50", "30_40"]
    elif 50 <= growth < 60:
        return ["50_60", "40_50", "30_40"]
    elif 40 <= growth < 50:
        return ["40_50", "30_40"]
    elif 30 <= growth < 40:
        return ["30_40"]
    return []

def get_category_for_growth(growth_val):
    if growth_val >= 100:
        return get_100plus_cat(growth_val)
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
    return "30_40"

CAT_ORDER = [
    "1000_plus", "900_1000", "800_900", "700_800", "600_700", "500_600",
    "400_500", "300_400", "200_300", "100_200",
    "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40"
]

def get_tp_blocked_categories(trades, symbol, current_ts, cur_high=None):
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
        # دسته v: پس از TP، با زدن قله جدید قفل باز می‌شود (توضیحات بند ۶)
        if (
            is_v_cat(cat)
            and cur_high is not None
            and float(t.get('high') or 0) > 0
            and float(cur_high) > float(t.get('high') or 0) * 1.0001
        ):
            continue
        # سایر دسته‌ها: اگر بیش از ۱۲ ساعت گذشته و ارز قله جدید زده باشد، قفل باز می‌شود
        if (
            cur_high is not None
            and ref_ts > 0
            and (current_ts - ref_ts) > get_cascade_timeout(cat)
            and float(t.get('high') or 0) > 0
            and float(cur_high) > float(t.get('high') or 0) * 1.0001
        ):
            continue
        if not is_plus_100_cat(cat):
            blocked.add(cat)
    return blocked

def is_critical_tp_locked_24h(trades, symbol, current_ts):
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
    return CATEGORIES.get(cat_id, {}).get('name_fa', '')

# حداکثر تعداد tp هر زنجیره بر اساس دسته شروع:
# 30-40, 40-50, 50-60, 60-70: 1 | 70-80, 80-90, 90-100, 100-200: 2 (+20% روی پله آخر)
# 200-300: 2 (پشتبندی بدون +20%) | 300-400: 3 | 400-500, 500-600: 4 | 600-700 تا 1000+: 5
CATEGORY_TP_CAP = {
    '30_40': 2,
    '40_50': 2,
    '50_60': 2,
    '60_70': 2,
    '70_80': 2,
    '80_90': 2,
    '90_100': 2,
    '100_200': 2,
    '200_300': 3,
    '300_400': 3,
    '400_500': 3,
    '500_600': 4,
    '600_700': 4,
    '700_800': 4,
    '800_900': 4,
    '900_1000': 4,
    '1000_plus': 4,
    'w_drop': 1,
    'u_drop': 1,
    'u_rise': 1,
}

def get_chain_tp_cap(start_cat, release_flag=None):
    tags = parse_release_tags(release_flag)
    if 'w' in tags or start_cat == 'w_drop' or 'u' in tags or start_cat in U_CATS:
        return 1
    return CATEGORY_TP_CAP.get(start_cat, 3)

def is_cascade_trade(trades, trade):
    if 'leg' in trade:
        return trade.get('leg') in ('tp', 'stop')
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
                or abs(entry - level * 1.07) / (level * 1.07) <= 0.005
                or abs(entry - level * 1.10) / (level * 1.10) <= 0.005
                or abs(entry - level * 1.12) / (level * 1.12) <= 0.005
                or abs(entry - level * 1.15) / (level * 1.15) <= 0.005
                or abs(entry - level * 1.20) / (level * 1.20) <= 0.005
                or abs(entry - level * 1.22) / (level * 1.22) <= 0.005
                or abs(entry - level * 1.40) / (level * 1.40) <= 0.005
            ):
                return True
    return False

def get_chain_info(trades, symbol, trade):
    lst = [t for t in trades if (t.get('symbol') or '').upper() == symbol.upper()]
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
            prev_ts = float(lst[j-1].get('close_timestamp') or lst[j-1].get('open_timestamp') or 0)
            gap = float(lst[j].get('open_timestamp') or 0) - prev_ts
            if gap > 24 * 3600:
                break
        except Exception:
            pass
        j -= 1
    return i - j + 1, lst[j].get('category_id')

def cascade_bump(start_cat, step, release_flag=None):
    """ضریب نقطه ورود پشتبند نسبت به tp معامله قبلی:
    - دسته v: ورود دوم در 30_40 معادل +۷٪ (1.07) و در 40_50 و 50_60 معادل +۱۲٪ (1.12) بالاتر از تی‌پی اول
    - دسته 90_100: دارای ۳ تی‌پی؛ ورود سوم ۵٪ بالاتر از تی‌پی قبلی (1.05)
    - سایر دسته‌های عادی (60-80 و 100-600+): بدون +۲۰٪ و روی همان نقطه تی‌پی/ورود قبلی (1.00)
    - دسته w: پله آخر ۲۰٪ (1.20) و پله میانی همان تی‌پی قبلی (1.00)"""
    tags = parse_release_tags(release_flag)
    if 'w' in tags:
        cap = get_chain_tp_cap(start_cat, release_flag)
        if cap is not None and int(step) >= int(cap):
            return 1.20
        return 1.00
    if start_cat == '30_40' and int(step) == 2:
        return 1.07
    if start_cat in ('40_50', '50_60') and int(step) == 2:
        return 1.12
    if start_cat == '60_70' and int(step) == 2:
        return 1.22
    if start_cat == '70_80' and int(step) == 2:
        return 1.20
    if start_cat in ('80_90', '90_100') and int(step) == 2:
        return 1.15
    if start_cat == '100_200' and int(step) == 2:
        return 1.40
    if start_cat == '200_300' and int(step) in (2, 3):
        return 1.20
    if start_cat == '300_400' and int(step) == 3:
        return 1.20
    if start_cat in ('500_600', '600_700', '700_800', '800_900', '900_1000', '1000_plus') and int(step) == 4:
        return 1.20
    return 1.00

def chain_cap_reached(trades, symbol, trade):
    n, start_cat = get_chain_info(trades, symbol, trade)
    cap = get_chain_tp_cap(start_cat, trade.get('release_entry'))
    if cap is None:
        return False
    return n >= cap

def post_lock_new_peak(df, stop_ts_iran, last_high, min_rise=0.30):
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
    try:
        if df is None or len(df) == 0:
            return False
        highs = df['high'].astype(float)
        lows = df['low'].astype(float)
        low_idx = int(lows.idxmin())
        high_idx = int(highs.idxmax())
        if low_idx < high_idx:
            return True
        if low_idx == high_idx:
            return float(df.loc[high_idx, 'close']) >= float(df.loc[high_idx, 'open'])
        # اگر قبل از سقف یک کف وجود داشته و از آن کف تا سقف حداقل 30% رشد کرده،
        # حتی اگر بعداً در ریزش کف جدید زده باشد، همچنان حرکت رشدی (دسته v/عادی) محسوب می‌شود نه دابلیو
        if high_idx > 0:
            pre_low = float(lows.loc[:high_idx - 1].min())
            high_val = float(highs.loc[high_idx])
            if pre_low > 0 and (((high_val - pre_low) / pre_low) * 100.0) >= 30.0:
                return True
        return False
    except Exception:
        return False

def has_normal_pumped_trade_24h(trades, symbol, current_ts):
    sym = symbol.upper()
    t_day = str(today_str).replace(' ', '/')
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        if t.get('category_id') not in NORMAL_60PLUS_CATS:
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

def find_new_peak_after(df, since_ts_utc, ref_high):
    """بررسی ثبت قله جدید واقعی پس از بسته شدن معامله قبلی.
    خروجی: (مقدار قله جدید، اندیس کندل) یا (0.0, -1)"""
    try:
        if df is None or len(df) == 0 or 'high' not in df.columns:
            return 0.0, -1
        ref_h = float(ref_high or 0)
        if 'time' in df.columns:
            times = df['time'].astype(float)
            if float(times.max()) > 1e11:
                times = times / 1000.0
            mask = (times + 3600.0) > float(since_ts_utc)
            if not bool(mask.any()):
                return 0.0, -1
            sub_highs = df.loc[mask, 'high'].astype(float)
        else:
            sub_highs = df['high'].astype(float)
        peak_idx = int(sub_highs.idxmax())
        peak_val = float(sub_highs.loc[peak_idx])
        if ref_h <= 0 or peak_val > ref_h * 1.0001:
            return peak_val, peak_idx
        return 0.0, -1
    except Exception:
        return 0.0, -1

def is_w_sudden_drop(df, min_pre_range=1.0, max_pre_range=10.0, min_drop=15.0):
    """شرایط ورود اولیه دسته دابلیو:
    ریزش حداقل 15 درصد از سقف (بیشترین قیمت) به پایین بدون محدودیت دایره نوسان"""
    try:
        if df is None or len(df) < 2:
            return False
        highs = df['high'].astype(float)
        lows = df['low'].astype(float)
        high_idx = int(highs.idxmax())
        high_val = float(highs.loc[high_idx])
        post_low = float(lows.loc[high_idx:].min())
        if high_val <= 0 or post_low <= 0:
            return False
        drop_pct = ((high_val - post_low) / high_val) * 100.0
        return drop_pct >= min_drop
    except Exception:
        return False

def get_w_tp_lock_state(trades, symbol, current_ts, df=None):
    """بررسی قفل پس از TP در دسته دابلیو (بند 8 و 9.2):
    - پس از TP وارد دسته x نمی‌شود
    - تا 24 ساعت وارد معامله مجدد نمی‌شود مگر اینکه قله جدید واقعی پس از بسته شدن معامله ثبت شود
    خروجی: (locked, new_peak_val, new_peak_idx, had_recent_w_tp)"""
    sym = symbol.upper()
    w_tps = []
    last_stop_ts = 0.0
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        st = str(t.get('status') or '').lower()
        try:
            cts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            cts = 0.0
        if st == 'stop' and cts > last_stop_ts:
            last_stop_ts = cts
        if st == 'tp' and is_w_cat(t.get('category_id'), t.get('release_entry')) and cts > 0:
            w_tps.append((cts, t))
    if not w_tps:
        return False, 0.0, -1, False
    w_tps.sort(key=lambda x: x[0])
    last_ts, last_tp = w_tps[-1]
    if last_stop_ts > last_ts:
        return False, 0.0, -1, False
    if (current_ts - last_ts) >= 24 * 3600:
        return False, 0.0, -1, False
    ref_high = max(
        float(last_tp.get('tp_high') or 0),
        float(last_tp.get('high') or 0),
        float(last_tp.get('entry') or 0),
    )
    new_peak_val, new_peak_idx = find_new_peak_after(df, last_ts - 12600.0, ref_high)
    if new_peak_val > 0:
        return False, new_peak_val, new_peak_idx, True
    return True, 0.0, -1, True

def get_recent_w_stop_new_peak(trades, symbol, current_ts, df=None):
    """بررسی قله جدید پس از پایان قفل 24 ساعته استاپ دسته دابلیو (بند 7)"""
    sym = symbol.upper()
    w_stops = []
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        if str(t.get('status') or '').lower() == 'stop' and is_w_cat(t.get('category_id'), t.get('release_entry')):
            try:
                cts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
            except Exception:
                cts = 0.0
            if cts > 0:
                w_stops.append((cts, t))
    if not w_stops:
        return 0.0, -1
    w_stops.sort(key=lambda x: x[0])
    last_ts, last_st = w_stops[-1]
    age = current_ts - last_ts
    if not (24 * 3600 <= age < 48 * 3600):
        return 0.0, -1
    ref_high = max(
        float(last_st.get('stop_high') or 0),
        float(last_st.get('high') or 0),
        float(last_st.get('stop') or 0),
        float(last_st.get('entry') or 0),
    )
    return find_new_peak_after(df, last_ts - 12600.0, ref_high)

NORMAL_60PLUS_CATS = {
    "60_70", "70_80", "80_90", "90_100",
    "100_200", "200_300", "300_400", "400_500", "500_600",
    "600_700", "700_800", "800_900", "900_1000", "1000_plus"
}

def has_normal_60plus_trade_48h(trades, symbol, current_ts):
    """بررسی اینکه آیا ارز در 48 ساعت اخیر در دسته‌های عادی رشدی (60% به بالا) معامله شده است یا خیر"""
    sym = symbol.upper()
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        if t.get('category_id') not in NORMAL_60PLUS_CATS:
            continue
        if 'w' in parse_release_tags(t.get('release_entry')) or 'u' in parse_release_tags(t.get('release_entry')):
            continue
        try:
            ref_ts = float(t.get('open_timestamp') or t.get('close_timestamp') or 0)
        except Exception:
            ref_ts = 0.0
        if ref_ts > 0 and (current_ts - ref_ts) < (48 * 3600):
            return True
    return False

def is_real_48h_growth_over_limit(symbol, peak_ts_utc, high_val, max_growth=40.0):
    """بررسی کف واقعی 48 ساعت قبل از قله برای جلوگیری از ورود ارزهایی که قبلاً 70-80% پامپ کرده‌اند به دسته u رشدی"""
    try:
        if not symbol or not high_val or float(high_val) <= 0:
            return False
        df_48 = get_candles(symbol, resolution=60, num_candles=48)
        if df_48 is None or len(df_48) < 2:
            return False
        if 'time' in df_48.columns and peak_ts_utc and float(peak_ts_utc) > 0:
            times = df_48['time'].astype(float)
            if float(times.max()) > 1e11:
                times = times / 1000.0
            pre_mask = times < float(peak_ts_utc)
            if bool(pre_mask.any()):
                low_48_pre = float(df_48.loc[pre_mask, 'low'].astype(float).min())
                if low_48_pre > 0:
                    real_growth = ((float(high_val) - low_48_pre) / low_48_pre) * 100.0
                    if real_growth > float(max_growth):
                        return True
        return False
    except Exception:
        return False

def detect_u_mode(df, symbol=None):
    """تشخیص شرایط ورود دسته u (لانگ) در دو حالت:
    حالت 1 (u_drop - ریزشی): ریزش حداقل 25% از سقف، در حالی که پیش از ریزش اختلاف سقف تا کف بین 1 تا 10 درصد بوده و از سقف به پایین محاسبه می‌شود.
    حالت 2 (u_rise - رشدی): رشد واقعی از کف به سقف بین 1 تا 40 درصد (با کنترل کف 48 ساعته) و سپس ریزش حداقل 25% از سقف.
    خروجی: (u_cat_id, ref_high, u_growth_pct, peak_idx) یا (None, 0.0, 0.0, -1)"""
    try:
        if df is None or len(df) < 2:
            return None, 0.0, 0.0, -1
        highs = df['high'].astype(float)
        lows = df['low'].astype(float)
        opens = df['open'].astype(float)
        closes = df['close'].astype(float)

        high_idx = int(highs.idxmax())
        high_val = float(highs.loc[high_idx])
        if high_val <= 0:
            return None, 0.0, 0.0, -1

        post_low = float(lows.loc[high_idx:].min())
        if post_low <= 0:
            return None, 0.0, 0.0, -1

        drop_from_high = ((high_val - post_low) / high_val) * 100.0
        if drop_from_high < 25.0:
            return None, 0.0, 0.0, -1

        # کف پیش از ریزش (بدون لحاظ کردن شدوی ریزش در خود کندل سقف)
        if high_idx > 0:
            pre_slice = df.loc[:high_idx - 1]
            pre_low_idx = int(pre_slice['low'].astype(float).idxmin())
            pre_low_candles = float(pre_slice.loc[pre_low_idx, 'low'])
            high_open = float(opens.loc[high_idx])
            if high_open > 0 and high_open < pre_low_candles:
                pre_low = high_open
            else:
                pre_low = pre_low_candles
            # اگر کندل سقف خودش رشد صعودی داشته و پس از آن ریزش کرده، کف خودش نیز قبل از سقف بوده است
            if float(closes.loc[high_idx]) >= high_open and float(lows.loc[high_idx]) > 0:
                if float(lows.loc[high_idx]) < pre_low:
                    pre_low = float(lows.loc[high_idx])
                    pre_low_idx = high_idx
        else:
            high_open = float(opens.loc[0])
            c0_low = float(lows.loc[0])
            c0_close = float(closes.loc[0])
            pre_low_idx = 0
            c0_drop_pct = ((high_val - c0_low) / high_val) * 100.0 if (c0_low > 0 and high_val > 0) else 0.0
            # اگر در همان کندل اول ریزش شدید (حداقل 15% یا کندل قرمز بیش از 10%) شروع شده باشد،
            # کف همان کندل جزئی از ریزش است و اوپن کندل اول مبنای قبل از ریزش قرار می‌گیرد
            if c0_drop_pct >= 15.0 or (c0_close < high_open and c0_drop_pct > 10.0):
                pre_low = high_open if high_open > 0 else c0_low
            else:
                pre_low = c0_low
                if high_val > 0 and ((high_val - pre_low) / high_val) * 100.0 < 1.0:
                    non_crash = lows[lows > high_val * 0.85]
                    if len(non_crash) > 0:
                        pre_low = min(pre_low, float(non_crash.min()))

        if pre_low <= 0:
            return None, 0.0, 0.0, -1

        pre_rise_pct = ((high_val - pre_low) / pre_low) * 100.0
        pre_drop_pct = ((high_val - pre_low) / high_val) * 100.0

        if pre_rise_pct > 60.0:
            return None, 0.0, 0.0, -1

        # حالت 2 (u_rise - رشدی) برای بازه 10 تا 60 درصد (فیلتر رشد 48 ساعته فعلاً غیرفعال)
        if pre_rise_pct > 10.0:
            req_drop = get_u_rise_entry_drop(pre_rise_pct) * 100.0
            if drop_from_high < req_drop:
                return None, 0.0, 0.0, -1
            if pre_low_idx < high_idx or (pre_low_idx == high_idx and float(closes.loc[high_idx]) >= float(opens.loc[high_idx])):
                return "u_rise", high_val, pre_rise_pct, high_idx
            return None, 0.0, 0.0, -1

        # بازه 1 تا 10 درصد: تفکیک ریزشی (سقف به پایین) از رشدی (کف به سقف)
        if 1.0 <= pre_drop_pct <= 10.0 or 1.0 <= pre_rise_pct <= 10.0:
            is_pre_up = (
                high_idx > 0
                and pre_low_idx < high_idx
                and float(closes.loc[high_idx - 1]) > float(opens.iloc[0]) * 1.005
            )
            if is_pre_up and 1.0 <= pre_rise_pct <= 10.0:
                return "u_rise", high_val, pre_rise_pct, high_idx
            if 1.0 <= pre_drop_pct <= 10.0 or 1.0 <= pre_rise_pct <= 10.0:
                return "u_drop", high_val, drop_from_high, high_idx

        return None, 0.0, 0.0, -1
    except Exception:
        return None, 0.0, 0.0, -1

def get_u_tp_lock_state(trades, symbol, current_ts, df=None):
    """جلوگیری از ورود مجدد و تکراری دسته u پس از TP در 24 ساعت اخیر مگر با ثبت قله جدید واقعی"""
    sym = symbol.upper()
    u_tps = []
    last_stop_ts = 0.0
    for t in trades:
        if (t.get('symbol') or '').upper() != sym:
            continue
        st = str(t.get('status') or '').lower()
        try:
            cts = float(t.get('close_timestamp') or t.get('open_timestamp') or 0)
        except Exception:
            cts = 0.0
        if st == 'stop' and cts > last_stop_ts:
            last_stop_ts = cts
        if st == 'tp' and is_u_cat(t.get('category_id'), t.get('release_entry')) and cts > 0:
            u_tps.append((cts, t))
    if not u_tps:
        return False
    u_tps.sort(key=lambda x: x[0])
    last_ts, last_tp = u_tps[-1]
    if last_stop_ts > last_ts:
        return False
    if (current_ts - last_ts) >= 24 * 3600:
        return False
    ref_high = max(
        float(last_tp.get('tp_high') or 0),
        float(last_tp.get('high') or 0),
        float(last_tp.get('entry') or 0),
    )
    new_peak_val, _ = find_new_peak_after(df, last_ts - 12600.0, ref_high)
    return new_peak_val <= 0

def get_symbol_stop_state(trades, symbol, current_ts, high_24h=None, growth=None, df=None):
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
    was_w_stop = is_w_cat(last_stop_trade.get('category_id'), last_stop_trade.get('release_entry'))
    was_u_stop = is_u_cat(last_stop_trade.get('category_id'), last_stop_trade.get('release_entry'))
    has_w_origin = ('w' in last_stop_tags) or was_w_stop

    def _tag_with_origin(base_tag):
        if has_w_origin and base_tag:
            return f"w{base_tag}"
        return base_tag

    prev_stop_within_24h = (len(stop_trades) >= 2 and (last_ts - stop_trades[-2][0]) <= 24 * 3600)
    was_100plus_stop = (
        is_plus_100_cat(last_stop_trade.get('category_id'))
        or float(last_stop_trade.get('growth') or 0) >= 100
    )
    was_v_stop = is_v_cat(last_stop_trade.get('category_id')) and (not was_w_stop) and (not was_u_stop)
    is_x_mode = (
        bool(last_stop_tags & {'y', 'z', 'x'})
        or prev_stop_within_24h
    )

    # دسته یو (بند 6): اگر استاپ شد وارد دسته x می‌شود و تا 24 ساعت قفل است، پس از 24 ساعت وارد دسته‌های معاملات می‌شود
    if was_u_stop:
        if age < 24 * 3600:
            return True, False, True, 'x', 0.0
        return False, False, False, '', 0.0

    # دسته دابلیو (بند 7): اگر استاپ شد جز دسته x قرار می‌گیرد و تا 24 ساعت آینده تحت هیچ شرایطی وارد معامله نمی‌شود؛
    # پس از 24 ساعت فقط در صورت ثبت قله جدید مجاز به ورود به دسته رشدی یا مجدداً دسته دابلیو است
    if was_w_stop:
        if age < 24 * 3600:
            return True, False, True, 'x', 0.0
        if age >= 48 * 3600:
            return False, False, False, '', 0.0
        ref_high = max(last_high, last_x_high)
        np_val, _ = find_new_peak_after(df, max(last_ts, last_x_close_ts) - 12600.0, ref_high)
        if np_val <= 0:
            return True, False, True, 'x', 0.0
        return False, False, True, '', 0.0

    if is_x_mode:
        if age < 24 * 3600:
            return True, False, True, _tag_with_origin('x'), 0.0
        if age >= 48 * 3600:
            return False, False, False, '', 0.0
        ref_high = max(last_high, last_x_high)
        has_new_peak = (ref_high <= 0) or (cur_high > ref_high * 1.0001) or post_lock_new_peak(df, max(last_ts, last_x_close_ts), ref_high, min_rise=0.001)
        if not has_new_peak:
            return True, False, True, _tag_with_origin('x'), 0.0
        return False, False, True, _tag_with_origin('x'), 0.0

    if age >= 24 * 3600:
        return False, False, False, '', 0.0

    if (not was_100plus_stop) and cur_growth >= 100 and (df is None or is_bottom_to_top_move(df)):
        return False, True, True, 'y', 0.0

    # دسته z برای تمامی دسته‌های 30 تا 100 درصد و 100 درصد به بالا روی استاپ اول فعال است
    has_new_peak = (last_high <= 0) or (cur_high > last_high * 1.0001)
    if not has_new_peak:
        return True, False, True, '', 0.0

    return False, False, True, 'z', 0.0

def price_returned_to_level(df, since_ts_utc, level):
    try:
        if df is None or 'time' not in df.columns:
            return False
        times = df['time'].astype(float)
        if float(times.max()) > 1e12:
            times = times / 1000.0
        highs = df['high'].astype(float)
        lows = df['low'].astype(float)
        mask = times > (float(since_ts_utc) + 60)
        if not bool(mask.any()):
            return False
        return (float(highs[mask].max()) >= float(level)) or bool(((lows[mask] <= float(level)) & (highs[mask] >= float(level))).any())
    except Exception:
        return False

def price_touched_level_after(symbol, df, since_ts_utc, level):
    """بررسی برخورد قیمت (های یا لو) به نقطه ورود دوم پس از بسته شدن تی‌پی اول در کندل‌های ۱ ساعته و ۱ دقیقه‌ای"""
    if price_returned_to_level(df, since_ts_utc, level):
        return True
    try:
        lv = float(level or 0)
        if lv <= 0:
            return False
        elapsed_min = max(2, min(720, int((time.time() - float(since_ts_utc)) / 60) + 2))
        df_1m = get_candles(symbol, resolution=1, num_candles=min(elapsed_min, 720))
        if df_1m is None or len(df_1m) == 0:
            return False
        for _, row in df_1m.iterrows():
            ts = float(row['time'])
            if ts <= float(since_ts_utc):
                continue
            lo = float(row['low'])
            hi = float(row['high'])
            if hi >= lv or (lo <= lv <= hi):
                return True
        return False
    except Exception:
        return False

def count_recent_sub_trades(trades, symbol, current_ts, hours=24):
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
        return "bullish"
    elif down_pct >= 60.0:
        return "bearish"
    else:
        return "ranging"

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

ENTRY_MATCH_TOL = 0.005

MARKET_STATE_MAX_AGE = 240
MARKET_MIN_COVERAGE = 0.80
HAAL_DATA_URL = "https://raw.githubusercontent.com/mamal1366mamali/nobitex-bot/main/haal_data.json"
_MARKET_STATE = {'up': 0, 'down': 0, 'ts': 0.0}
_MARKET_CTX = {'app_data': None, 'overview': None}

def _ref_24h_pair(pair, tries=2, sleep_base=0.3):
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
    try:
        up = int(cached.get('up') or 0)
        down = int(cached.get('down') or 0)
        if up + down <= 0:
            return False
        total = int(cached.get('total') or 0)
        counted = int(cached.get('counted') or 0)
        if total > 0:
            return counted >= total * MARKET_MIN_COVERAGE
        return (up + down) >= 500
    except Exception:
        return False

def ensure_market_state():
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
DELIST_CHECK_INTERVAL = 6 * 3600
DELIST_CLOSE_BEFORE = 3 * 3600
DELIST_MAX_PER_RUN = 8

_MONTHS_EN = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4, 'may': 5, 'june': 6,
    'july': 7, 'august': 8, 'september': 9, 'october': 10, 'november': 11, 'december': 12
}

def real_now_ts():
    return datetime.now(timezone.utc).timestamp()

def ts_to_iran_str(ts):
    try:
        dt = datetime.fromtimestamp(float(ts), timezone(timedelta(hours=3, minutes=30)))
        jd = jdatetime.date.fromgregorian(date=dt.date())
        return f"{jd.year}/{jd.month:02d}/{jd.day:02d} ساعت {dt.hour:02d}:{dt.minute:02d}"
    except Exception:
        return "-"

def fetch_delist_announcements():
    try:
        r = requests.get(DELIST_SECTION_URL, headers={'User-Agent': 'Mozilla/5.0'}, timeout=25)
        if r.status_code != 200:
            return []
        j = r.json() or {}
        results = j.get('results') or j.get('articles') or []
        items = []
        for a in results:
            title = a.get('title') or ''
            if (a.get('id') and re.search(r'delist', title, re.I)
                    and re.search(r'(future|perpetual|contract|swap)', title, re.I)):
                items.append((str(a['id']), title))
        return items
    except Exception:
        return []

def parse_delist_deadline_utc(text):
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
    now = real_now_ts()
    try:
        last_check = float(app_data.get('delist_last_check') or 0)
    except Exception:
        last_check = 0.0
    if now - last_check < DELIST_CHECK_INTERVAL:
        return

    announcements = fetch_delist_announcements()
    if not announcements:
        return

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
            continue
        symbols, deadline = result
        seen.add(aid)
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
CAPITAL_MANAGEMENT_ENABLED = False
CRITICAL_CLOSE_ENABLED = False
W_CATEGORY_ENABLED = True
U_CATEGORY_ENABLED = False
CRITICAL_OPEN_LIMIT = 48
CRITICAL_CLOSE_COUNT = 3

CONTRACT_DETAIL_URL = "https://api.toobit.com/api/v1/exchangeInfo"

CAPITAL_SETTINGS = {
    'total_capital': 10.0,
    'max_trades': 50,
    'min_per_trade': 0.20,
    'max_per_trade': 10000.0,
    'default_leverage': 4,
    'allow_tier_downgrade': False,
}

CAPITAL_TIERS = [
    (10.0, 25.0, 0.20),
    (25.0, 50.0, 0.50),
    (50.0, 100.0, 1.0),
    (100.0, 200.0, 2.0),
    (200.0, 400.0, 4.0),
    (400.0, 800.0, 8.0),
    (800.0, 1600.0, 16.0),
    (1600.0, 3200.0, 32.0),
    (3200.0, 6400.0, 64.0),
    (6400.0, 12800.0, 128.0),
    (12800.0, 25600.0, 256.0),
    (25600.0, 51200.0, 512.0),
    (51200.0, 102400.0, 1024.0),
    (102400.0, 204800.0, 2048.0),
    (204800.0, 409600.0, 4096.0),
    (409600.0, 819200.0, 8192.0),
    (819200.0, 1638400.0, 10000.0),
    (1638400.0, float('inf'), 10000.0),
]

_contract_details_cache = {}

def get_contract_details():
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
    s = settings or CAPITAL_SETTINGS
    try:
        return max(0.0, float(s.get('total_capital', 0)))
    except Exception:
        return 0.0

def get_capital_tier_index(capital=None, app_data=None, settings=None):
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
    while cur_idx + 1 < len(CAPITAL_TIERS) and capital >= CAPITAL_TIERS[cur_idx + 1][0]:
        cur_idx += 1
    if s.get('allow_tier_downgrade', False):
        while cur_idx > 0 and capital <= CAPITAL_TIERS[cur_idx - 1][0]:
            cur_idx -= 1
    app_data['capital_tier_index'] = cur_idx
    return cur_idx

def get_margin_per_trade(capital=None, app_data=None, settings=None):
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
    return len([t for t in trades if t.get('status') == 'OPEN'])

def get_free_slots(trades, app_data=None, settings=None):
    s = settings or CAPITAL_SETTINGS
    capital = get_wallet_capital(s)
    per = get_margin_per_trade(capital, app_data=app_data, settings=s)
    if per <= 0:
        return 0
    return max(0, get_total_slots(capital, app_data=app_data, settings=s) - count_open_trades(trades))

def get_available_margin(trades, app_data=None, settings=None):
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
    s = settings or CAPITAL_SETTINGS
    lev = float(leverage or s.get('default_leverage', 4))
    if lev <= 0:
        lev = float(s.get('default_leverage', 4))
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
        t_lev = t.get('leverage') or cat_info.get('leverage', 4)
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

        today_crit_trades = [
            x for x in trades
            if str(x.get('close_time') or '').replace(' ', '/') == today_norm
            and x.get('status') == 'critical_tp'
        ]
        critical_num = len(today_crit_trades)

        today_normal_closed = [
            x for x in trades
            if str(x.get('close_time') or '').replace(' ', '/') == today_norm
            and x.get('status') in ['tp', 'stop']
        ]
        daily_tp_count = len([x for x in today_normal_closed if x.get('status') == 'tp'])
        daily_stop_count = len([x for x in today_normal_closed if x.get('status') == 'stop'])
        daily_net_pnl = sum(get_closed_trade_pnl_rounded(x.get('category_id'), x.get('status'), x.get('release_entry')) for x in today_normal_closed)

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
            daily_net_pnl=daily_net_pnl,
            w_info=t.get('w_info'),
        )
        if isinstance(pending_cascades, dict):
            pending_cascades.pop((t.get('symbol') or '').upper(), None)
        send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], msg_crit)
        send_telegram_message(get_exit_token(), [cat_info['report_channel']], msg_crit)
        closed_count += 1

    return closed_count

def process_markets(app_data):
    trades = app_data.setdefault('trades', [])
    is_paused = bool(app_data.get('bot_paused', False))
    market_overview = get_market_overview()
    _MARKET_CTX['app_data'] = app_data
    _MARKET_CTX['overview'] = market_overview
    market_trend = get_overall_market_trend(market_overview)
    symbols = list(market_overview.keys())

    current_ts = get_iran_ts()
    pending_cascades = app_data.setdefault('pending_cascades', {})
    for _pk in list(pending_cascades.keys()):
        try:
            _exp = float(pending_cascades[_pk].get('expires_ts') or 0)
        except Exception:
            _exp = 0.0
        if _exp <= 0 or current_ts > _exp:
            pending_cascades.pop(_pk, None)
    open_symbols = set([t['symbol'] for t in trades if t['status'] == 'OPEN'])

    check_delist_announcements(app_data, trades, current_ts)

    delist_symbols = set()
    for t in trades:
        dts = t.get('delist_ts')
        if dts and float(dts) + 86400 > real_now_ts():
            delist_symbols.add((t.get('symbol') or '').upper())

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
        closed_this_run = False

        for trade in open_trades_for_symbol:
            cat_id = trade.get('category_id') or '30_40'
            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')

            exit_type = None
            exit_price = None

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
                    c_mask = (c_times + 3600) >= start_utc_check
                    if bool(c_mask.any()):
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
            else:
                if current_close >= trade['tp'] or candle_high_hit >= trade['tp']:
                    exit_type = 'tp'
                    exit_price = trade['tp']
                elif current_close <= trade['stop'] or candle_low_hit <= trade['stop']:
                    exit_type = 'stop'
                    exit_price = trade['stop']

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
                        open_utc_guard = float(trade.get('open_timestamp') or current_ts) - 12600
                        safe_start_utc = max(open_utc_guard, start_utc_check - 60)
                        touch_res = first_touch_after(symbol, trade['tp'], trade['stop'], safe_start_utc, trade_type)
                        if touch_res in ('tp', 'stop'):
                            exit_type = touch_res
                            exit_price = trade['tp'] if touch_res == 'tp' else trade['stop']
                except Exception:
                    pass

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

                trade_lev = trade.get('leverage') or cat_info.get('leverage', 4)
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
                try:
                    start_iran = float(trade.get('last_seen_ts') or trade.get('open_timestamp') or current_ts)
                except Exception:
                    start_iran = float(current_ts)
                open_utc_guard2 = float(trade.get('open_timestamp') or current_ts) - 12600
                safe_start_utc2 = max(open_utc_guard2, (start_iran - 12600) - 60)
                real_order = first_touch_after(
                    symbol, trade['tp'], trade['stop'], safe_start_utc2, trade_type)
                if real_order and real_order != exit_type:
                    exit_type = real_order
                    exit_price = trade['tp'] if real_order == 'tp' else trade['stop']

                trade['status'] = exit_type
                trade['close_time'] = today_str
                trade['close_timestamp'] = int(current_ts)
                trade['close_date_str'] = current_date_str
                trade['close_price'] = exit_price
                closed_this_run = True
                if exit_type == 'stop':
                    trade['stop_high'] = max(
                        float(trade.get('high') or 0),
                        float(high_24h or 0),
                        float(exit_price or 0),
                    )
                elif exit_type == 'tp':
                    trade['tp_high'] = max(
                        float(trade.get('high') or 0),
                        float(high_24h or 0),
                    )

                start_date_str = trade.get('open_date_str') or format_shamsi_from_timestamp(trade.get('open_timestamp'))
                end_date_str = current_date_str
                start_ts = trade.get('open_timestamp', int(current_ts))
                end_ts = int(current_ts)
                duration_str = calculate_duration_str(start_ts, end_ts)
                trade['duration_str'] = duration_str

                trade_lev = trade.get('leverage') or cat_info.get('leverage', 4)
                if (is_v_cat(cat_id) or is_w_cat(cat_id, trade.get('release_entry')) or is_u_cat(cat_id, trade.get('release_entry'))) and exit_type in ('tp', 'stop'):
                    pnl = get_closed_trade_pnl_rounded(cat_id, exit_type, trade.get('release_entry'))
                elif trade_type == 'short':
                    pnl = calculate_short_pnl(trade['entry'], exit_price, leverage=trade_lev)
                else:
                    pnl = calculate_long_pnl(trade['entry'], exit_price, leverage=trade_lev)
                trade['pnl'] = pnl

                neg_pct = trade.get('neg_pct') or (round(cat_info['entry_drop'] * 100, 1) if (cat_info['entry_drop'] * 100) % 1 != 0 else int(cat_info['entry_drop'] * 100))

                today_closed_trades = [
                    t for t in trades
                    if str(t.get('close_time') or '').replace(' ', '/') == today_str.replace(' ', '/')
                    and t.get('status') in ['tp', 'stop']
                ]
                global_exit_count = len(today_closed_trades)
                daily_tp_count = len([t for t in today_closed_trades if t.get('status') == 'tp'])
                daily_stop_count = len([t for t in today_closed_trades if t.get('status') == 'stop'])
                daily_net_pnl = sum(get_closed_trade_pnl_rounded(t.get('category_id'), t.get('status'), t.get('release_entry')) for t in today_closed_trades)
                exit_label_global = f"{global_exit_count}"
                exit_label_cat = exit_label_global

                coin_num = get_coin_day_number(trades, trade, today_str, status=None)
                trade['coin_trade_num'] = coin_num

                msg_main = generate_exit_message(
                    exit_type, symbol, entry_level_cat_name(trade['entry'], trade['low'], cat_id), trade['growth'], neg_pct,
                    trade['low'], trade['high'], trade['entry'], trade['tp'], trade['stop'],
                    vol_str, start_date_str, end_date_str, duration_str, exit_label_global, trade_type, coin_num,
                    get_display_tag(cat_id, trade.get('release_entry')), daily_tp_count=daily_tp_count, daily_stop_count=daily_stop_count, daily_net_pnl=daily_net_pnl,
                    w_info=trade.get('w_info')
                )

                msg_cat = generate_exit_message(
                    exit_type, symbol, entry_level_cat_name(trade['entry'], trade['low'], cat_id), trade['growth'], neg_pct,
                    trade['low'], trade['high'], trade['entry'], trade['tp'], trade['stop'],
                    vol_str, start_date_str, end_date_str, duration_str, exit_label_cat, trade_type, coin_num,
                    get_display_tag(cat_id, trade.get('release_entry')), daily_tp_count=daily_tp_count, daily_stop_count=daily_stop_count, daily_net_pnl=daily_net_pnl,
                    w_info=trade.get('w_info')
                )

                save_data(app_data)
                send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], msg_main)
                if cat_info.get('report_channel') and cat_info['report_channel'] != CHANNEL_EXIT_MAIN:
                    send_telegram_message(get_exit_token(), [cat_info['report_channel']], msg_cat)

                if exit_type == 'stop':
                    pending_cascades.pop(symbol.upper(), None)

                # پشتبند بعد از TP:
                # - پله‌های میانی (bump == 1.00): بلافاصله روی همان نقطه تی‌پی قبلی باز می‌شوند
                # - پله آخر هر دسته (bump == 1.20): در pending_cascades با مهلت ۱۲ ساعته منتظر برگشت +۲۰٪ می‌ماند
                if exit_type == 'tp' and trade_type == 'short' and not is_paused:
                    cat_order = CAT_ORDER
                    if cat_id in cat_order:
                        t_tags = parse_release_tags(trade.get('release_entry'))
                        if 'w' in t_tags or cat_id == 'w_drop':
                            # دسته دابلیو فقط 1 تی‌پی دارد و پشتبند ندارد
                            next_cat_id = None
                        else:
                            next_cat_id = cat_id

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
                            if 'x' in t_tags:
                                c_tp_drop = 0.255
                                c_stop_rise = 0.20
                                c_leverage = 4
                            elif 'y' in t_tags:
                                c_tp_drop = 0.34
                                c_stop_rise = 0.28
                                c_leverage = 3
                            elif c_plus100 and 'z' not in t_tags:
                                c_tp_drop = 0.34
                                c_stop_rise = 0.28
                                c_leverage = 3
                            else:
                                c_tp_drop = next_cat_info['tp_drop']
                                c_stop_rise = next_cat_info['stop_rise']
                                c_leverage = next_cat_info.get('leverage', 4)

                            if (not next_already_traded and next_cat_enabled
                                    and not chain_cap_reached(trades, symbol, trade)):
                                _chain_n, _chain_cat = get_chain_info(trades, symbol, trade)
                                _next_step = _chain_n + 1
                                _bump = cascade_bump(_chain_cat, _next_step, trade.get('release_entry'))
                                _cap_c = get_chain_tp_cap(_chain_cat, trade.get('release_entry'))
                                # نکته ۴، ۴.۱ و ۴.۲: در تمامی دسته‌های چندتی‌پی، آخرین پله (جز دسته 90 که +5% بالاتر از تی‌پی است)
                                # کپی نقطه ورود معامله یکی مانده به آخر است و پس از بسته شدن تی‌پی در انتظار برگشت قیمت (تا ۱۲ ساعت) می‌ماند
                                _is_repeat_entry = (
                                    (_bump <= 1.0001)
                                    and (
                                        (_cap_c is not None and _cap_c >= 2 and _next_step == _cap_c)
                                        or (_chain_cat == '90_100' and _next_step == 2)
                                    )
                                )
                                if _is_repeat_entry:
                                    next_entry = round_price(float(trade.get('entry') or exit_price))
                                else:
                                    next_entry = round_price(exit_price * _bump)
                                next_tp = round_price(next_entry * (1 - c_tp_drop))
                                next_stop = round_price(next_entry * (1 + c_stop_rise))
                                next_neg_pct = 20 if ('x' in t_tags) else (25 if ('y' in t_tags or is_plus_100_cat(next_cat_id)) else drop_to_percent(next_cat_info['entry_drop']))

                                if _bump <= 1.0001 and (not _is_repeat_entry) and symbol.upper() not in delist_symbols and not is_critical_tp_locked_24h(trades, symbol, current_ts):
                                    # پله میانی: ورود مستقیم روی همان نقطه تی‌پی قبلی
                                    if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
                                        handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)
                                    c_cap_ok = True
                                    c_cap_size = None
                                    if CAPITAL_MANAGEMENT_ENABLED:
                                        c_cap_ok, _c_cap_reason, c_cap_size = capital_check(
                                            symbol, next_entry, trades, leverage=c_leverage, app_data=app_data)
                                    if c_cap_ok:
                                        cascade_trade = {
                                            'symbol': symbol,
                                            'category_id': next_cat_id,
                                            'growth': trade.get('growth', growth),
                                            'low': trade.get('low', low_24h),
                                            'high': trade.get('high', high_24h),
                                            'entry': next_entry,
                                            'tp': next_tp,
                                            'stop': next_stop,
                                            'neg_pct': next_neg_pct,
                                            'status': 'OPEN',
                                            'open_time': today_str,
                                            'open_timestamp': int(current_ts),
                                            'open_date_str': current_date_str,
                                            'close_time': '',
                                            'close_price': 0.0,
                                            'pnl': 0.0,
                                            'leverage': c_leverage,
                                            'leg': 'tp'
                                        }
                                        trades.append(cascade_trade)
                                        if CAPITAL_MANAGEMENT_ENABLED and c_cap_size:
                                            cascade_trade['cap_contracts'] = c_cap_size['contracts']
                                            cascade_trade['cap_margin'] = round(c_cap_size['margin_used'], 4)
                                            cascade_trade['cap_notional'] = round(c_cap_size['notional'], 4)
                                        c_tag = trade.get('release_entry') or ''
                                        if c_tag:
                                            cascade_trade['release_entry'] = c_tag

                                        today_trades = [t for t in trades if (t.get('open_time') or '').replace(' ', '/') == today_str.replace(' ', '/')]
                                        existing_global = [int(t['global_entry_num']) for t in today_trades if t.get('global_entry_num') is not None]
                                        global_entry_count = (max(existing_global) + 1) if existing_global else len(today_trades)
                                        existing_cat = [int(t['cat_entry_num']) for t in today_trades if t.get('category_id') == next_cat_id and t.get('cat_entry_num') is not None]
                                        cat_entry_count = (max(existing_cat) + 1) if existing_cat else 1

                                        cascade_trade['cat_entry_num'] = cat_entry_count
                                        cascade_trade['global_entry_num'] = global_entry_count
                                        c_coin_num = get_coin_day_number(trades, cascade_trade, today_str)
                                        cascade_trade['coin_trade_num'] = c_coin_num
                                        c_zflag = get_display_tag(next_cat_id, cascade_trade.get('release_entry'))

                                        c_msg_main = generate_entry_message(
                                            'short', symbol, entry_level_cat_name(next_entry, cascade_trade['low'], next_cat_id),
                                            cascade_trade['growth'], cascade_trade['neg_pct'],
                                            cascade_trade['low'], cascade_trade['high'], next_entry, next_tp, next_stop, vol_str, current_date_str,
                                            coin_num=c_coin_num, daily_count=global_entry_count, release_flag=c_zflag
                                        )
                                        c_msg_cat = generate_entry_message(
                                            'short', symbol, entry_level_cat_name(next_entry, cascade_trade['low'], next_cat_id),
                                            cascade_trade['growth'], cascade_trade['neg_pct'],
                                            cascade_trade['low'], cascade_trade['high'], next_entry, next_tp, next_stop, vol_str, current_date_str,
                                            coin_num=c_coin_num, daily_count=global_entry_count, release_flag=c_zflag
                                        )
                                        save_data(app_data)
                                        send_telegram_message(SELL_BOT_TOKEN, [PERSONAL_ID, next_cat_info['entry_channel']], c_msg_main)
                                        send_telegram_message(SELL_BOT_TOKEN, [next_cat_info['report_channel']], c_msg_cat)
                                else:
                                    # پله آخر (+۲۰٪ بالاتر از تی‌پی قبلی): ثبت در انتظار با مهلت ۱۲ ساعته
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
                                        'expires_ts': int(current_ts) + get_cascade_timeout(next_cat_id),
                                    }
                                    save_data(app_data)

            if trade.get('status') == 'OPEN':
                trade['last_seen_ts'] = int(current_ts)

        if is_paused:
            continue

        # ---------- بررسی پشتبند در انتظار (فیلتر تایم ۱۲ ساعته برای پله آخر +۲۰٪) ----------
        in_pending_cascade = False
        p_key = symbol.upper()
        if p_key in pending_cascades:
            p_item = pending_cascades[p_key]
            p_exp = float(p_item.get('expires_ts') or 0)
            if current_ts > p_exp:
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
                    if current_close >= p_stop:
                        pending_cascades.pop(p_key, None)
                        p_reached = False
                    elif 'w' in p_tags:
                        if not W_CATEGORY_ENABLED:
                            pending_cascades.pop(p_key, None)
                            continue
                        p_reached = crossed_entry_in_recent_1m(symbol, p_entry, current_close=current_close, lookback_minutes=8)
                    else:
                        p_reached = (current_close >= p_entry) or price_touched_level_after(symbol, df, p_tp_close_utc, p_entry)
                    if p_reached and (p_tp < current_close < p_stop):
                        p_cat_id = p_item['category_id']
                        p_cat_info = CATEGORIES.get(p_cat_id, CATEGORIES['30_40'])
                        p_lev = p_item.get('leverage') or p_cat_info.get('leverage', 4)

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
                            c_zflag = get_display_tag(p_cat_id, cascade_trade.get('release_entry'))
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

                            pending_cascades.pop(p_key, None)
                            save_data(app_data)
                            send_telegram_message(SELL_BOT_TOKEN, [PERSONAL_ID, p_cat_info['entry_channel']], c_msg_main)
                            send_telegram_message(SELL_BOT_TOKEN, [p_cat_info['report_channel']], c_msg_cat)
                            continue
                if p_key in pending_cascades:
                    in_pending_cascade = True

        # بند 9.1: اگر در همین اجرا معامله‌ای برای این ارز بسته شد یا هنوز معامله باز دارد، ورود مجدد ممنوع است
        if closed_this_run:
            continue

        has_open_any = any(
            t.get('symbol', '').upper() == symbol.upper() and t.get('status') == 'OPEN'
            for t in trades
        )
        if has_open_any:
            continue

        if symbol.upper() in delist_symbols:
            continue

        if is_critical_tp_locked_24h(trades, symbol, current_ts):
            continue

        locked, only_100plus, equality_required, release_tag, base_floor = get_symbol_stop_state(
            trades, symbol, current_ts, high_24h=high_24h, growth=growth, df=df)
        if locked:
            continue

        # توضیحات بند 6 و نکته 3 دسته v: پس از TP دسته v، اگر قله جدید زد و رشد به 100%+ رسید وارد دسته y شود
        if not release_tag and growth >= 100 and is_bottom_to_top_move(df):
            for _vt in reversed(trades):
                if (_vt.get('symbol') or '').upper() != symbol.upper():
                    continue
                if str(_vt.get('status') or '').lower() == 'tp' and is_v_cat(_vt.get('category_id')):
                    _vts = float(_vt.get('close_timestamp') or _vt.get('open_timestamp') or 0)
                    _vhi = float(_vt.get('high') or 0)
                    if _vts > 0 and (current_ts - _vts) < 24 * 3600 and _vhi > 0 and high_24h > _vhi * 1.0001:
                        release_tag = 'y'
                        only_100plus = True
                    break

        # بررسی قفل پس از TP دسته دابلیو (بند 8 و 9.2): تا 24 ساعت بدون قله جدید ورود دسته‌های شورت ممنوع است
        w_tp_locked, w_tp_new_peak, w_tp_peak_idx, had_recent_w_tp = get_w_tp_lock_state(
            trades, symbol, current_ts, df=df
        )

        is_up_move = is_bottom_to_top_move(df)
        w_ref_high = float(high_24h)
        w_peak_idx = -1
        is_w_mode = False
        if W_CATEGORY_ENABLED and not w_tp_locked:
            # حالت 1: ورود اولیه دسته دابلیو (نوسان روزانه 1 تا 10 درصد و ریزش حداقل 15 درصد از سقف)
            if (
                (not is_up_move)
                and (not has_normal_pumped_trade_24h(trades, symbol, current_ts))
                and is_w_sudden_drop(df, min_pre_range=1.0, max_pre_range=10.0, min_drop=15.0)
            ):
                is_w_mode = True
                w_ref_high = float(high_24h)
                try:
                    w_peak_idx = int(df['high'].astype(float).idxmax())
                except Exception:
                    w_peak_idx = 0
            else:
                # حالت 2: ورود مجدد دسته دابلیو روی قله جدید (پس از TP یا پس از قفل 24 ساعته STOP)
                # فقط ریزش 15 درصدی از سقف جدید بدون محاسبه کف (در صورتی که شرایط دسته رشدی نداشته باشد)
                re_peak_val, re_peak_idx = (w_tp_new_peak, w_tp_peak_idx) if had_recent_w_tp else get_recent_w_stop_new_peak(trades, symbol, current_ts, df=df)
                if re_peak_val > 0 and re_peak_idx >= 0 and (not (is_up_move and valid_cats)):
                    try:
                        after_new_peak_low = float(df.loc[re_peak_idx:, 'low'].astype(float).min())
                        if after_new_peak_low > 0 and (((re_peak_val - after_new_peak_low) / re_peak_val) * 100.0) >= 15.0:
                            is_w_mode = True
                            w_ref_high = float(re_peak_val)
                            w_peak_idx = int(re_peak_idx)
                    except Exception:
                        pass

        # تشخیص شرایط دسته u (لانگ ریزشی یا لانگ رشدی)
        u_cat_id, u_ref_high, u_growth_pct, u_peak_idx = (None, 0.0, 0.0, -1)
        if U_CATEGORY_ENABLED and (not only_100plus) and (not get_u_tp_lock_state(trades, symbol, current_ts, df=df)):
            u_cat_id, u_ref_high, u_growth_pct, u_peak_idx = detect_u_mode(df, symbol=symbol)
            # شرط ۳: جلوگیری از ورود ارزهای پامپ‌شده (رشد 24 ساعته بالای 60% یا معامله در دسته‌های عادی 60%+ در 48 ساعت اخیر) به دسته u رشدی
            if u_cat_id == "u_rise":
                if growth > 60.0 or has_normal_60plus_trade_48h(trades, symbol, current_ts):
                    u_cat_id, u_ref_high, u_growth_pct, u_peak_idx = (None, 0.0, 0.0, -1)

        short_active_cats = []
        if not w_tp_locked and not in_pending_cascade:
            if is_w_mode:
                short_active_cats = ['w_drop']
            elif is_up_move:
                short_active_cats = list(valid_cats)

        active_cats = list(short_active_cats)
        if u_cat_id:
            active_cats.append(u_cat_id)

        if not active_cats:
            continue

        eff_low = float(low_24h)
        eff_high = float(w_ref_high if is_w_mode else high_24h)
        eff_growth = float(growth)
        active_growth = growth

        tp_blocked_cats = get_tp_blocked_categories(trades, symbol, current_ts, cur_high=high_24h)
        for cat_id in active_cats:
            cascade_src = None
            if only_100plus and not is_plus_100_cat(cat_id):
                continue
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

            if has_open_any:
                break

            cat_info = CATEGORIES[cat_id]
            if not cat_info.get('enabled', True):
                continue
            trade_type = cat_info.get('trade_type', 'short')

            cat_release_tag = release_tag
            cat_eff_high = eff_high
            cat_eff_growth = eff_growth
            rel_tags = parse_release_tags(cat_release_tag)
            is_fixed = cat_info.get('is_fixed', False)
            fast_exit_type = None
            if cat_id in U_CATS:
                u_hi = float(u_ref_high if u_ref_high > 0 else high_24h)
                u_drop_val = get_u_rise_entry_drop(u_growth_pct) if cat_id == 'u_rise' else cat_info['entry_drop']
                entry_price = round_price(u_hi * (1 - u_drop_val))
                tp_price = round_price(entry_price * (1 + cat_info['tp_rise']))
                stop_price = round_price(entry_price * (1 - cat_info['stop_drop']))
                neg_pct = drop_to_percent(u_drop_val)
                # شرط ۲: ورود فقط روی اولین ریزش از قله به سمت نقطه ورود (قبل از آن به استاپ یا پایین‌تر نرسیده باشد)
                try:
                    u_post_low = float(df.loc[u_peak_idx:, 'low'].astype(float).min()) if u_peak_idx >= 0 else float(low_24h)
                except Exception:
                    u_post_low = float(low_24h)
                should_enter = (
                    entry_price > 0
                    and current_close <= entry_price
                    and current_close > stop_price
                    and current_close < tp_price
                    and u_post_low > stop_price
                )
                cat_eff_high = u_hi
                cat_eff_growth = float(u_growth_pct)
                cat_release_tag = cat_id
                rel_tags = parse_release_tags(cat_id)
            elif is_w_mode and cat_id == 'w_drop':
                w_entry_drop = 0.15
                w_tp_drop = cat_info['tp_drop']
                w_stop_rise = cat_info['stop_rise']
                entry_price = round_price(cat_eff_high * (1 - w_entry_drop))
                tp_price = round_price(entry_price * (1 - w_tp_drop))
                stop_price = round_price(entry_price * (1 + w_stop_rise))
                neg_pct = 15
                # ورود فقط روی ریزش از قله به سمت پایین (قیمت کلوز <= نقطه ورود و قبل از آن به تی‌پی نرسیده باشد)
                try:
                    w_post_low = float(df.loc[w_peak_idx:, 'low'].astype(float).min()) if w_peak_idx >= 0 else float(low_24h)
                except Exception:
                    w_post_low = float(low_24h)
                fast_exit_type = None
                should_enter = (
                    entry_price > 0
                    and current_close <= entry_price
                    and current_close > tp_price
                    and w_post_low > tp_price
                )
                if (not should_enter) and entry_price > 0 and float(df['low'].iloc[-1]) <= entry_price:
                    _f_ent, _f_ex = check_recent_1m_entry_and_exit(symbol, entry_price, tp_price, stop_price, lookback_minutes=8, trade_type='short')
                    if _f_ent and _f_ex in ('tp', 'stop'):
                        should_enter = True
                        fast_exit_type = _f_ex
                cat_release_tag = 'w'
                rel_tags = {'w'}
            elif is_fixed:
                target_ratio = 1.0 + cat_info['fixed_growth_target']
                entry_price = round_price(low_24h * target_ratio)
                tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                should_enter = (current_close >= entry_price)
            else:
                entry_drop = 0.20 if (('z' in rel_tags or 'x' in rel_tags) and not is_plus_100_cat(cat_id)) else cat_info['entry_drop']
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
                            if cat_id != target_100_cat:
                                continue
                            if 'x' in rel_tags:
                                entry_price = round_price(high_24h * (1 - 0.20))
                                tp_price = round_price(entry_price * (1 - 0.255))
                                stop_price = round_price(entry_price * (1 + 0.20))
                                neg_pct = 20
                            elif 'y' in rel_tags:
                                entry_price = drop_price_25
                                tp_price = round_price(entry_price * (1 - 0.34))
                                stop_price = round_price(entry_price * (1 + 0.28))
                                neg_pct = 25
                            else:
                                entry_price = drop_price_25
                                tp_price = round_price(entry_price * (1 - 0.34))
                                stop_price = round_price(entry_price * (1 + 0.28))
                                neg_pct = 25
                            should_enter = (current_close <= entry_price and current_close > tp_price)
                            if (not should_enter) and entry_price > 0 and float(df['low'].iloc[-1]) <= entry_price:
                                _f_ent100, _f_ex100 = check_recent_1m_entry_and_exit(symbol, entry_price, tp_price, stop_price, lookback_minutes=8, trade_type='short')
                                if _f_ent100 and _f_ex100 in ('tp', 'stop'):
                                    should_enter = True
                                    fast_exit_type = _f_ex100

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
                                    last_tp_high = float(last_tp.get('high') or 0)
                                    made_new_peak = (last_tp_high > 0 and high_24h > last_tp_high * 1.0001)
                                    if tp_ts > 0 and (current_ts - tp_ts) > CASCADE_TIMEOUT_SECONDS:
                                        if not made_new_peak:
                                            should_enter = False
                                    else:
                                        _cn100, _sc100 = get_chain_info(trades, symbol, last_tp)
                                        _ns100 = _cn100 + 1
                                        _b100 = cascade_bump(_sc100, _ns100, last_tp.get('release_entry'))
                                        _c100 = get_chain_tp_cap(_sc100, last_tp.get('release_entry'))
                                        _rep100 = (_b100 <= 1.0001) and (_c100 is not None and _c100 >= 2 and _ns100 == _c100)
                                        entry_price = round_price(float(last_tp.get('entry') or last_tp['tp']) if _rep100 else (float(last_tp['tp']) * _b100))
                                        tp_price = round_price(entry_price * (1 - (0.255 if 'x' in rel_tags else 0.34)))
                                        stop_price = round_price(entry_price * (1 + (0.20 if 'x' in rel_tags else 0.28)))
                                        tp_ts_utc = (tp_ts - 12600) if tp_ts > 0 else 0
                                        if not price_touched_level_after(symbol, df, tp_ts_utc, entry_price):
                                            should_enter = False
                                        else:
                                            cascade_src = last_tp
                        else:
                            if 'x' in rel_tags:
                                sub_tp_drop = 0.255
                                sub_stop_rise = 0.20
                                sub_entry_drop = 0.20
                            elif 'y' in rel_tags:
                                sub_tp_drop = 0.34
                                sub_stop_rise = 0.28
                                sub_entry_drop = 0.25
                            elif equality_required and growth >= 100 and 'z' not in rel_tags:
                                sub_tp_drop = 0.34
                                sub_stop_rise = 0.28
                                sub_entry_drop = 0.25
                            else:
                                sub_tp_drop = cat_info['tp_drop']
                                sub_stop_rise = cat_info['stop_rise']
                                sub_entry_drop = cat_info['entry_drop']
                            if current_cat_idx <= drop_cat_idx:
                                continue

                            first_cascade_cat = cat_order[drop_cat_idx + 1]

                            prev_sub_trades = [
                                t for t in trades
                                if t.get('symbol', '').upper() == symbol.upper() and t.get('category_id') in cat_order and not is_plus_100_cat(t.get('category_id')) and (
                                    t.get('open_time') == today_str or t.get('close_time') == today_str or
                                    (current_ts - float(t.get('open_timestamp') or 0)) < (24 * 3600)
                                )
                            ]

                            chain_reset = (not prev_sub_trades) or (
                                str(prev_sub_trades[-1].get('status', '')).lower() == 'stop')
                            if (not chain_reset) and prev_sub_trades[-1].get('status') == 'tp':
                                _t_ts_chk = float(prev_sub_trades[-1].get('close_timestamp') or prev_sub_trades[-1].get('open_timestamp') or 0)
                                _t_hi_chk = float(prev_sub_trades[-1].get('high') or 0)
                                if _t_ts_chk > 0 and (current_ts - _t_ts_chk) > get_cascade_timeout(prev_sub_trades[-1].get('category_id')) and _t_hi_chk > 0 and high_24h > _t_hi_chk * 1.0001:
                                    chain_reset = True

                            if chain_reset:
                                if cat_id == '20_30':
                                    continue
                                if cat_id != first_cascade_cat:
                                    continue

                                cat_targets = {
                                    "90_100": 2.00, "80_90": 1.90, "70_80": 1.80, "60_70": 1.70,
                                    "50_60": 1.60, "40_50": 1.50, "30_40": 1.40, "20_30": 1.30
                                }
                                target_ratio = cat_targets.get(cat_id, 1.30)
                                entry_price = round_price(low_24h * target_ratio * (1 - sub_entry_drop))
                                tp_price = round_price(entry_price * (1 - sub_tp_drop))
                                stop_price = round_price(entry_price * (1 + sub_stop_rise))
                                neg_pct = drop_to_percent(sub_entry_drop)
                                should_enter = (current_close <= entry_price and current_close > tp_price)
                            else:
                                last_sub = prev_sub_trades[-1]
                                if last_sub.get('status') == 'tp':
                                    if chain_cap_reached(trades, symbol, last_sub):
                                        continue
                                    _last_tp_ts = float(last_sub.get('close_timestamp') or last_sub.get('open_timestamp') or 0)
                                    if _last_tp_ts > 0 and (current_ts - _last_tp_ts) > get_cascade_timeout(last_sub.get('category_id')):
                                        continue
                                    cascade_src = last_sub
                                    last_cat = last_sub.get('category_id')
                                    if is_plus_100_cat(last_cat):
                                        if cat_id != get_category_for_growth(growth):
                                            continue
                                    else:
                                        if cat_id != last_cat:
                                            continue
                                    _cn2, _start_cat = get_chain_info(trades, symbol, last_sub)
                                    _next_step2 = _cn2 + 1
                                    _bump2 = cascade_bump(_start_cat, _next_step2, last_sub.get('release_entry'))
                                    _cap2 = get_chain_tp_cap(_start_cat, last_sub.get('release_entry'))
                                    _is_rep2 = (
                                        (_bump2 <= 1.0001)
                                        and (
                                            (_cap2 is not None and _cap2 >= 2 and _next_step2 == _cap2)
                                            or (_start_cat == '90_100' and _next_step2 == 2)
                                        )
                                    )
                                    if _is_rep2:
                                        entry_price = round_price(float(last_sub.get('entry') or last_sub['tp']))
                                    else:
                                        entry_price = round_price(float(last_sub['tp']) * _bump2)
                                    tp_price = round_price(entry_price * (1 - sub_tp_drop))
                                    stop_price = round_price(entry_price * (1 + sub_stop_rise))
                                    neg_pct = drop_to_percent(sub_entry_drop)
                                    if _bump2 <= 1.0001 and (not _is_rep2):
                                        should_enter = (tp_price < current_close < stop_price)
                                    else:
                                        _reached2 = (current_close >= entry_price) or price_touched_level_after(symbol, df, _last_tp_ts - 12600, entry_price)
                                        should_enter = (_reached2 and tp_price < current_close < stop_price)
                                else:
                                    continue
                    else:
                        current_cat_idx = cat_order.index(cat_id) if cat_id in cat_order else 999
                        prev_sub_trades = [
                            t for t in trades
                            if t.get('symbol', '').upper() == symbol.upper() and t.get('category_id') in cat_order and (
                                t.get('open_time') == today_str or t.get('close_time') == today_str or
                                (current_ts - float(t.get('open_timestamp') or 0)) < (24 * 3600)
                            )
                        ]

                        chain_reset = (not prev_sub_trades) or (
                            str(prev_sub_trades[-1].get('status', '')).lower() == 'stop')
                        if (not chain_reset) and prev_sub_trades[-1].get('status') == 'tp':
                            _t_ts_chk = float(prev_sub_trades[-1].get('close_timestamp') or prev_sub_trades[-1].get('open_timestamp') or 0)
                            _t_hi_chk = float(prev_sub_trades[-1].get('high') or 0)
                            _last_was_v = is_v_cat(prev_sub_trades[-1].get('category_id'))
                            if _last_was_v and _t_hi_chk > 0 and high_24h > _t_hi_chk * 1.0001:
                                chain_reset = True
                            elif _t_ts_chk > 0 and (current_ts - _t_ts_chk) > get_cascade_timeout(prev_sub_trades[-1].get('category_id')) and _t_hi_chk > 0 and high_24h > _t_hi_chk * 1.0001:
                                chain_reset = True

                        if chain_reset:
                            if cat_id == '20_30':
                                continue
                            if cat_id != valid_cats[0]:
                                continue
                            entry_price = round_price(high_24h * (1 - entry_drop))
                            tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                            stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                            neg_pct = drop_to_percent(entry_drop)
                            should_enter = (current_close <= entry_price and current_close > tp_price)
                            if should_enter and is_v_cat(cat_id):
                                try:
                                    _vh_idx = int(df['high'].astype(float).idxmax())
                                    _v_post_low = float(df.loc[_vh_idx:, 'low'].astype(float).min())
                                    if _v_post_low <= tp_price:
                                        should_enter = False
                                except Exception:
                                    pass
                            if (not should_enter) and entry_price > 0 and float(df['low'].iloc[-1]) <= entry_price:
                                _f_ent, _f_ex = check_recent_1m_entry_and_exit(symbol, entry_price, tp_price, stop_price, lookback_minutes=8, trade_type='short')
                                if _f_ent and _f_ex in ('tp', 'stop'):
                                    should_enter = True
                                    fast_exit_type = _f_ex
                        else:
                            last_sub = prev_sub_trades[-1]
                            if last_sub.get('status') == 'tp':
                                if chain_cap_reached(trades, symbol, last_sub):
                                    continue
                                _last_tp_ts = float(last_sub.get('close_timestamp') or last_sub.get('open_timestamp') or 0)
                                if _last_tp_ts > 0 and (current_ts - _last_tp_ts) > get_cascade_timeout(last_sub.get('category_id')):
                                    continue
                                cascade_src = last_sub
                                last_cat = last_sub.get('category_id')
                                if is_plus_100_cat(last_cat):
                                    if cat_id != get_category_for_growth(growth):
                                        continue
                                else:
                                    if cat_id != last_cat:
                                        continue
                                _cn2, _start_cat = get_chain_info(trades, symbol, last_sub)
                                _next_step2 = _cn2 + 1
                                _bump2 = cascade_bump(_start_cat, _next_step2, last_sub.get('release_entry'))
                                _cap2 = get_chain_tp_cap(_start_cat, last_sub.get('release_entry'))
                                _is_rep2 = (
                                    (_bump2 <= 1.0001)
                                    and (
                                        (_cap2 is not None and _cap2 >= 2 and _next_step2 == _cap2)
                                        or (_start_cat == '90_100' and _next_step2 == 2)
                                    )
                                )
                                if _is_rep2:
                                    entry_price = round_price(float(last_sub.get('entry') or last_sub['tp']))
                                else:
                                    entry_price = round_price(float(last_sub['tp']) * _bump2)
                                tp_price = round_price(entry_price * (1 - cat_info['tp_drop']))
                                stop_price = round_price(entry_price * (1 + cat_info['stop_rise']))
                                neg_pct = drop_to_percent(cat_info['entry_drop'])
                                if _bump2 <= 1.0001 and (not _is_rep2):
                                    should_enter = (tp_price < current_close < stop_price)
                                else:
                                    _reached2 = (current_close >= entry_price) or price_touched_level_after(symbol, df, _last_tp_ts - 12600, entry_price)
                                    should_enter = (_reached2 and tp_price < current_close < stop_price)
                            else:
                                continue
                else:
                    entry_price = round_price(high_24h * (1 - entry_drop))
                    tp_price = round_price(entry_price * (1 + cat_info['tp_rise']))
                    stop_price = round_price(entry_price * (1 - cat_info['stop_drop']))
                    neg_pct = round(cat_info['entry_drop'] * 100, 1) if (cat_info['entry_drop'] * 100) % 1 != 0 else int(cat_info['entry_drop'] * 100)
                    should_enter = (current_close >= entry_price and current_close < tp_price)

            # بررسی کراس واقعی نقطه ورود در کندل‌های ۱ دقیقه‌ای ۵–۶ دقیقه اخیر برای دسته‌های بعد از استاپ (y, z, x)
            if should_enter and entry_price > 0 and equality_required and not (is_w_mode and cat_id == 'w_drop') and cat_id not in U_CATS:
                if not crossed_entry_in_recent_1m(symbol, entry_price, current_close=current_close, lookback_minutes=8):
                    should_enter = False

            if should_enter:
                if cascade_src and chain_cap_reached(trades, symbol, cascade_src):
                    should_enter = False
                    continue

                if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
                    handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)

                eff_rel_tags = rel_tags | (parse_release_tags(cascade_src.get('release_entry')) if cascade_src else set())
                if 'w' in eff_rel_tags or 'u' in eff_rel_tags or cat_id in U_CATS:
                    entry_leverage = cat_info.get('leverage', 6)
                elif 'x' in eff_rel_tags:
                    entry_leverage = 4
                elif 'y' in eff_rel_tags or is_plus_100_cat(cat_id):
                    entry_leverage = 3
                else:
                    entry_leverage = cat_info.get('leverage', 4)

                cap_size = None
                if CAPITAL_MANAGEMENT_ENABLED:
                    cap_ok, cap_reason, cap_size = capital_check(
                        symbol, entry_price, trades, leverage=entry_leverage, app_data=app_data)
                    if not cap_ok:
                        continue

                new_trade = {
                    'symbol': symbol,
                    'category_id': cat_id,
                    'growth': (cascade_src.get('growth', cat_eff_growth) if cascade_src else cat_eff_growth),
                    'low': (cascade_src.get('low', eff_low) if cascade_src else eff_low),
                    'high': (cascade_src.get('high', cat_eff_high) if cascade_src else cat_eff_high),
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

                rel_tag = cat_release_tag or (cascade_src.get('release_entry') if cascade_src else '')
                if rel_tag:
                    new_trade['release_entry'] = rel_tag

                if is_w_cat(cat_id, rel_tag):
                    new_trade['w_info'] = compute_w_context(symbol, df, w_peak_idx, current_utc_ts=time.time())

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
                release_flag = get_display_tag(cat_id, new_trade.get('release_entry'))

                trade_growth = new_trade['growth']
                trade_low = new_trade['low']
                trade_high = new_trade['high']
                msg_main = generate_entry_message(
                    trade_type, symbol, entry_level_cat_name(entry_price, trade_low, cat_id), trade_growth, neg_pct, trade_low, trade_high,
                    entry_price, tp_price, stop_price, vol_str, current_date_str,
                    coin_num=coin_num, daily_count=global_entry_count, release_flag=release_flag,
                    w_info=new_trade.get('w_info')
                )

                msg_cat = generate_entry_message(
                    trade_type, symbol, entry_level_cat_name(entry_price, trade_low, cat_id), trade_growth, neg_pct, trade_low, trade_high,
                    entry_price, tp_price, stop_price, vol_str, current_date_str,
                    coin_num=coin_num, daily_count=global_entry_count, release_flag=release_flag,
                    w_info=new_trade.get('w_info')
                )

                bot_token = SELL_BOT_TOKEN if (trade_type == 'short' or cat_id in U_CATS) else (BUY_BOT_TOKEN or SELL_BOT_TOKEN)

                save_data(app_data)
                send_telegram_message(bot_token, [PERSONAL_ID, cat_info['entry_channel']], msg_main)
                if cat_info.get('report_channel') and cat_info['report_channel'] != cat_info['entry_channel']:
                    send_telegram_message(bot_token, [cat_info['report_channel']], msg_cat)

                if fast_exit_type in ('tp', 'stop') and trade_type == 'short':
                    _f_close_p = tp_price if fast_exit_type == 'tp' else stop_price
                    new_trade['status'] = fast_exit_type
                    new_trade['close_time'] = today_str
                    new_trade['close_timestamp'] = int(current_ts)
                    new_trade['close_date_str'] = current_date_str
                    new_trade['close_price'] = _f_close_p
                    if fast_exit_type == 'tp':
                        new_trade['tp_high'] = max(float(trade_high or 0), float(high_24h or 0))
                    else:
                        new_trade['stop_high'] = max(float(trade_high or 0), float(high_24h or 0), float(stop_price or 0))
                        pending_cascades.pop(symbol.upper(), None)
                    new_trade['duration_str'] = 'کمتر از ۵ دقیقه'
                    if is_v_cat(cat_id) or is_w_cat(cat_id, new_trade.get('release_entry')):
                        new_trade['pnl'] = get_closed_trade_pnl_rounded(cat_id, fast_exit_type, new_trade.get('release_entry'))
                    else:
                        new_trade['pnl'] = calculate_short_pnl(entry_price, _f_close_p, leverage=entry_leverage)

                    _tc_fast = [
                        t for t in trades
                        if str(t.get('close_time') or '').replace(' ', '/') == today_str.replace(' ', '/')
                        and t.get('status') in ['tp', 'stop']
                    ]
                    _f_exit_cnt = f"{len(_tc_fast)}"
                    _f_tp_c = len([t for t in _tc_fast if t.get('status') == 'tp'])
                    _f_st_c = len([t for t in _tc_fast if t.get('status') == 'stop'])
                    _f_net_pnl = sum(get_closed_trade_pnl_rounded(t.get('category_id'), t.get('status'), t.get('release_entry')) for t in _tc_fast)

                    _f_exit_msg = generate_exit_message(
                        fast_exit_type, symbol, entry_level_cat_name(entry_price, trade_low, cat_id), trade_growth, neg_pct,
                        trade_low, trade_high, entry_price, tp_price, stop_price,
                        vol_str, current_date_str, current_date_str, 'کمتر از ۵ دقیقه', _f_exit_cnt, trade_type, coin_num,
                        release_flag, daily_tp_count=_f_tp_c, daily_stop_count=_f_st_c, daily_net_pnl=_f_net_pnl,
                        w_info=new_trade.get('w_info')
                    )
                    save_data(app_data)
                    send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], _f_exit_msg)
                    if cat_info.get('report_channel') and cat_info['report_channel'] != CHANNEL_EXIT_MAIN:
                        send_telegram_message(get_exit_token(), [cat_info['report_channel']], _f_exit_msg)

                    # بررسی پله دوم در همان بازه ۵ دقیقه‌ای (فقط اگر پله اول TP خورده باشد و دسته بیش از ۱ تی‌پی داشته باشد)
                    if fast_exit_type == 'tp' and not chain_cap_reached(trades, symbol, new_trade) and cat_id in CAT_ORDER and not is_w_cat(cat_id, new_trade.get('release_entry')):
                        _fn2, _fcat2 = get_chain_info(trades, symbol, new_trade)
                        _fstep2 = _fn2 + 1
                        _fbump2 = cascade_bump(_fcat2, _fstep2, new_trade.get('release_entry'))
                        _fcap2 = get_chain_tp_cap(_fcat2, new_trade.get('release_entry'))
                        _frep2 = (_fbump2 <= 1.0001) and ((_fcap2 is not None and _fcap2 >= 2 and _fstep2 == _fcap2) or (_fcat2 == '90_100' and _fstep2 == 2))
                        _f_ent2 = round_price(entry_price if _frep2 else (tp_price * _fbump2))
                        _f_tp2 = round_price(_f_ent2 * (1 - cat_info['tp_drop']))
                        _f_st2 = round_price(_f_ent2 * (1 + cat_info['stop_rise']))
                        _f2_ent_ok, _f2_ex_type = check_recent_1m_entry_and_exit(symbol, _f_ent2, _f_tp2, _f_st2, lookback_minutes=8, trade_type='short')
                        if _f2_ent_ok and _f2_ex_type in ('tp', 'stop'):
                            _f2_close_p = _f_tp2 if _f2_ex_type == 'tp' else _f_st2
                            _t2 = {
                                'symbol': symbol, 'category_id': cat_id, 'growth': trade_growth,
                                'low': trade_low, 'high': trade_high, 'leg': 'tp',
                                'entry': _f_ent2, 'tp': _f_tp2, 'stop': _f_st2, 'neg_pct': neg_pct,
                                'status': _f2_ex_type, 'open_time': today_str, 'open_timestamp': int(current_ts),
                                'open_date_str': current_date_str, 'close_time': today_str,
                                'close_timestamp': int(current_ts), 'close_date_str': current_date_str,
                                'close_price': _f2_close_p,
                                'duration_str': 'کمتر از ۵ دقیقه', 'leverage': entry_leverage,
                                'pnl': get_closed_trade_pnl_rounded(cat_id, _f2_ex_type, new_trade.get('release_entry')) if is_v_cat(cat_id) else calculate_short_pnl(_f_ent2, _f2_close_p, leverage=entry_leverage),
                            }
                            if _f2_ex_type == 'tp':
                                _t2['tp_high'] = max(float(trade_high or 0), float(high_24h or 0))
                            else:
                                _t2['stop_high'] = max(float(trade_high or 0), float(high_24h or 0), float(_f_st2 or 0))
                                pending_cascades.pop(symbol.upper(), None)
                            if new_trade.get('release_entry'):
                                _t2['release_entry'] = new_trade['release_entry']
                            trades.append(_t2)
                            _f_g2 = global_entry_count + 1
                            _f_c2 = cat_entry_count + 1
                            _t2['global_entry_num'] = _f_g2
                            _t2['cat_entry_num'] = _f_c2
                            _f_cn2 = get_coin_day_number(trades, _t2, today_str)
                            _t2['coin_trade_num'] = _f_cn2
                            _f_m2 = generate_entry_message(
                                'short', symbol, entry_level_cat_name(_f_ent2, trade_low, cat_id), trade_growth, neg_pct,
                                trade_low, trade_high, _f_ent2, _f_tp2, _f_st2, vol_str, current_date_str,
                                coin_num=_f_cn2, daily_count=_f_g2, release_flag=release_flag
                            )
                            send_telegram_message(SELL_BOT_TOKEN, [PERSONAL_ID, cat_info['entry_channel']], _f_m2)
                            if cat_info.get('report_channel') and cat_info['report_channel'] != cat_info['entry_channel']:
                                send_telegram_message(SELL_BOT_TOKEN, [cat_info['report_channel']], _f_m2)

                            _tc_fast2 = [
                                t for t in trades
                                if str(t.get('close_time') or '').replace(' ', '/') == today_str.replace(' ', '/')
                                and t.get('status') in ['tp', 'stop']
                            ]
                            _f_ex2 = generate_exit_message(
                                _f2_ex_type, symbol, entry_level_cat_name(_f_ent2, trade_low, cat_id), trade_growth, neg_pct,
                                trade_low, trade_high, _f_ent2, _f_tp2, _f_st2,
                                vol_str, current_date_str, current_date_str, 'کمتر از ۵ دقیقه', f"{len(_tc_fast2)}", 'short', _f_cn2,
                                release_flag,
                                daily_tp_count=len([t for t in _tc_fast2 if t.get('status') == 'tp']),
                                daily_stop_count=len([t for t in _tc_fast2 if t.get('status') == 'stop']),
                                daily_net_pnl=sum(get_closed_trade_pnl_rounded(t.get('category_id'), t.get('status'), t.get('release_entry')) for t in _tc_fast2)
                            )
                            save_data(app_data)
                            send_telegram_message(get_exit_token(), [PERSONAL_ID, CHANNEL_EXIT_MAIN], _f_ex2)
                            if cat_info.get('report_channel') and cat_info['report_channel'] != CHANNEL_EXIT_MAIN:
                                send_telegram_message(get_exit_token(), [cat_info['report_channel']], _f_ex2)

                has_open_any = True
                break

    if CRITICAL_CLOSE_ENABLED and count_open_trades(trades) >= CRITICAL_OPEN_LIMIT:
        handle_critical_open_trades(trades, market_overview, current_ts, pending_cascades=pending_cascades)

    app_data['trades'] = trades
    return app_data

def shamsi_days_back(date_str, n):
    try:
        y, m, d = [int(x) for x in date_str.split('/')]
        return (jdatetime.date(y, m, d) - timedelta(days=n)).strftime('%Y/%m/%d')
    except Exception:
        return ''

def pnl_word(value):
    iv = int(round(float(value or 0)))
    if iv > 0:
        return f"سود +{iv} %"
    if iv < 0:
        return f"ضرر {iv} %"
    return "0 %"

SHORT_CAT_NAMES = {
    "20_30": "20 ٪",
    "30_40": "30 ٪",
    "40_50": "40 ٪",
    "50_60": "50 ٪",
    "60_70": "60 ٪",
    "70_80": "70 ٪",
    "80_90": "80 ٪",
    "90_100": "90 ٪",
    "100_200": "100 ٪",
    "200_300": "200 ٪",
    "300_400": "300 ٪",
    "400_500": "400 ٪",
    "500_600": "500 ٪",
    "600_700": "600 ٪",
    "700_800": "700 ٪",
    "800_900": "800 ٪",
    "900_1000": "900 ٪",
    "1000_plus": "1000+ ٪",
    "w_drop": "w -15 ٪",
    "u_drop": "u ریزشی -25 ٪",
    "u_rise": "u رشدی 1 تا 60 ٪",
}

def cat_display_name(cat_id):
    if cat_id in SHORT_CAT_NAMES:
        return SHORT_CAT_NAMES[cat_id]
    c_name = CATEGORIES[cat_id]['name_fa'].replace('+', '').replace('الی', ' ').strip()
    c_name = " ".join(c_name.split()).replace('%', '٪')
    if '٪' not in c_name:
        c_name = f"{c_name} ٪"
    return c_name

def get_trade_funding_margin_cost(symbol, open_ts_iran, close_ts_iran, leverage=4, trade_type='short'):
    """دریافت تاریخچه واقعی فاندینگ ریت از API فیوچرز توبیت بین زمان باز شدن تا بسته شدن معامله
    و محاسبه درصد هزینه فاندینگ نسبت به مارجین (عدد مثبت = ضرر فاندینگ، منفی = سود فاندینگ)."""
    try:
        toobit_sym = to_toobit_symbol(symbol)
        if not toobit_sym or not toobit_sym.endswith('-SWAP-USDT'):
            return 0.0
        open_utc = float(open_ts_iran or 0) - 12600.0
        close_utc = float(close_ts_iran or 0) - 12600.0
        if open_utc <= 0 or close_utc <= open_utc:
            return 0.0
        url = f"{FUNDING_HISTORY_URL}?symbol={toobit_sym}&limit=100"
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=12).json()
        items = res if isinstance(res, list) else (res.get('data', []) if isinstance(res, dict) else [])
        if not isinstance(items, list) or not items:
            return 0.0
        total_cost_rate = 0.0
        for item in items:
            if not isinstance(item, dict):
                continue
            t_raw = item.get('settleTime') or item.get('fundingTime') or item.get('time') or 0
            r_raw = item.get('rate') if item.get('rate') is not None else item.get('fundingRate')
            if r_raw is None:
                continue
            ts = float(t_raw)
            if ts > 1e11:
                ts /= 1000.0
            if open_utc <= ts <= close_utc:
                rate = float(r_raw)
                # در پوزیشن شورت، فاندینگ منفی به ضرر ماست (-rate > 0) و فاندینگ مثبت به نفع ماست
                total_cost_rate += (-rate if trade_type == 'short' else rate)
        return round(total_cost_rate * float(leverage or 4) * 100.0, 4)
    except Exception:
        return 0.0

def is_funding_stopped_trade(trade, cat_info):
    """تشخیص اینکه آیا معامله بسته‌شده به دلیل هزینه فاندینگ صرافی به لیکویید/استاپ فاندینگی رسیده است یا خیر."""
    try:
        if trade.get('funding_stopped'):
            return True
        status = str(trade.get('status') or '').lower()
        if status not in ('tp', 'stop'):
            return False
        lev = float(trade.get('leverage') or cat_info.get('leverage', 4))
        trade_type = cat_info.get('trade_type', 'short')
        cost_pct = get_trade_funding_margin_cost(
            trade.get('symbol', ''),
            trade.get('open_timestamp'),
            trade.get('close_timestamp'),
            leverage=lev,
            trade_type=trade_type,
        )
        if cost_pct <= 0:
            return False
        if cost_pct >= 100.0:
            return True
        if status == 'stop':
            entry = float(trade.get('entry') or 0)
            exit_p = float(trade.get('close_price') or trade.get('stop') or 0)
            if entry > 0 and exit_p > 0:
                if trade_type == 'short':
                    price_loss_pct = max(0.0, ((exit_p - entry) / entry) * 100.0 * lev)
                else:
                    price_loss_pct = max(0.0, ((entry - exit_p) / entry) * 100.0 * lev)
                # با احتساب حدود ۳٪ کارمزد و مارجین نگهداری صرافی، اگر جمع ضرر قیمت و فاندینگ به ۹۷٪ برسد لیکویید/استاپ فاندینگی است
                if (price_loss_pct + cost_pct) >= 97.0:
                    return True
        return False
    except Exception:
        return False

def is_funding_stopped_open_trade(trade, cat_info, current_close, current_ts):
    """تشخیص اینکه آیا معامله‌ای که هنوز در خروجی بسته نشده (OPEN)، در فاندینگ امروز یا روزهای قبل به استاپ/لیکویید فاندینگی رسیده است یا خیر."""
    try:
        if trade.get('funding_stopped'):
            return True
        if str(trade.get('status') or '').upper() != 'OPEN':
            return False
        lev = float(trade.get('leverage') or cat_info.get('leverage', 4))
        trade_type = cat_info.get('trade_type', 'short')
        cost_pct = get_trade_funding_margin_cost(
            trade.get('symbol', ''),
            trade.get('open_timestamp'),
            current_ts,
            leverage=lev,
            trade_type=trade_type,
        )
        if cost_pct <= 0:
            return False
        if cost_pct >= 100.0:
            return True
        entry = float(trade.get('entry') or 0)
        cur_p = float(current_close or 0)
        if entry > 0 and cur_p > 0:
            if trade_type == 'short':
                price_loss_pct = max(0.0, ((cur_p - entry) / entry) * 100.0 * lev)
            else:
                price_loss_pct = max(0.0, ((entry - cur_p) / entry) * 100.0 * lev)
            if (price_loss_pct + cost_pct) >= 97.0:
                return True
        return False
    except Exception:
        return False

GROUP_ORDER = ("normal", "w", "v")
GROUP_LABELS = {
    "normal": "دسته عادی",
    "w": "دسته w",
    "v": "دسته v",
}

GROWTH_CAT_ORDER = [
    "1000_plus", "900_1000", "800_900", "700_800", "600_700", "500_600",
    "400_500", "300_400", "200_300", "100_200",
    "90_100", "80_90", "70_80", "60_70", "50_60", "40_50", "30_40", "20_30",
    "w_drop",
]

def get_trade_group(cat_id, release_flag=None):
    """دسته‌بندی هر معامله در یکی از ۴ گروه اصلی گزارش:
    - u: دسته u (ریزشی و رشدی)
    - w: دسته w (ریزش -15٪)
    - normal: دسته‌های عادی 60 تا 1000+ و همچنین دسته‌های y، x و z
    - v: دسته‌های 30، 40 و 50 درصد"""
    if is_u_cat(cat_id, release_flag):
        return "u"
    if is_w_cat(cat_id, release_flag):
        return "w"
    tags = parse_release_tags(release_flag)
    if tags & {'y', 'x', 'z'}:
        return "normal"
    if is_v_cat(cat_id):
        return "v"
    return "normal"

def new_group_stats():
    return {
        g: {
            'tp': 0,
            'stop': 0,
            'opening': 0,
            'opening_period': 0,
            'opening_past': 0,
            'closed_pnl': 0.0,
            'open_pnl': 0.0,
            'open_pnl_period': 0.0,
            'open_pnl_past': 0.0,
            'oldest_open_date': None,
            'oldest_open_ts': 0,
        }
        for g in GROUP_ORDER
    }

def build_counts_totals(cat_stats, week=False, month=False, critical_count=0, critical_pnl=0.0, funding_stop_in_report=None, funding_stop_outside_report=None):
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
    sum_closed_pnl = sum(s.get('closed_pnl', (s['tp'] - s['stop']) * 100.0) for s in cat_stats.values())
    if month:
        out += f"محاسبات معاملات این ماه {pnl_word(sum_closed_pnl)}\n"
    elif week:
        out += f"محاسبات معاملات این هفته {pnl_word(sum_closed_pnl)}\n"
    out += f"تعداد تمامی معاملات{label} {total_all}\n"
    out += f"tp {sum_tp}\n"
    out += f"stop {sum_stop}\n"
    out += f"open {sum_open} {pnl_word(sum_open_pnl)}\n"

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
                    elapsed_days = int((get_iran_ts() - oldest_ts) / 86400)
                    if elapsed_days < 0:
                        elapsed_days = 0
                    past_line += f" مدت {elapsed_days} روز"

            out += past_line + "\n"

        f_in = list(funding_stop_in_report or [])
        f_out = list(funding_stop_outside_report or [])
        total_f = len(f_in) + len(f_out)
        if total_f > 0:
            in_syms = f"   {' '.join(f_in)}" if f_in else ""
            out_syms = f" {' '.join(f_out)}" if f_out else ""
            out += f"تعداد معاملات فاندینگ  stop شده  {total_f} تعداد معاملات بسته شده در گزارشات {len(f_in)}{in_syms}   تعداد معاملات بسته شده خارج  از  گزارشات  {len(f_out)}{out_syms}\n"

        if critical_count > 0:
            crit_pnl_int = int(round(float(critical_pnl or 0)))
            out += f"تعداد معاملات بحرانی {critical_count} میزان  سود {crit_pnl_int} ٪\n"

    return out

def build_counts_categories(cat_stats, week=False, month=False):
    is_period = week or month

    def open_count(st):
        return st['opening'] if is_period else st.get('opening_today', st['opening'])

    order_map = {cid: idx for idx, cid in enumerate(GROWTH_CAT_ORDER)}
    ranked = [(cid, st) for cid, st in cat_stats.items()
              if cid not in U_CATS and (st['tp'] + st['stop'] + open_count(st)) > 0]
    ranked.sort(key=lambda x: order_map.get(x[0], 999))

    out = ''
    for cat_id, st in ranked:
        line = f"دسته بندی {cat_display_name(cat_id)} tp {st['tp']} stop {st['stop']} open {open_count(st)}"
        line += f" {pnl_word(st.get('closed_pnl', (st['tp'] - st['stop']) * 100.0))}"
        out += line + "\n"

    return out

def build_counts_block(cat_stats, week=False, month=False):
    return build_counts_totals(cat_stats, week=week, month=month) + build_counts_categories(cat_stats, week=week, month=month)

def build_grouped_summary_report(
    group_stats,
    cat_stats,
    period='day',
    date_str='',
    critical_count=0,
    critical_pnl=0.0,
    funding_stop_in_report=None,
    funding_stop_outside_report=None,
):
    """ساخت گزارش جمع‌بندی خروجی (روزانه، هفتگی، ماهانه و کانال خروج) بر اساس ۴ گروه اصلی:
    دسته عادی (60 تا 1000+ و y/x/z)، دسته w، دسته u و دسته v + تفکیک دسته‌ها از بیشترین به کمترین درصد رشد."""
    is_period = period in ('week', 'month')

    def g_open_cnt(st):
        return st.get('opening_period', st['opening'])

    def g_open_pnl(st):
        return st.get('open_pnl_period', st['open_pnl'])

    total_all = sum(st['tp'] + st['stop'] + g_open_cnt(st) for st in group_stats.values())
    total_past = sum(st.get('opening_past', 0) for st in group_stats.values())
    if total_all <= 0 and total_past <= 0 and not (not is_period and critical_count > 0):
        return ''

    total_closed_pnl = sum(st['closed_pnl'] for st in group_stats.values())
    if period == 'month':
        header_period = 'این ماه'
        count_label = ' ماه'
    elif period == 'week':
        header_period = 'این هفته'
        count_label = ' هفته'
    else:
        header_period = 'امروز'
        count_label = ''

    out = f"محاسبات تمامی معاملات {header_period} {pnl_word(total_closed_pnl)}\n"

    # رتبه‌بندی سوددهی ۴ گروه اصلی از بیشترین سود به کمترین سود
    ranked_groups = [
        (g, st) for g, st in group_stats.items()
        if (st['tp'] + st['stop']) > 0 or st['closed_pnl'] != 0
    ]
    if not ranked_groups:
        ranked_groups = [
            (g, st) for g, st in group_stats.items()
            if (g_open_cnt(st) + st.get('opening_past', 0)) > 0
        ]
    if ranked_groups:
        ranked_groups.sort(key=lambda x: (-x[1]['closed_pnl'], GROUP_ORDER.index(x[0])))
        rank_parts = [f"{GROUP_LABELS[g]} {pnl_word(st['closed_pnl'])}" for g, st in ranked_groups]
        out += "بیشترین سوددهی " + " ".join(rank_parts) + "\n"

    out += f"تعداد تمامی معاملات{count_label} {total_all}\n"

    # خط خلاصه هر یک از ۴ گروه (عادی، w، u، v)
    active_group_lines = []
    for g in GROUP_ORDER:
        st = group_stats[g]
        g_open = g_open_cnt(st)
        g_total = st['tp'] + st['stop'] + g_open
        g_past = st.get('opening_past', 0)
        if g_total <= 0 and g_past <= 0:
            continue
        active_group_lines.append((g, st, g_total, g_open, g_past))

    active_group_lines.sort(key=lambda x: (-x[2], GROUP_ORDER.index(x[0])))
    now_iran_ts = get_iran_ts()
    for g, st, g_total, g_open, g_past in active_group_lines:
        line = f"تعداد معاملات {GROUP_LABELS[g]} {g_total} tp {st['tp']} stop {st['stop']} open {g_open}"
        if g_open > 0:
            line += f" {pnl_word(g_open_pnl(st))}"
        if g_past > 0:
            line += f" opening روزهای گذشته : {g_past} {pnl_word(st.get('open_pnl_past', 0.0))}"
            if st.get('oldest_open_date'):
                line += f" قدیمی ترین {st['oldest_open_date'].replace('/', ' ')}"
            oldest_ts = st.get('oldest_open_ts') or 0
            if oldest_ts:
                elapsed_days = max(0, int((now_iran_ts - oldest_ts) / 86400))
                line += f" مدت {elapsed_days} روز"
        out += line + "\n"

    if not is_period:
        f_in = list(funding_stop_in_report or [])
        f_out = list(funding_stop_outside_report or [])
        total_f = len(f_in) + len(f_out)
        if total_f > 0:
            in_syms = f"   {' '.join(f_in)}" if f_in else ""
            out_syms = f" {' '.join(f_out)}" if f_out else ""
            out += f"تعداد معاملات فاندینگ  stop شده  {total_f} تعداد معاملات بسته شده در گزارشات {len(f_in)}{in_syms}   تعداد معاملات بسته شده خارج  از  گزارشات  {len(f_out)}{out_syms}\n"

        if critical_count > 0:
            crit_pnl_int = int(round(float(critical_pnl or 0)))
            out += f"تعداد معاملات بحرانی {critical_count} میزان  سود {crit_pnl_int} ٪\n"

    # بند 5: میزان رشد دسته‌بندی‌ها از بیشترین درصد رشد به کمترین درصد رشد
    cats_block = build_counts_categories(cat_stats, week=(period == 'week'), month=(period == 'month'))
    if cats_block:
        out += cats_block

    if date_str:
        out += f"تاریخ {date_str}"
    return out

TOP_GROWTH_MIN_PCT = 30.0

def _eval_top_growth_symbol(args):
    sym, ticker, min_growth = args
    try:
        df = get_candles(sym, resolution=60, num_candles=24)
        if df is None or len(df) < 2:
            return None
        if not is_bottom_to_top_move(df):
            return None
        low_24h = float(df['low'].min())
        high_24h = float(df['high'].max())
        if low_24h <= 0:
            return None
        growth_pct = ((high_24h - low_24h) / low_24h) * 100.0
        if growth_pct < float(min_growth):
            return None
        open_p = float(ticker.get('openPrice') or 0)
        last_p = float(ticker.get('lastPrice') or 0)
        if open_p > 0 and last_p > 0:
            board_pct = ((last_p - open_p) / open_p) * 100.0
        else:
            board_pct = float(ticker.get('riseFallRate') or 0.0) * 100.0
        return (sym, growth_pct, board_pct)
    except Exception:
        return None

def build_top_growth_report(market_overview=None, min_growth=TOP_GROWTH_MIN_PCT):
    """ساخت پیام بیشترین رشد ۲۴ ساعته بازار (مشابه ربات حال بازار) برای ارسال در ساعت ۱۲ شب به کانال خروج."""
    overview = market_overview or _MARKET_CTX.get('overview') or get_market_overview()
    if not overview:
        return ""
    pre_thresh = max(15.0, float(min_growth) - 5.0)
    candidates = []
    for sym, ticker in overview.items():
        try:
            t_high = float(ticker.get('high24Price') or 0)
            t_low = float(ticker.get('lower24Price') or 0)
            if t_low > 0 and (((t_high - t_low) / t_low) * 100.0) >= pre_thresh:
                candidates.append((sym, ticker, min_growth))
        except Exception:
            continue

    results = []
    if candidates:
        try:
            with ThreadPoolExecutor(max_workers=10) as ex:
                for res in ex.map(_eval_top_growth_symbol, candidates):
                    if res is not None:
                        results.append(res)
        except Exception:
            for item in candidates:
                res = _eval_top_growth_symbol(item)
                if res is not None:
                    results.append(res)

    results.sort(key=lambda x: x[1], reverse=True)
    total_count = len(results)
    header = f"بیشترین رشد: تعداد خروجی {total_count}"
    if total_count == 0:
        return header

    parts = []
    for idx, (sym, g_pct, b_pct) in enumerate(results, 1):
        name = clean_symbol(sym).lower()
        g_int = int(round(g_pct))
        b_int = int(round(b_pct))
        b_str = f"+{b_int} %" if b_int > 0 else f"{b_int} %"
        parts.append(f"{idx} {name} +{g_int} % درصد تابلو {b_str}")
    return header + "\n" + "  ".join(parts)

def send_top_growth_to_exit_channel(market_overview=None, min_growth=TOP_GROWTH_MIN_PCT):
    """ارسال گزارش بیشترین رشد ۲۴ ساعته در ساعت ۱۲ شب به کانال خروج (CHANNEL_EXIT_MAIN)."""
    msg = build_top_growth_report(market_overview=market_overview, min_growth=min_growth)
    if not msg:
        return
    token = get_exit_token() or REPORT_BOT_TOKEN
    if len(msg) <= 4000:
        send_telegram_message(token, [CHANNEL_EXIT_MAIN], msg)
        return
    lines = msg.split("\n", 1)
    header = lines[0]
    body_tokens = lines[1].split("  ") if len(lines) > 1 else []
    chunk = header + "\n"
    for tok in body_tokens:
        sep = "" if chunk.endswith("\n") else "  "
        if len(chunk) + len(sep) + len(tok) > 3900:
            send_telegram_message(token, [CHANNEL_EXIT_MAIN], chunk)
            chunk = tok
        else:
            chunk += sep + tok
    if chunk.strip():
        send_telegram_message(token, [CHANNEL_EXIT_MAIN], chunk)

def generate_and_send_daily_report(app_data, target_date=None):
    if not target_date:
        target_date = today_str
    trades = app_data.get('trades', [])
    report_start_ts = int(app_data.get('report_start_ts') or 0)

    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'opening_today': 0, 'opening_past': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0, 'open_pnl_today': 0.0, 'open_pnl_past': 0.0, 'oldest_open_date': None, 'oldest_open_ts': 0, 'closed_strings': [], 'open_strings': [], 'excel': []} for cat in CATEGORIES.keys()}
    group_stats = new_group_stats()
    all_excel_data = []
    critical_count = 0
    critical_pnl = 0.0
    funding_stop_in_report = []
    funding_stop_outside_report = []
    report_now_ts = get_iran_ts()

    for t in trades:
        if is_u_cat(t.get('category_id'), t.get('release_entry')):
            continue
        cat_id = 'w_drop' if is_w_cat(t.get('category_id'), t.get('release_entry')) else (t.get('category_id') or '30_40')
        if cat_id not in cat_stats:
            cat_id = '30_40'

        name = clean_symbol(t['symbol']).lower()
        stats = cat_stats[cat_id]
        grp_key = get_trade_group(cat_id, t.get('release_entry'))
        if grp_key not in group_stats:
            continue
        gstats = group_stats[grp_key]

        if t['status'] == 'OPEN':
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1
            gstats['opening'] += 1
            target_norm = str(target_date or '').replace(' ', '/')
            open_norm = str(t.get('open_time') or '').replace(' ', '/')
            is_today = (open_norm == target_norm)
            if is_today:
                stats['opening_today'] += 1
                gstats['opening_period'] += 1
            else:
                stats['opening_past'] += 1
                gstats['opening_past'] += 1
                open_ts = int(t.get('open_timestamp') or 0)
                if not stats['oldest_open_date'] or (open_ts and (not stats['oldest_open_ts'] or open_ts < stats['oldest_open_ts'])):
                    stats['oldest_open_date'] = open_norm
                    stats['oldest_open_ts'] = open_ts
                if not gstats['oldest_open_date'] or (open_ts and (not gstats['oldest_open_ts'] or open_ts < gstats['oldest_open_ts'])):
                    gstats['oldest_open_date'] = open_norm
                    gstats['oldest_open_ts'] = open_ts

            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            t_lev = t.get('leverage') or cat_info.get('leverage', 4)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)

            stats['open_pnl'] += live_pnl
            gstats['open_pnl'] += live_pnl
            if is_today:
                stats['open_pnl_today'] += live_pnl
                gstats['open_pnl_period'] += live_pnl
            else:
                stats['open_pnl_past'] += live_pnl
                gstats['open_pnl_past'] += live_pnl

            live_int = int(live_pnl)
            pnl_str = f"+{live_int} %" if live_int > 0 else f"{live_int} %"
            stats['open_strings'].append(f"{name} : opening {pnl_str}")

            if is_funding_stopped_open_trade(t, cat_info, current_close, report_now_ts):
                t['funding_stopped'] = True
                funding_stop_outside_report.append(name)

            row = {'دسته': CATEGORIES[cat_id]['name_fa'], 'وضعیت عرض': 'opening', 'نام': name, 'کمترین قیمت': t['low'], 'بیشترین قیمت': t['high'], 'قیمت باز شدن معامله': t['entry'], 'قیمت بسته شدن': current_close}
            stats['excel'].append(row)
            all_excel_data.append(row)

        elif t['status'] == 'critical_tp':
            close_ts_c = float(t.get('close_timestamp') or 0)
            if str(t.get('close_time') or '').replace(' ', '/') == str(target_date or '').replace(' ', '/') and close_ts_c >= report_start_ts:
                critical_count += 1
                critical_pnl += float(t.get('pnl') or 0.0)

        elif t['status'] in ['tp', 'stop']:
            close_ts_d = float(t.get('close_timestamp') or 0)
            if str(t.get('close_time') or '').replace(' ', '/') == str(target_date or '').replace(' ', '/') and close_ts_d >= report_start_ts:
                trade_pnl = get_closed_trade_pnl_rounded(cat_id, t['status'], t.get('release_entry'))
                stats['closed_pnl'] += trade_pnl
                gstats['closed_pnl'] += trade_pnl
                pnl_int = int(trade_pnl)
                pnl_str = f"+{pnl_int} %" if pnl_int > 0 else f"{pnl_int} %"

                if t['status'] == 'tp':
                    stats['tp'] += 1
                    gstats['tp'] += 1
                    stats['closed_strings'].append(f"{name} tp {pnl_str}")
                else:
                    stats['stop'] += 1
                    gstats['stop'] += 1
                    stats['closed_strings'].append(f"{name} stop {pnl_str}")
                if is_funding_stopped_trade(t, CATEGORIES.get(cat_id, CATEGORIES['30_40'])):
                    t['funding_stopped'] = True
                    funding_stop_in_report.append(name)

            row = {'دسته': CATEGORIES[cat_id]['name_fa'], 'وضعیت عرض': t['status'], 'نام': name, 'کمترین قیمت': t['low'], 'بیشترین قیمت': t['high'], 'قیمت باز شدن معامله': t['entry'], 'قیمت بسته شدن': t['close_price']}
            stats['excel'].append(row)
            all_excel_data.append(row)

    total_all_transactions = 0
    hist_start_date = shamsi_days_back(target_date, 2)
    cat_closed_history = {cat: {'pnl': 0.0, 'count': 0} for cat in CATEGORIES.keys()}

    for t in trades:
        if t.get('status') not in ('tp', 'stop'):
            continue
        if is_u_cat(t.get('category_id'), t.get('release_entry')):
            continue
        cid = 'w_drop' if is_w_cat(t.get('category_id'), t.get('release_entry')) else (t.get('category_id') or '30_40')
        if cid not in cat_closed_history:
            cid = '30_40'
        close_time = t.get('close_time') or ''
        if not close_time or not hist_start_date:
            continue
        if float(t.get('close_timestamp') or 0) < report_start_ts:
            continue
        if close_time < hist_start_date or close_time > target_date:
            continue
        hist = cat_closed_history[cid]
        hist['pnl'] += get_closed_trade_pnl_rounded(cid, t['status'], t.get('release_entry'))
        hist['count'] += 1

    for cat_id, stats in cat_stats.items():
        if cat_id in U_CATS:
            continue
        total = stats['tp'] + stats['stop'] + stats['opening']
        total_all_transactions += total
        cat_info = CATEGORIES[cat_id]
        report_date_str = f"{target_date.replace('/', ' ')} ساعت {time_str} دقیقه"
        if total == 0:
            continue
        if not cat_info.get('enabled', True):
            continue

        closed_pnl_str_with_word = pnl_word(stats['closed_pnl'])
        total_today_trades = stats['tp'] + stats['stop'] + stats['opening_today']

        if cat_id == 'w_drop':
            cat_title = f"دسته w ({cat_info['name_fa']})"
        elif cat_id == 'u_drop':
            cat_title = f"دسته u خرید ریزشی ({cat_info['name_fa']})"
        elif cat_id == 'u_rise':
            cat_title = f"دسته u خرید رشدی ({cat_info['name_fa']})"
        else:
            cat_title = f"میزان رشد مثبت {cat_info['name_fa'].replace('+','')}"
        msg = f"گزارش روز {cat_title}\n"
        msg += f"محاسبات معاملات بسته شده امروز : {closed_pnl_str_with_word}\n"
        if stats['opening_today'] > 0:
            msg += f"محاسبات معاملات باز امروز : {pnl_word(stats['open_pnl_today'])}\n"
        else:
            msg += "محاسبات معاملات باز امروز : 0\n"
        opening_today_part = f"opening امروز : {stats['opening_today']}"
        if stats['opening_today'] > 0:
            opening_today_part += f" {pnl_word(stats['open_pnl_today'])}"
        msg += f"تعداد معاملات : {total_today_trades} tp : {stats['tp']} stop : {stats['stop']} {opening_today_part}\n"
        if stats['opening_past'] > 0:
            past_open_line = f"opening روزهای گذشته : {stats['opening_past']} {pnl_word(stats['open_pnl_past'])}"
            if stats.get('oldest_open_date'):
                past_open_line += f" تاریخ قدیمیترین {stats['oldest_open_date'].replace('/', ' ')}"
            oldest_ts = stats.get('oldest_open_ts') or 0
            if oldest_ts:
                elapsed_days = int((get_iran_ts() - oldest_ts) / 86400)
                if elapsed_days < 0:
                    elapsed_days = 0
                past_open_line += f" مدت {elapsed_days} روز"
            msg += past_open_line + "\n"
        else:
            msg += "opening روزهای گذشته : 0\n"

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

        msg += "نام عرض معاملات بسته و باز همراه سود یا ضرر امروز\n"
        all_trade_strs = stats['closed_strings'] + stats['open_strings']
        if all_trade_strs:
            msg += " ".join(f"{i+1} {s}" for i, s in enumerate(all_trade_strs)) + "\n"
        msg += f"تاریخ {report_date_str}"

        chats = list(dict.fromkeys([c for c in [PERSONAL_ID, CHANNEL_REPORT_CATEGORIES, cat_info.get('report_channel')] if c]))
        send_telegram_message(REPORT_BOT_TOKEN, chats, msg)

    report_date_str = f"{target_date.replace('/', ' ')} ساعت {time_str} دقیقه"
    msg_rank = build_grouped_summary_report(
        group_stats,
        cat_stats,
        period='day',
        date_str=report_date_str,
        critical_count=critical_count,
        critical_pnl=critical_pnl,
        funding_stop_in_report=funding_stop_in_report,
        funding_stop_outside_report=funding_stop_outside_report,
    )
    if msg_rank:
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN, GROUP_PAYANNAMEH], msg_rank)
        send_telegram_message(get_exit_token() or REPORT_BOT_TOKEN, [CHANNEL_EXIT_MAIN], msg_rank)
    send_top_growth_to_exit_channel()
    return

def generate_and_send_weekly_report(app_data):
    trades = app_data.get('trades', [])
    current_ts = get_iran_ts()
    seven_days_ago_ts = current_ts - (7 * 86400)
    report_start_ts = int(app_data.get('report_start_ts') or 0)

    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0, 'strings': []} for cat in CATEGORIES.keys()}
    group_stats = new_group_stats()

    for t in trades:
        if is_u_cat(t.get('category_id'), t.get('release_entry')):
            continue
        cat_id = 'w_drop' if is_w_cat(t.get('category_id'), t.get('release_entry')) else (t.get('category_id') or '30_40')
        if cat_id not in cat_stats:
            cat_id = '30_40'
        name = clean_symbol(t['symbol']).lower()
        stats = cat_stats[cat_id]
        grp_key = get_trade_group(cat_id, t.get('release_entry'))
        if grp_key not in group_stats:
            continue
        gstats = group_stats[grp_key]

        if t['status'] == 'OPEN':
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1
            gstats['opening'] += 1
            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            t_lev = t.get('leverage') or cat_info.get('leverage', 4)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)

            stats['open_pnl'] += live_pnl
            gstats['open_pnl'] += live_pnl
            open_ts = int(t.get('open_timestamp') or 0)
            if open_ts <= 0 or open_ts >= seven_days_ago_ts:
                gstats['opening_period'] += 1
                gstats['open_pnl_period'] += live_pnl
            else:
                gstats['opening_past'] += 1
                gstats['open_pnl_past'] += live_pnl
                if not gstats['oldest_open_date'] or (open_ts and (not gstats['oldest_open_ts'] or open_ts < gstats['oldest_open_ts'])):
                    gstats['oldest_open_date'] = t.get('open_time')
                    gstats['oldest_open_ts'] = open_ts

            pnl_str = f"+{live_pnl:.2f} %" if live_pnl > 0 else f"{live_pnl:.2f} %"
            stats['strings'].append(f"{name} : opening {pnl_str}")

        elif t['status'] in ['tp', 'stop']:
            close_ts = float(t.get('close_timestamp') or 0)
            if close_ts >= seven_days_ago_ts and close_ts >= report_start_ts:
                trade_pnl = get_closed_trade_pnl_rounded(cat_id, t['status'], t.get('release_entry'))
                stats['closed_pnl'] += trade_pnl
                gstats['closed_pnl'] += trade_pnl
                pnl_int = int(trade_pnl)
                pnl_str = f"+{pnl_int} %" if pnl_int > 0 else f"{pnl_int} %"
                if t['status'] == 'tp':
                    stats['tp'] += 1
                    gstats['tp'] += 1
                    stats['strings'].append(f"{name} tp {pnl_str}")
                else:
                    stats['stop'] += 1
                    gstats['stop'] += 1
                    stats['strings'].append(f"{name} stop {pnl_str}")

    weekly_counts = build_grouped_summary_report(
        group_stats,
        cat_stats,
        period='week',
        date_str=current_date_str,
    )
    if weekly_counts:
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], weekly_counts)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], weekly_counts)
        send_telegram_message(get_exit_token() or WEEKLY_REPORT_BOT_TOKEN, [CHANNEL_EXIT_MAIN], weekly_counts)

    total_all_transactions = 0
    for cat_id, stats in cat_stats.items():
        if cat_id in U_CATS:
            continue
        total = stats['tp'] + stats['stop'] + stats['opening']
        total_all_transactions += total
        if total == 0:
            continue
        cat_info = CATEGORIES[cat_id]
        closed_pnl_str = f"+{int(stats['closed_pnl'])} %" if stats['closed_pnl'] > 0 else f"{int(stats['closed_pnl'])} %"
        open_pnl_str = f"+{stats['open_pnl']:.2f} %" if stats['open_pnl'] > 0 else f"{stats['open_pnl']:.2f} %"

        if cat_id == 'w_drop':
            cat_title = f"دسته w ({cat_info['name_fa']})"
        elif cat_id == 'u_drop':
            cat_title = f"دسته u خرید ریزشی ({cat_info['name_fa']})"
        elif cat_id == 'u_rise':
            cat_title = f"دسته u خرید رشدی ({cat_info['name_fa']})"
        else:
            cat_title = f"میزان رشد مثبت {cat_info['name_fa'].replace('+','')}"
        msg = f"گزارش هفتگی\n{cat_title}\n"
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

        chats = list(dict.fromkeys([c for c in [PERSONAL_ID, CHANNEL_WEEKLY_REPORT_CATEGORIES, cat_info.get('report_channel')] if c]))
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, chats, msg)

    if total_all_transactions == 0:
        msg = f"گزارش هفتگی\nتعداد معاملات هفته 0\nتاریخ {current_date_str}"
        chats = [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, CHANNEL_WEEKLY_REPORT_CATEGORIES, GROUP_PAYANNAMEH]
        for c in CATEGORIES.values():
            if c.get('report_channel'):
                chats.append(c['report_channel'])
        chats = list(set(chats))
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, chats, msg)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], msg)

def generate_and_send_monthly_report(app_data):
    trades = app_data.get('trades', [])
    current_ts = get_iran_ts()
    period_start_ts = float(app_data.get('monthly_period_start_ts') or (current_ts - (28 * 86400)))
    report_start_ts = int(app_data.get('report_start_ts') or 0)

    cat_stats = {cat: {'tp': 0, 'stop': 0, 'opening': 0, 'closed_pnl': 0.0, 'open_pnl': 0.0} for cat in CATEGORIES.keys()}
    group_stats = new_group_stats()

    for t in trades:
        if is_u_cat(t.get('category_id'), t.get('release_entry')):
            continue
        cat_id = 'w_drop' if is_w_cat(t.get('category_id'), t.get('release_entry')) else (t.get('category_id') or '30_40')
        if cat_id not in cat_stats:
            cat_id = '30_40'
        stats = cat_stats[cat_id]
        grp_key = get_trade_group(cat_id, t.get('release_entry'))
        if grp_key not in group_stats:
            continue
        gstats = group_stats[grp_key]

        if t['status'] == 'OPEN':
            try:
                df = get_candles(t['symbol'], resolution=60, num_candles=1)
                current_close = float(df['close'].iloc[-1]) if (df is not None and len(df) > 0) else None
            except Exception:
                current_close = None
            if not current_close or current_close <= 0:
                continue

            stats['opening'] += 1
            gstats['opening'] += 1
            cat_info = CATEGORIES.get(cat_id, CATEGORIES['30_40'])
            trade_type = cat_info.get('trade_type', 'short')
            t_lev = t.get('leverage') or cat_info.get('leverage', 4)
            if trade_type == 'short':
                live_pnl = calculate_short_pnl(t['entry'], current_close, leverage=t_lev)
            else:
                live_pnl = calculate_long_pnl(t['entry'], current_close, leverage=t_lev)
            stats['open_pnl'] += live_pnl
            gstats['open_pnl'] += live_pnl
            open_ts = int(t.get('open_timestamp') or 0)
            if open_ts <= 0 or open_ts >= period_start_ts:
                gstats['opening_period'] += 1
                gstats['open_pnl_period'] += live_pnl
            else:
                gstats['opening_past'] += 1
                gstats['open_pnl_past'] += live_pnl
                if not gstats['oldest_open_date'] or (open_ts and (not gstats['oldest_open_ts'] or open_ts < gstats['oldest_open_ts'])):
                    gstats['oldest_open_date'] = t.get('open_time')
                    gstats['oldest_open_ts'] = open_ts

        elif t['status'] in ['tp', 'stop']:
            close_ts = float(t.get('close_timestamp') or 0)
            if close_ts >= period_start_ts and close_ts >= report_start_ts:
                trade_pnl = get_closed_trade_pnl_rounded(cat_id, t['status'], t.get('release_entry'))
                stats['closed_pnl'] += trade_pnl
                gstats['closed_pnl'] += trade_pnl
                if t['status'] == 'tp':
                    stats['tp'] += 1
                    gstats['tp'] += 1
                else:
                    stats['stop'] += 1
                    gstats['stop'] += 1

    monthly_counts = build_grouped_summary_report(
        group_stats,
        cat_stats,
        period='month',
        date_str=current_date_str,
    )
    if monthly_counts:
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], monthly_counts)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], monthly_counts)
        send_telegram_message(get_exit_token() or WEEKLY_REPORT_BOT_TOKEN, [CHANNEL_EXIT_MAIN], monthly_counts)
    else:
        msg = f"محاسبات تمامی معاملات این ماه 0 %\nتعداد تمامی معاملات ماه 0\nتاریخ {current_date_str}"
        send_telegram_message(WEEKLY_REPORT_BOT_TOKEN, [PERSONAL_ID, CHANNEL_WEEKLY_REPORT, GROUP_PAYANNAMEH], msg)
        send_telegram_message(REPORT_BOT_TOKEN, [CHANNEL_REPORT_MAIN], msg)
        send_telegram_message(get_exit_token() or WEEKLY_REPORT_BOT_TOKEN, [CHANNEL_EXIT_MAIN], msg)

def detect_failed_part(err_title, err_details, stage_hint=""):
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
    sell_channel = "-1004290922830"
    sell_tok = SELL_BOT_TOKEN or REPORT_BOT_TOKEN
    send_telegram_message(sell_tok, [sell_channel], msg)

if __name__ == '__main__':
    import traceback
    if not acquire_process_lock():
        print("Another instance of bot.py is already running; skipping this run.")
        raise SystemExit(0)
    current_stage = "بخش خواندن اولیه فایل اطلاعات معاملات (load_data)"
    try:
        app_data = load_data()
    except Exception as e:
        tb_str = traceback.format_exc()
        send_error_to_channels(str(e), tb_str, stage_hint=current_stage)
        raise

    try:
        try:
            current_stage = "بخش حذف معاملات باز مشخص‌شده (remove_bad_open_trades)"
            app_data['trades'] = remove_bad_open_trades(app_data.get('trades', []))
        except Exception as e:
            print(f"purge error: {e}")

        current_stage = "بخش بررسی بازار، دریافت قیمت‌ها از صرافی و مدیریت معاملات (process_markets)"
        app_data = process_markets(app_data)

        if iran_time.hour == 0:
            target_date = jdatetime.datetime.fromgregorian(datetime=(iran_time - timedelta(hours=1)).replace(tzinfo=None)).strftime('%Y/%m/%d')
            if app_data.get('last_report_date') != target_date:
                current_stage = "بخش محاسبه و ارسال گزارش روزانه (generate_and_send_daily_report)"
                generate_and_send_daily_report(app_data, target_date=target_date)
                app_data['last_report_date'] = target_date

            j_now = jdatetime.datetime.fromgregorian(datetime=iran_time.replace(tzinfo=None))
            if j_now.weekday() == 0:
                if app_data.get('last_weekly_report_date') != target_date:
                    current_stage = "بخش محاسبه و ارسال گزارش هفتگی (generate_and_send_weekly_report)"
                    generate_and_send_weekly_report(app_data)
                    app_data['last_weekly_report_date'] = target_date

                    if not app_data.get('monthly_period_start_ts'):
                        week1_start = iran_time.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=7)
                        app_data['monthly_period_start_ts'] = int(week1_start.timestamp() + 12600)
                    app_data['monthly_week_counter'] = int(app_data.get('monthly_week_counter') or 0) + 1

                if int(app_data.get('monthly_week_counter') or 0) >= 4 and app_data.get('last_monthly_report_date') != target_date:
                    current_stage = "بخش محاسبه و ارسال گزارش ماهانه (generate_and_send_monthly_report)"
                    generate_and_send_monthly_report(app_data)
                    app_data['last_monthly_report_date'] = target_date
                    app_data['monthly_week_counter'] = 0
                    app_data['monthly_period_start_ts'] = int(get_iran_ts())
    except Exception as e:
        tb_str = traceback.format_exc()
        print(f"Error occurred:\n{tb_str}")
        send_error_to_channels(str(e), tb_str, stage_hint=current_stage)
        raise
    finally:
        try:
            save_data(app_data)
        except Exception as save_err:
            send_error_to_channels(
                str(save_err),
                traceback.format_exc(),
                stage_hint="بخش ذخیره نهایی فایل اطلاعات معاملات (save_data در بلوک پایانی)"
            )
        finally:
            release_process_lock()
