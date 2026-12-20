import os
import json
import math
import time
import requests
import re
import concurrent.futures
from datetime import datetime, timedelta
import jdatetime
import pandas as pd
import warnings
import traceback

warnings.filterwarnings('ignore')

# Config for Haal Bazaar Bot (with fallback token from run_haal.yml)
BOT_TOKEN = os.environ.get("HAAL_BOT_TOKEN") or ""
ALERT_CHANNEL = "-1004462898426"
CHANNEL_REPORT_MAIN = "-1003961062602"

# Config for Roshd / Toobit Hourly Channel Bot
ROSHD_BOT_TOKEN = os.environ.get("ROSHD_BOT_TOKEN") or BOT_TOKEN
ROSHD_CHANNEL_ID = "-1003961062602"

PERSONAL_ID = "114669886"
ADMIN_IDS = {str(PERSONAL_ID)}
ADMIN_USERNAMES = {"brighteningeyes"}
CHANNEL_EXIT_MAIN = "-1004415777827"
CHANNEL_SELL_MAIN = "-1004290922830"
DATA_FILE = "haal_data.json"

# Toobit API (Futures USDT-M only)
TOOBIT_EXCHANGE_INFO_URL = "https://api.toobit.com/api/v1/exchangeInfo"
TOOBIT_TICKER_URL = "https://api.toobit.com/quote/v1/contract/ticker/24hr"
TOOBIT_KLINE_URL = "https://api.toobit.com/quote/v1/contract/klines"

_TOOBIT_SYMBOL_MAP = {}
_TOOBIT_CONTRACTS_CACHE = {}

def from_toobit_symbol(raw_sym):
    """تبدیل نماد فیوچرز توبیت (BTC-SWAP-USDT) به نام پایه (btc) و حذف کامل اسپات."""
    s = str(raw_sym or "").strip().upper()
    if s.endswith("-SWAP-USDT"):
        return s[:-10].lower()
    return ""

def to_toobit_symbol(sym):
    """تبدیل نام پایه (btc) به نماد قرارداد فیوچرز توبیت (BTC-SWAP-USDT)."""
    s = str(sym or "").strip().lower()
    if s in _TOOBIT_SYMBOL_MAP:
        return _TOOBIT_SYMBOL_MAP[s]
    s_upper = s.upper()
    if s_upper.endswith("-SWAP-USDT"):
        return s_upper
    s_clean = s_upper.replace("_USDT", "").replace("USDT", "")
    return f"{s_clean}-SWAP-USDT" if s_clean else ""

def get_toobit_contracts():
    """لیست قراردادهای فعال فیوچرز USDT-M توبیت (فقط contracts و بدون بازار اسپات)."""
    global _TOOBIT_CONTRACTS_CACHE
    if _TOOBIT_CONTRACTS_CACHE:
        return _TOOBIT_CONTRACTS_CACHE
    try:
        r = requests.get(TOOBIT_EXCHANGE_INFO_URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        if r.status_code == 200:
            contracts = (r.json() or {}).get("contracts") or []
            cache = {}
            for c in contracts:
                if not isinstance(c, dict):
                    continue
                raw_sym = str(c.get("symbol") or "").strip().upper()
                status = str(c.get("status") or "").strip().upper()
                quote_asset = str(c.get("quoteAsset") or "").strip().upper()
                sym = from_toobit_symbol(raw_sym)
                if not sym:
                    continue
                if quote_asset and quote_asset != "USDT":
                    continue
                if status and status != "TRADING":
                    continue
                try:
                    c_size = float(c.get("contractMultiplier") or c.get("contractSize") or 1.0)
                except Exception:
                    c_size = 1.0
                _TOOBIT_SYMBOL_MAP[sym] = raw_sym
                cache[sym] = {"exchangeSymbol": raw_sym, "contractSize": c_size}
            if cache:
                _TOOBIT_CONTRACTS_CACHE = cache
    except Exception:
        pass
    return _TOOBIT_CONTRACTS_CACHE

REPORT_HOURS = set(range(24))
REPORT_WINDOW_MINUTES = 5

iran_time_global = datetime.utcnow() + timedelta(hours=3, minutes=30)
current_date_str_global = f"{jdatetime.datetime.fromgregorian(datetime=iran_time_global).strftime('%Y/%m/%d')} ساعت {iran_time_global.strftime('%H : %M')} دقیقه"

def detect_failed_part(err_title, err_details, stage_hint=""):
    tb = (err_details or "").lower()
    err = (err_title or "").lower()
    
    if stage_hint:
        failed_part = stage_hint
    elif "get_market_data" in tb:
        failed_part = "بخش دریافت اطلاعات بازار از صرافی توبیت (get_market_data)"
    elif "get_true_24h_counts" in tb or "_kline_ref_24h" in tb:
        failed_part = "بخش محاسبه مقادیر ۲۴ ساعته و روند بازار (get_true_24h_counts)"
    elif "process_chart_request" in tb:
        failed_part = "بخش پردازش و ترسیم چارت (process_chart_request)"
    elif "send_message" in tb:
        failed_part = "بخش ارتباط و ارسال پیام به تلگرام (send_message)"
    elif "get_updates" in tb:
        failed_part = "بخش دریافت پیام‌ها از تلگرام (get_updates)"
    else:
        failed_part = "بخش اجرای اصلی ربات حال بازار و توبیت (Main Execution)"

    if "timeout" in err or "connection" in err or "requests" in tb or "read timed out" in err or "max retries" in err:
        explanation = "این خطا به دلیل کندی اینترنت سرور یا عدم پاسخگویی موقت سرور صرافی/تلگرام رخ داده است."
    elif "jsondecodeerror" in err or "expecting value" in err:
        explanation = "این خطا به دلیل پاسخ ناقص یا غیرمجاز از سمت صرافی یا خرابی ساختار فایل JSON رخ داده است."
    elif "keyerror" in err or "indexerror" in err or "typeerror" in err or "valueerror" in err:
        explanation = "این خطا به دلیل تغییر ساختار داده‌های دریافتی یا نبودن یک مقدار مورد انتظار در محاسبات کد رخ داده است."
    else:
        explanation = "این خطا در حین اجرای دستورات داخلی فایل پایتون (haal_bazaar.py) رخ داده است."

    return failed_part, explanation

def send_error_to_channels(err_title, err_details, stage_hint=""):
    failed_part, explanation = detect_failed_part(err_title, err_details, stage_hint)
    msg = (
        f"⚠️ گزارش خطا در اجرای ربات (haal_bazaar.py)\n"
        f"ربات: Haal Bazaar & Toobit Hourly Bot\n"
        f"زمان: {current_date_str_global}\n"
        f"بخش دارای خطا: {failed_part}\n"
        f"توضیح: {explanation}\n"
        f"نوع خطا: {err_title}\n\n"
        f"جزئیات فنی خطا:\n{err_details}"
    )
    if len(msg) > 4000:
        msg = msg[:4000] + "\n...(ادامه خطا کوتاه شد)"
    
    send_message(PERSONAL_ID, msg)
    send_message(CHANNEL_SELL_MAIN, msg)
    send_message(CHANNEL_EXIT_MAIN, msg)

def send_message(chat_id, text, reply_markup=None):
    tokens = []
    if BOT_TOKEN:
        tokens.append(BOT_TOKEN)
    if ROSHD_BOT_TOKEN and ROSHD_BOT_TOKEN not in tokens:
        tokens.append(ROSHD_BOT_TOKEN)
    for token in tokens:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": chat_id, "text": text}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        try:
            r = requests.post(url, json=payload, timeout=10)
            if r.status_code == 200 and r.json().get("ok"):
                return True
        except Exception:
            pass
    return False

def send_roshd_message(text):
    tokens = []
    if ROSHD_BOT_TOKEN:
        tokens.append(ROSHD_BOT_TOKEN)
    if BOT_TOKEN and BOT_TOKEN not in tokens:
        tokens.append(BOT_TOKEN)
    for token in tokens:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {"chat_id": ROSHD_CHANNEL_ID, "text": text}
        try:
            r = requests.post(url, json=payload, timeout=10)
            if r.status_code == 200 and r.json().get("ok"):
                return True
        except Exception:
            pass
    return False

def send_hourly_report_to_all(text):
    """ارسال گزارش ساعتی حال بازار فقط به کانال حال بازار (-1003961062602)"""
    return send_message(CHANNEL_REPORT_MAIN, text)

def get_updates(offset=None):
    if not BOT_TOKEN:
        return []
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
    params = {"timeout": 10}
    if offset:
        params["offset"] = offset
    try:
        r = requests.get(url, params=params, timeout=15)
        if r.status_code == 200:
            return r.json().get("result", [])
    except Exception:
        pass
    return []

def get_market_data():
    prices = {}
    stats_data = {}
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        contracts_cache = get_toobit_contracts()
        r = requests.get(TOOBIT_TICKER_URL, headers=headers, timeout=20)
        if r.status_code == 200:
            res_json = r.json()
            tickers = res_json if isinstance(res_json, list) else (res_json.get("data", []) if isinstance(res_json, dict) else [])
            if isinstance(tickers, list):
                for item in tickers:
                    if not isinstance(item, dict):
                        continue
                    symbol_raw = str(item.get("s") or item.get("symbol") or "").strip().upper()
                    if symbol_raw.startswith("~~"):
                        continue
                    sym = from_toobit_symbol(symbol_raw)
                    if not sym:
                        continue
                    if contracts_cache and sym not in contracts_cache:
                        continue
                    if re.match(r'^\d+(yes|no)$', sym):
                        continue

                    try:
                        last_price = float(item.get("c") or item.get("lastPrice") or 0)
                        if last_price <= 0:
                            continue
                        high_price = float(item.get("h") or item.get("high24Price") or 0)
                        low_price = float(item.get("l") or item.get("lower24Price") or 0)
                        open_price = float(item.get("o") or 0)

                        pcp_raw = item.get("pcp")
                        if pcp_raw is not None and str(pcp_raw) != "":
                            rise_fall_rate = float(pcp_raw)
                        elif open_price > 0:
                            rise_fall_rate = (last_price - open_price) / open_price
                        else:
                            rise_fall_rate = 0.0
                        day_change = rise_fall_rate * 100

                        amount_24 = float(item.get("qv") or item.get("amount24") or 0)
                        if amount_24 == 0:
                            vol24 = float(item.get("v") or item.get("volume24") or 0)
                            if vol24 > 0 and last_price > 0:
                                c_size = float((contracts_cache.get(sym) or {}).get("contractSize") or 1.0)
                                amount_24 = vol24 * c_size * last_price

                        growth = 0
                        if low_price > 0:
                            growth = ((high_price - low_price) / low_price) * 100

                        _TOOBIT_SYMBOL_MAP[sym] = symbol_raw
                        prices[sym] = last_price
                        stats_data[sym] = {
                            "dayChange": day_change,
                            "growth": growth,
                            "dayHigh": high_price,
                            "dayLow": low_price,
                            "lastPrice": last_price,
                            "amount24": amount_24
                        }
                    except Exception:
                        pass
    except Exception as e:
        print(f"Error fetching market data from Toobit Futures: {e}")
    return prices, stats_data

def _kline_ref_24h(pair, tries=2, sleep_base=0.3):
    if not pair or not str(pair).endswith("-SWAP-USDT"):
        return None
    target = time.time() - 24 * 3600
    for i in range(tries):
        try:
            r = requests.get(
                f"{TOOBIT_KLINE_URL}?symbol={pair}&interval=5m&limit=300",
                headers={"User-Agent": "Mozilla/5.0"},
                timeout=20
            )
            res = r.json()
            raw_candles = res if isinstance(res, list) else (res.get("data", []) if isinstance(res, dict) else [])
            if isinstance(raw_candles, list) and raw_candles:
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

def _fetch_refs(syms, workers, tries, sleep_base):
    if not syms:
        return {}
    pairs = [to_toobit_symbol(s) for s in syms]
    out = {}
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
            results = list(ex.map(lambda p: _kline_ref_24h(p, tries, sleep_base), pairs))
        for s, ref in zip(syms, results):
            if ref and ref > 0:
                out[s] = ref
    except Exception:
        pass
    return out

def get_true_24h_counts(stats_data, data, force=False):
    hour_key = int(time.time() // 3600)
    cache = data.get("ref_cache") or {}
    if force or cache.get("hour") != hour_key:
        refs = {}
    else:
        refs = dict(cache.get("prices") or {})

    syms = list(stats_data.keys())
    missing = [s for s in syms if not refs.get(s)]

    for workers, tries, pause in ((12, 2, 0.3), (6, 3, 0.8), (3, 4, 1.5)):
        if not missing:
            break
        got = _fetch_refs(missing, workers, tries, pause)
        if got:
            refs.update(got)
        missing = [s for s in missing if not refs.get(s)]

    if refs:
        data["ref_cache"] = {"hour": hour_key, "prices": refs}

    up = 0
    down = 0
    for sym, item in stats_data.items():
        ref = refs.get(sym)
        last = item.get("lastPrice", 0) or 0
        if ref and last > 0:
            if last > ref:
                up += 1
            elif last < ref:
                down += 1
        else:
            chg = item.get("dayChange", 0) or 0
            if chg > 0:
                up += 1
            elif chg < 0:
                down += 1

    return up, down, len(refs)

def build_market_status_line(up_count, down_count):
    total = up_count + down_count
    if total <= 0:
        return None
    up_pct = int(round((up_count / total) * 100))
    if up_count * 3 <= total:
        return f"نزولی {up_pct} %"
    elif up_count * 3 >= total * 2:
        return f"صعودی {up_pct} %"
    return f"رنج {up_pct} %"

def format_volume(val):
    if not val:
        return "0"
    try:
        val = float(val)
        if val >= 1_000_000_000:
            return f"{val / 1_000_000_000:.2f}b"
        elif val >= 1_000_000:
            return f"{val / 1_000_000:.2f}m"
        elif val >= 1_000:
            return f"{val / 1_000:.0f}k"
        else:
            return f"{int(val)}"
    except Exception:
        return f"{val}"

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

def process_chart_request(symbol, timeframe, target_price_str, code_str):
    sym = symbol.lower().replace("-swap-usdt", "").replace("_usdt", "").replace("usdt", "").strip()
    
    tf_map = {
        '15': ('15m', '15 دقیقه', 1),
        '15m': ('15m', '15 دقیقه', 1),
        '30': ('30m', '30 دقیقه', 1),
        '30m': ('30m', '30 دقیقه', 1),
        '1': ('1h', '1 ساعته', 1),
        '1h': ('1h', '1 ساعته', 1),
        '2': ('2h', '2 ساعته', 1),
        '2h': ('2h', '2 ساعته', 1),
        '4': ('4h', '4 ساعته', 1),
        '4h': ('4h', '4 ساعته', 1),
    }
    
    tf_clean = str(timeframe).lower().strip()
    if tf_clean not in tf_map:
        return "تایم فریم نامعتبر است. گزینه‌ها: 15 ، 30 ، 1 ، 2 ، 4"
        
    api_interval, tf_name, mult = tf_map[tf_clean]
        
    code_clean = str(code_str).strip()
    is_min = (code_clean == '0')
    
    pair = to_toobit_symbol(sym)
    url = f"{TOOBIT_KLINE_URL}?symbol={pair}&interval={api_interval}&limit=500"
    headers = {"User-Agent": "Mozilla/5.0"}
    try:
        r = requests.get(url, headers=headers, timeout=15)
        res = r.json()
    except Exception:
        return "خطا در اتصال به سرور"
        
    raw_candles = res if isinstance(res, list) else (res.get("data", []) if isinstance(res, dict) else [])
    if not isinstance(raw_candles, list) or len(raw_candles) == 0:
        return f"ارز {sym} یافت نشد"
        
    rows = []
    for k in raw_candles:
        if not isinstance(k, list) or len(k) < 5:
            continue
        try:
            rows.append({
                'time': int(float(k[0])),
                'open': float(k[1]),
                'high': float(k[2]),
                'low': float(k[3]),
                'close': float(k[4]),
            })
        except Exception:
            continue
    if not rows:
        return f"داده‌ای برای {sym} یافت نشد"
    try:
        df = pd.DataFrame(rows).sort_values('time').tail(500).reset_index(drop=True)
    except Exception:
        return "خطا در پردازش داده‌ها"
    
    if mult == 2:
        agg_rows = []
        for i in range(0, len(df), 2):
            chunk = df.iloc[i:i+2]
            agg_rows.append({
                'time': chunk['time'].iloc[0],
                'open': chunk['open'].iloc[0],
                'high': chunk['high'].max(),
                'low': chunk['low'].min(),
                'close': chunk['close'].iloc[-1]
            })
        df = pd.DataFrame(agg_rows)
        
    def format_candle_price(p, target_str):
        if '.' in target_str:
            dec = len(target_str.split('.')[1])
            dec = max(2, dec)
            return f"{p:.{dec}f}"
        elif p >= 100:
            return f"{p:.2f}"
        elif p >= 1:
            return f"{p:.4f}".rstrip('0').rstrip('.')
        else:
            return f"{p:.6f}".rstrip('0').rstrip('.')

    target_str_clean = str(target_price_str).strip()
    try:
        target_val = float(target_str_clean)
    except ValueError:
        target_val = 0.0

    price_col = 'low' if is_min else 'high'

    if len(df) > 0 and target_val > 0:
        diff = (df[price_col] - target_val).abs()
        match_idx = int(diff.idxmin())
    else:
        match_idx = len(df) - 1

    def get_candle_time_range(ts, tf):
        if ts > 1e11:
            ts = ts / 1000.0
        iran_dt = datetime.utcfromtimestamp(ts) + timedelta(hours=3, minutes=30)
        h = iran_dt.hour
        m = iran_dt.minute
        
        if tf in ['1', '1h']:
            start_dt = iran_dt.replace(minute=0, second=0)
            end_dt = start_dt + timedelta(hours=1)
        elif tf in ['2', '2h']:
            start_dt = iran_dt.replace(hour=(h // 2) * 2, minute=0, second=0)
            end_dt = start_dt + timedelta(hours=2)
        elif tf in ['4', '4h']:
            start_dt = iran_dt.replace(hour=(h // 4) * 4, minute=0, second=0)
            end_dt = start_dt + timedelta(hours=4)
        elif tf in ['30', '30m']:
            start_m = 0 if m < 30 else 30
            start_dt = iran_dt.replace(minute=start_m, second=0)
            end_dt = start_dt + timedelta(minutes=30)
        elif tf in ['15', '15m']:
            start_m = (m // 15) * 15
            start_dt = iran_dt.replace(minute=start_m, second=0)
            end_dt = start_dt + timedelta(minutes=15)
        else:
            start_dt = iran_dt.replace(minute=0, second=0)
            end_dt = start_dt + timedelta(hours=1)
            
        return f"{start_dt.strftime('%H : %M')} تا {end_dt.strftime('%H : %M')}"

    lines = []
    for idx in range(match_idx, len(df)):
        row = df.loc[idx]
        p = float(row[price_col])
        ts = int(row['time'])
        time_range_str = get_candle_time_range(ts, tf_clean)
        p_str = format_candle_price(p, target_str_clean)
        lines.append(f"{p_str} {time_range_str}")
        
    return "\n".join(lines)

def check_is_chart(raw_text, msg_obj):
    if raw_text.startswith("چارت") or "برای دریافت چارت" in msg_obj.get("reply_to_message", {}).get("text", ""):
        return True
    tokens = raw_text.replace("چارت", "").replace(",", " ").strip().split()
    if len(tokens) == 4:
        valid_tfs = ['15', '15m', '30', '30m', '1', '1h', '2', '2h', '4', '4h']
        tf = tokens[1].lower().strip()
        last_tok = tokens[3].strip()
        if tf in valid_tfs and last_tok in ["0", "9"]:
            return True
    return False


TRADES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trades.json")

def load_trades_data():
    if os.path.exists(TRADES_FILE) and os.path.getsize(TRADES_FILE) > 0:
        try:
            with open(TRADES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {"last_report_date": "", "trades": [], "bot_paused": False}

def save_trades_data(t_data):
    with open(TRADES_FILE, 'w', encoding='utf-8') as f:
        json.dump(t_data, f, ensure_ascii=False, indent=4)

def _pnl_text(val):
    iv = int(round(val))
    if iv > 0:
        return f"سود {iv} ٪"
    if iv < 0:
        return f"ضرر {abs(iv)} ٪"
    return "0 ٪"

V_CATS = {"30_40", "40_50", "50_60"}

def _is_v_or_w_trade(trade):
    cat_id = str(trade.get("category_id") or "").strip()
    if cat_id in V_CATS or cat_id == "w_drop":
        return True
    rel = trade.get("release_entry")
    if rel and rel is not True:
        tokens = str(rel).strip().lower().split()
        for tok in tokens:
            if tok == "w" or tok in ("wz", "wx", "wy"):
                return True
    return False

def _closed_trade_pnl_rounded(trade):
    st = str(trade.get("status") or "").lower()
    if st == "tp":
        return 50.0 if _is_v_or_w_trade(trade) else 100.0
    if st == "stop":
        return -100.0
    return 0.0

def get_trades_status_message(prices, stats_data):
    t_data = load_trades_data()
    trades = t_data.get("trades", [])
    report_start_ts = int(t_data.get("report_start_ts") or 0)
    now_iran = datetime.utcnow() + timedelta(hours=3, minutes=30)
    today_str = jdatetime.datetime.fromgregorian(datetime=now_iran).strftime('%Y/%m/%d')

    tp_today = 0
    stop_today = 0
    daily_net_pnl = 0.0
    open_today = 0
    open_today_pnl = 0.0

    open_past = 0
    open_past_pnl = 0.0
    oldest_ts = None
    oldest_date = ""

    for t in trades:
        status = str(t.get("status") or "")
        if status in ("tp", "stop"):
            c_ts = float(t.get("close_timestamp") or 0)
            if str(t.get("close_time") or "").replace(" ", "/") == today_str and c_ts >= report_start_ts:
                if status == "tp":
                    tp_today += 1
                else:
                    stop_today += 1
                daily_net_pnl += _closed_trade_pnl_rounded(t)
        elif status == "OPEN":
            sym = str(t.get("symbol") or "").lower().replace("_usdt", "").replace("usdt", "")
            cur_price = prices.get(sym) or stats_data.get(sym, {}).get("lastPrice", 0)
            entry = float(t.get("entry") or 0)
            lev = float(t.get("leverage") or 7)
            live_pnl = 0.0
            if entry > 0 and cur_price > 0:
                live_pnl = ((entry - cur_price) / entry) * 100 * lev

            if str(t.get("open_time") or "").replace(" ", "/") == today_str:
                open_today += 1
                open_today_pnl += live_pnl
            else:
                open_past += 1
                open_past_pnl += live_pnl
                o_ts = float(t.get("open_timestamp") or 0)
                o_date = str(t.get("open_time") or "").replace("/", " ")
                if o_ts > 0 and (oldest_ts is None or o_ts < oldest_ts):
                    oldest_ts = o_ts
                    oldest_date = o_date

    total_today = tp_today + stop_today + open_today
    diff_units = round(daily_net_pnl / 100.0, 2)
    if diff_units > 0:
        val_str = str(int(diff_units)) if float(diff_units).is_integer() else f"{diff_units:g}"
        diff_str = f"tp {val_str}"
    elif diff_units < 0:
        abs_u = abs(diff_units)
        val_str = str(int(abs_u)) if float(abs_u).is_integer() else f"{abs_u:g}"
        diff_str = f"stop {val_str}"
    else:
        diff_str = "0"

    bot_state = "متوقف" if t_data.get("bot_paused") else "فعال"
    msg = (
        f"وضعیت ربات: {bot_state}\n"
        f"تعداد معاملات امروز تا این لحظه {total_today}\n"
        f"tp {tp_today} stop {stop_today} خروجی {diff_str} ({_pnl_text(daily_net_pnl)})\n"
        f"open {open_today} {_pnl_text(open_today_pnl)}\n"
    )

    if open_past > 0:
        elapsed_str = ""
        if oldest_ts:
            diff_sec = max(0, int(now_iran.timestamp() - oldest_ts))
            days = diff_sec // 86400
            hours = (diff_sec % 86400) // 3600
            elapsed_str = f" {days} روز و {hours} ساعت"
        msg += f"تعداد معاملات باز روزهای گذشته {open_past} {_pnl_text(open_past_pnl)} قدیمی ترین {oldest_date}{elapsed_str}"
    else:
        msg += "تعداد معاملات باز روزهای گذشته 0"

    return msg

def close_all_open_trades(prices, stats_data):
    t_data = load_trades_data()
    trades = t_data.get("trades", [])
    now_iran = datetime.utcnow() + timedelta(hours=3, minutes=30)
    today_str = jdatetime.datetime.fromgregorian(datetime=now_iran).strftime('%Y/%m/%d')
    now_ts = int(now_iran.timestamp())

    closed_count = 0
    for t in trades:
        if t.get("status") == "OPEN":
            sym = str(t.get("symbol") or "").lower().replace("_usdt", "").replace("usdt", "")
            cur_price = prices.get(sym) or stats_data.get(sym, {}).get("lastPrice", 0) or float(t.get("entry") or 0)
            entry = float(t.get("entry") or 0)
            lev = float(t.get("leverage") or 7)
            pnl = round(((entry - cur_price) / entry) * 100 * lev, 2) if entry > 0 else 0.0

            t["status"] = "closed"
            t["close_reason"] = "manual_close_all"
            t["close_time"] = today_str
            t["close_timestamp"] = now_ts
            t["close_price"] = cur_price
            t["pnl"] = pnl
            closed_count += 1

    save_trades_data(t_data)
    return closed_count

def notify_owner_partner_action(action_title, username="", extra_line=""):
    now_iran = datetime.utcnow() + timedelta(hours=3, minutes=30)
    shamsi_now = jdatetime.datetime.fromgregorian(datetime=now_iran).strftime('%Y/%m/%d')
    time_now = now_iran.strftime('%H:%M')
    who = f"@{username}" if username else "شریک شما"
    msg = (
        f"🔔 اطلاع‌رسانی مدیریت ربات\n"
        f"شریک شما ({who}) گزینه «{action_title}» را تایید و اجرا کرد."
    )
    if extra_line:
        msg += f"\n{extra_line}"
    msg += f"\nزمان: {shamsi_now} ساعت {time_now}"
    send_message(PERSONAL_ID, msg)

def main():
    current_stage = "بخش بارگذاری اولیه اطلاعات (load data)"
    try:
        data = {"last_update_id": 0, "alerts": [], "alert_counter": 0}
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        data.update(loaded)
            except Exception:
                pass
        
        current_stage = "بخش دریافت داده‌های بازار (get_market_data)"
        prices, stats_data = get_market_data()

        current_stage = "بخش پردازش پیام‌های تلگرام (get_updates)"
        last_id = data.get("last_update_id", 0)
        updates = get_updates(offset=last_id + 1)
        
        max_id = last_id
        for update in updates:
            update_id = update.get("update_id", 0)
            if update_id > max_id:
                max_id = update_id
            
            message = update.get("message", {})
            chat_id = message.get("chat", {}).get("id")
            username = str(message.get("from", {}).get("username") or message.get("chat", {}).get("username") or "").strip().lower().lstrip("@")
            text = message.get("text", "").strip().lower()
            
            if not text or not chat_id:
                continue

            is_admin = (str(chat_id) in ADMIN_IDS) or (username in ADMIN_USERNAMES)
            kb_rows = [
                [{"text": "قیمت لحظه ای 💰"}],
                [{"text": "حال بازار 📊"}],
                [{"text": "بیشترین رشد و افت 📈📉"}],
                [{"text": "هشدار قیمتی 🔔"}],
                [{"text": "لیست هشدارهای قیمتی 📝"}],
                [{"text": "چارت 📊"}]
            ]
            if is_admin:
                kb_rows.extend([
                    [{"text": "وضعیت معاملات"}],
                    [{"text": "توقف ربات"}],
                    [{"text": "شروع مجدد"}],
                    [{"text": "بستن تمام معاملات"}]
                ])
            keyboard = {"keyboard": kb_rows, "resize_keyboard": True}

            if is_admin and text in ["وضعیت معاملات", "توقف ربات", "شروع مجدد", "بستن تمام معاملات", "تایید توقف ربات", "تایید شروع مجدد", "تایید بستن تمام معاملات", "انصراف"]:
                if text == "وضعیت معاملات":
                    send_message(chat_id, get_trades_status_message(prices, stats_data), keyboard)
                    continue

                elif text == "توقف ربات":
                    confirm_kb = {"keyboard": [[{"text": "تایید توقف ربات"}], [{"text": "انصراف"}]], "resize_keyboard": True}
                    send_message(chat_id, "آیا از توقف ربات مطمئن هستید؟ هیچ معامله جدیدی باز نمی‌شود و فقط معاملات باز مدیریت می‌شوند.", confirm_kb)
                    continue

                elif text == "تایید توقف ربات":
                    t_data = load_trades_data()
                    t_data["bot_paused"] = True
                    save_trades_data(t_data)
                    send_message(chat_id, "ربات متوقف شد. معاملات باز تا رسیدن به تی‌پی یا استاپ مدیریت می‌شوند.", keyboard)
                    if str(chat_id) != str(PERSONAL_ID):
                        notify_owner_partner_action("توقف ربات", username)
                    continue

                elif text == "شروع مجدد":
                    confirm_kb = {"keyboard": [[{"text": "تایید شروع مجدد"}], [{"text": "انصراف"}]], "resize_keyboard": True}
                    send_message(chat_id, "آیا از شروع مجدد ربات مطمئن هستید؟", confirm_kb)
                    continue

                elif text == "تایید شروع مجدد":
                    t_data = load_trades_data()
                    t_data["bot_paused"] = False
                    save_trades_data(t_data)
                    send_message(chat_id, "ربات فعال شد و چرخه معاملات به حالت عادی برگشت.", keyboard)
                    if str(chat_id) != str(PERSONAL_ID):
                        notify_owner_partner_action("شروع مجدد", username)
                    continue

                elif text == "بستن تمام معاملات":
                    confirm_kb = {"keyboard": [[{"text": "تایید بستن تمام معاملات"}], [{"text": "انصراف"}]], "resize_keyboard": True}
                    send_message(chat_id, "آیا از بستن تمام معاملات باز امروز و روزهای گذشته مطمئن هستید؟", confirm_kb)
                    continue

                elif text == "تایید بستن تمام معاملات":
                    closed_n = close_all_open_trades(prices, stats_data)
                    send_message(chat_id, f"تمام معاملات باز بسته شد. تعداد: {closed_n}", keyboard)
                    if str(chat_id) != str(PERSONAL_ID):
                        notify_owner_partner_action("بستن تمام معاملات", username, f"تعداد معاملات بسته‌شده: {closed_n}")
                    continue

                elif text == "انصراف":
                    send_message(chat_id, "عملیات لغو شد.", keyboard)
                    continue

            if text == "/start":
                msg = (
                    "سلام! به دستیار حال بازار و هشدار قیمت خوش آمدید.\n"
                    "برای دریافت قیمت لحظه‌ای، فقط نام ارز را به تنهایی بفرستید (مثلا xrp یا btc)."
                )
                send_message(chat_id, msg, keyboard)
                
            elif text in ["قیمت لحظه ای 💰", "قیمت لحظه ای"]:
                msg = "لطفا نام ارز مورد نظر را بنویسید (مثلاً xrp):"
                force_reply_markup = {"force_reply": True, "input_field_placeholder": "xrp"}
                send_message(chat_id, msg, force_reply_markup)
                
            elif text in ["حال بازار 📊", "حال بازار"]:
                if not stats_data:
                    send_message(chat_id, "متاسفانه دریافت اطلاعات بازار با مشکل مواجه شد.", keyboard)
                    continue
                
                up_count, down_count, covered = get_true_24h_counts(stats_data, data)
                if (up_count + down_count) == 0:
                    up_count, down_count, covered = get_true_24h_counts(stats_data, data, force=True)

                if (up_count + down_count) == 0:
                    send_message(chat_id, "دریافت قیمت‌ها انجام نشد. لطفاً چند لحظه بعد دوباره بزنید.", keyboard)
                    continue

                total = up_count + down_count
                if total > 0:
                    trend = build_market_status_line(up_count, down_count)
                    if trend:
                        now_iran = datetime.utcnow() + timedelta(hours=3, minutes=30)
                        shamsi_now = jdatetime.datetime.fromgregorian(datetime=now_iran).strftime('%Y/%m/%d')
                        hour_now = f"{now_iran.hour:02d} : 00"
                        msg = (
                            f"حال بازار {trend}\n"
                            f"تعداد ارزهای مثبت {up_count}\n"
                            f"تعداد ارزهای منفی {down_count}\n\n"
                            f"تاریخ {shamsi_now} ساعت {hour_now}"
                        )
                        send_message(chat_id, msg, keyboard)
                    
            elif text in ["بیشترین رشد و افت 📈📉", "بیشترین رشد و افت", "بیشترین رشد", "بیشترین افت"]:
                if not stats_data:
                    send_message(chat_id, "متاسفانه دریافت اطلاعات بازار با مشکل مواجه شد.", keyboard)
                    continue
                
                sorted_by_growth = sorted(stats_data.items(), key=lambda x: x[1].get("growth", 0), reverse=True)
                top_20 = sorted_by_growth[:20]
                
                top_lines = []
                for sym, item in top_20:
                    g = int(round(item.get("growth", 0)))
                    c = int(round(item.get("dayChange", 0)))
                    c_sign = "+" if c > 0 else ""
                    top_lines.append(f"{sym} +{g} % درصد تابلو {c_sign}{c} %")
                top_msg = "\n".join(top_lines)
                
                sorted_by_drop = sorted(stats_data.items(), key=lambda x: x[1].get("dayChange", 0))
                bottom_10 = sorted_by_drop[:10]
                
                bottom_lines = []
                for sym, item in bottom_10:
                    g = int(round(item.get("growth", 0)))
                    c = int(round(item.get("dayChange", 0)))
                    c_sign = "+" if c > 0 else ""
                    bottom_lines.append(f"{sym} +{g} % درصد تابلو {c_sign}{c} %")
                bottom_msg = "\n".join(bottom_lines)

                msg = f"بیشترین رشد:\n{top_msg}\n\nبیشترین افت:\n{bottom_msg}"
                send_message(chat_id, msg, keyboard)
                
            elif text in ["هشدار قیمتی 🔔", "هشدار قیمتی", "هشدار قیمت 🔔"]:
                msg = (
                    "لطفا نام ارز، نشانه متنی، قیمت tp و قیمت stop را وارد نمایید.\n"
                    "(قیمت ورود به صورت خودکار برابر با قیمت لحظه‌ای بازار ثبت می‌شود)\n\n"
                    "مثال‌ها:\n"
                    "xrp 2.51 0.4\n"
                    "xrp فروش اهرم 7 2.51 0.4\n"
                    "btc لانگ اهرم 10 98000 91000"
                )
                force_reply_markup = {"force_reply": True, "input_field_placeholder": "xrp فروش اهرم 7 2.51 0.4"}
                send_message(chat_id, msg, force_reply_markup)
                
            elif text in ["لیست هشدارهای قیمتی 📝", "لیست هشدارها 📝", "لیست"]:
                my_alerts = [a for a in data.get("alerts", []) if str(a.get("chat_id")) == str(chat_id)]
                if not my_alerts:
                    send_message(chat_id, "شما هیچ هشدار فعالی ندارید.", keyboard)
                else:
                    my_alerts = my_alerts[::-1]
                    msg = f"تعداد هشدارهای فعال: {len(my_alerts)}\n\n"
                    for i, a in enumerate(my_alerts, 1):
                        sym = a['symbol'].lower()
                        tag = a.get('tag', '')
                        tag_display = str(tag).strip() if tag and not str(tag).replace('.', '').isdigit() else "ندارد"
                        
                        close_price = prices.get(sym) or stats_data.get(sym, {}).get("lastPrice", 0)
                        
                        entry = 0.0
                        try:
                            entry = float(a.get("entry", 0) or 0)
                        except Exception:
                            pass
                        if entry == 0 and tag and str(tag).replace('.', '').isdigit():
                            try:
                                entry = float(tag)
                            except Exception:
                                pass
                            
                        if close_price == 0:
                            close_price = entry if entry > 0 else 0

                        trade_type = a.get('trade_type', '')
                        is_short = (trade_type == 'short')
                        tp_val = float(a.get('tp', 0) or 0)
                        stop_val = float(a.get('stop', 0) or 0)
                        if not trade_type:
                            if entry > 0:
                                if tp_val > 0 and tp_val < entry:
                                    is_short = True
                                elif stop_val > 0 and stop_val > entry:
                                    is_short = True
                                elif tp_val > 0 and tp_val > entry:
                                    is_short = False
                                elif stop_val > 0 and stop_val < entry:
                                    is_short = False
                            if not is_short and any(k in str(tag).lower() for k in ['شورت', 'فروش', 'short', 'sell', 'مثبت']):
                                is_short = True
                            
                        leverage = int(a.get("leverage") or 7)
                        if leverage == 1:
                            leverage = 7
                        diff_pct = 0.0
                        if entry > 0 and close_price > 0:
                            if is_short:
                                diff_pct = round(((entry - close_price) / entry) * 100 * leverage, 2)
                            else:
                                diff_pct = round(((close_price - entry) / entry) * 100 * leverage, 2)
                        
                        abs_diff = abs(diff_pct)
                        if abs_diff == int(abs_diff):
                            diff_val_str = str(int(abs_diff))
                        else:
                            diff_val_str = f"{abs_diff:.2f}".rstrip('0').rstrip('.')

                        if diff_pct > 0:
                            pnl_str = f"سود + {diff_val_str}٪"
                        elif diff_pct < 0:
                            pnl_str = f"ضرر - {diff_val_str}٪"
                        else:
                            pnl_str = "سود + 0٪"
                        
                        msg += (
                            f"{i}- نام: {sym}  نشانه: {tag_display}\n"
                            f"قیمت: {fmt_price(close_price)}  entri: {fmt_price(entry)}\n"
                            f"تیپی: {fmt_price(a['tp'])}  استاپ: {fmt_price(a['stop'])}\n"
                            f"{pnl_str}\n\n"
                        )
                    
                    msg += "راهنمای حذف:\n"
                    msg += "برای حذف کامل عدد 11 و برای حذف یک ارز عدد 1 به همراه نام ارز را وارد نمایید.\n"
                    msg += "مثال:\n"
                    msg += "11 (حذف کل لیست)\n"
                    msg += "1 btc (حذف فقط ارز btc)"
                    send_message(chat_id, msg, keyboard)

            elif text == "11" or (text.startswith("حذف") and "11" in text):
                count_deleted = len([a for a in data.get("alerts", []) if str(a.get("chat_id")) == str(chat_id)])
                if count_deleted > 0:
                    data["alerts"] = [a for a in data.get("alerts", []) if str(a.get("chat_id")) != str(chat_id)]
                    send_message(chat_id, "کل لیست هشدارهای شما با موفقیت حذف شد.", keyboard)
                else:
                    send_message(chat_id, "شما هیچ هشدار فعالی در لیست ندارید.", keyboard)

            elif (text.startswith("1 ") or text.startswith("1-") or (len(text.split()) == 2 and text.split()[0] == "1") or (text.startswith("1") and len(text) > 2 and text[1:].isalpha())):
                parts = text.replace("-", " ").strip().split()
                if len(parts) >= 2 and parts[0] == "1":
                    target_sym = parts[1].lower().replace("_usdt", "").replace("usdt", "")
                elif text.startswith("1") and len(text) > 1:
                    target_sym = text[1:].strip().lower().replace("_usdt", "").replace("usdt", "")
                else:
                    target_sym = ""
                    
                if target_sym:
                    count_deleted = len([a for a in data.get("alerts", []) if str(a.get("chat_id")) == str(chat_id) and a.get("symbol", "").lower() == target_sym])
                    if count_deleted > 0:
                        data["alerts"] = [a for a in data.get("alerts", []) if not (str(a.get("chat_id")) == str(chat_id) and a.get("symbol", "").lower() == target_sym)]
                        send_message(chat_id, f"هشدار ارز {target_sym.upper()} با موفقیت حذف شد.", keyboard)
                    else:
                        send_message(chat_id, f"هشداری برای ارز {target_sym.upper()} در لیست شما پیدا نشد.", keyboard)

            elif text in ["چارت 📊", "چارت", "chart"]:
                guide_msg = (
                    "برای دریافت چارت، 4 بخش زیر را با فاصله وارد نمایید:\n\n"
                    "1 نام ارز\n"
                    "2 تایم فریم (15 ، 30 ، 1 ، 2 ، 4)\n"
                    "3 قیمت مد نظر (مبدأ)\n"
                    "4 کد 0 برای کمترین قیمت یا 9 برای بیشترین قیمت\n\n"
                    "سیستم به طور خودکار از قیمت مبدأ تا زمان فعلی کندل‌ها را خروجی می‌دهد.\n\n"
                    "مثال:\n"
                    "btc 1 65000 0\n"
                    "eth 4 2500 9"
                )
                force_reply_markup = {"force_reply": True, "input_field_placeholder": "btc 1 65000 0"}
                send_message(chat_id, guide_msg, force_reply_markup)

            elif check_is_chart(text, message):
                parts = text.replace("چارت", "").replace(",", " ").strip().split()
                if len(parts) == 4:
                    chart_res = process_chart_request(parts[0], parts[1], parts[2], parts[3])
                    send_message(chat_id, chart_res, keyboard)
                else:
                    send_message(chat_id, "فرمت دستور چارت اشتباه است! لطفاً به این شکل بفرستید:\nbtc 1 65000 0", keyboard)

            elif text.startswith("هشدار") or (
                ("قیمت tp" in message.get("reply_to_message", {}).get("text", "") or "قیمت ورود" in message.get("reply_to_message", {}).get("text", ""))
                and not check_is_chart(text, message)
            ) or (
                len(text.replace("هشدار", "").replace(",", " ").strip().split()) >= 3
                and any(char.isdigit() for char in text)
                and not check_is_chart(text, message)
            ):

                raw = text.replace("هشدار", "").replace(",", " ").strip()
                persian_digits = '۰۱۲۳۴۵۶۷۸۹'
                for idx_p, d in enumerate(persian_digits):
                    raw = raw.replace(d, str(idx_p))

                parts = raw.split()
                sym = parts[0].lower().replace("_usdt", "").replace("usdt", "")
                tag = ""
                entry = 0.0
                tp = 0.0
                stop = 0.0
                leverage = 7
                valid = False

                lev_match = re.search(r'اهرم\s*(\d+)', raw)
                if lev_match:
                    try:
                        leverage = int(lev_match.group(1))
                    except Exception:
                        leverage = 7

                try:
                    stop = float(parts[-1])
                    tp = float(parts[-2])
                    tag_parts = parts[1:-2]
                    tag = " ".join(tag_parts).strip()
                    valid = True
                except (ValueError, IndexError):
                    try:
                        tp = float(parts[-1])
                        stop = 0.0
                        tag_parts = parts[1:-1]
                        tag = " ".join(tag_parts).strip()
                        valid = True
                    except (ValueError, IndexError):
                        valid = False

                if valid:
                    if sym in prices:
                        if "alerts" not in data:
                            data["alerts"] = []

                        entry = float(prices.get(sym, 0))

                        if tp < entry:
                            trade_type = "short"
                        else:
                            trade_type = "long"

                        data["alert_counter"] = data.get("alert_counter", 0) + 1
                        alert_num = data["alert_counter"]

                        data["alerts"].append({
                            "symbol": sym,
                            "tag": tag,
                            "entry": entry,
                            "tp": tp,
                            "stop": stop,
                            "trade_type": trade_type,
                            "leverage": leverage,
                            "alert_num": alert_num,
                            "chat_id": chat_id,
                            "created_at": int(datetime.utcnow().timestamp())
                        })
                        tag_display = tag if tag else "بدون نشانه"
                        type_display = "شورت (فروش)" if trade_type == "short" else "لانگ (خرید)"
                        confirm_msg = (
                            f"✅ هشدار با موفقیت ثبت شد!\n\n"
                            f"نام: {sym.upper()}  نوع: {type_display}\n"
                            f"نشانه: {tag_display}\n"
                            f"entri: {fmt_price(entry)}\n"
                            f"تیپی: {fmt_price(tp)}  استاپ: {fmt_price(stop)}"
                        )
                        send_message(chat_id, confirm_msg, keyboard)
                    else:
                        send_message(chat_id, f"ارز {sym.upper()} در بازار فیوچرز تتری توبیت پیدا نشد! لطفا نام ارز را صحیح بنویسید.", keyboard)
                else:
                    send_message(chat_id, "فرمت اشتباه است! حداقل باید نام ارز و دو قیمت (tp و stop) وارد شود.\nمثال:\nxrp 2.51 0.4", keyboard)
                    
            else:
                sym = text.replace('usdt', '').strip()
                if sym in stats_data:
                    info = stats_data[sym]
                    day_change = round(info["dayChange"], 2)
                    growth = round(info.get("growth", 0), 2)
                    day_low = info["dayLow"]
                    day_high = info["dayHigh"]
                    price_now = info["lastPrice"]
                    vol_str = format_volume(info.get("amount24", 0))
                    
                    sign = "+" if day_change > 0 else ""
                    msg = (
                        f"نام {sym}\n"
                        f"قیمت {fmt_price(price_now)}\n"
                        f"میزان رشد +{growth} % درصد تابلو {sign}{day_change} %\n"
                        f"کمترین قیمت {fmt_price(day_low)}\n"
                        f"بیشترین قیمت {fmt_price(day_high)}\n"
                        f"حجم {vol_str}"
                    )
                    send_message(chat_id, msg, keyboard)
                else:
                    send_message(chat_id, "دستور یا نام ارز پیدا نشد.\nبرای دیدن لیست دکمه‌ها /start را بفرستید.", keyboard)

        if max_id > last_id:
            data["last_update_id"] = max_id
            try:
                requests.get(f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates", params={"offset": max_id + 1, "limit": 1}, timeout=10)
            except Exception:
                pass

        current_stage = "بخش بررسی و پایش هشدارهای فعال (Check Active Alerts)"
        remaining_alerts = []
        for alert in data.get("alerts", []):
            sym = alert.get("symbol", "")
            current_price = prices.get(sym)
            
            if not current_price:
                remaining_alerts.append(alert)
                continue
                
            entry_price = float(alert.get("entry", 0) or 0)
            tp_price = float(alert.get("tp", 0) or 0)
            stop_price = float(alert.get("stop", 0) or 0)
            trade_type = alert.get("trade_type", "")
            
            is_short = (trade_type == "short")
            if not trade_type:
                if tp_price > 0 and entry_price > 0:
                    is_short = (tp_price < entry_price)
                elif stop_price > 0 and entry_price > 0:
                    is_short = (stop_price > entry_price)
                elif any(k in str(alert.get("tag", "")).lower() for k in ["شورت", "فروش", "short", "sell", "مثبت"]):
                    is_short = True
                else:
                    is_short = False

            triggered = False
            triggered_type = ""
            trigger_price = 0
            
            if is_short:
                if tp_price > 0 and current_price <= tp_price:
                    triggered = True
                    triggered_type = "tp"
                    trigger_price = tp_price
                elif stop_price > 0 and current_price >= stop_price:
                    triggered = True
                    triggered_type = "stop"
                    trigger_price = stop_price
            else:
                if tp_price > 0 and current_price >= tp_price:
                    triggered = True
                    triggered_type = "tp"
                    trigger_price = tp_price
                elif stop_price > 0 and current_price <= stop_price:
                    triggered = True
                    triggered_type = "stop"
                    trigger_price = stop_price
                
            if triggered:
                leverage = int(alert.get("leverage") or 7)
                if leverage == 1:
                    leverage = 7
                
                if entry_price > 0:
                    if is_short:
                        pnl_pct = ((entry_price - trigger_price) / entry_price) * leverage * 100
                    else:
                        pnl_pct = ((trigger_price - entry_price) / entry_price) * leverage * 100
                    pnl_pct_rounded = round(abs(pnl_pct))
                    if pnl_pct >= 0:
                        pnl_label = f"سود + {pnl_pct_rounded}٪"
                    else:
                        pnl_label = f"ضرر - {pnl_pct_rounded}٪"
                else:
                    pnl_label = ""

                pnl_text = f" : {pnl_label}" if pnl_label else ""
                tag_part = f" {alert.get('tag')}" if alert.get("tag") else ""
                msg_alert = (
                    f"نام {sym.lower()}{tag_part}"
                    f" entri {fmt_price(entry_price)}"
                    f" {triggered_type} {fmt_price(trigger_price)}"
                    f"{pnl_text}"
                )
                send_message(ALERT_CHANNEL, msg_alert)
                send_message(alert["chat_id"], f"هشدار فعال شد:\n{msg_alert}")
            else:
                remaining_alerts.append(alert)
                
        data["alerts"] = remaining_alerts

        # --- بخش گزارش ساعتی راس هر ساعت حال بازار به کانال مربوطه ---
        current_stage = "بخش ارسال گزارش ساعتی حال بازار (Hourly Market Status Report)"
        iran_time = datetime.utcnow() + timedelta(hours=3, minutes=30)
        today_str = jdatetime.datetime.fromgregorian(datetime=iran_time).strftime('%Y/%m/%d')
        current_hour = iran_time.hour
        exact_hour_str = f"{current_hour:02d} : 00"

        if current_hour in REPORT_HOURS and stats_data:
            last_report_hour = data.get("last_roshd_report_hour", -1)
            last_report_date = data.get("last_roshd_report_date", "")
            last_main_hour = data.get("last_main_report_hour", -1)
            last_main_date = data.get("last_main_report_date", "")

            already_sent = (
                (last_report_date == today_str and last_report_hour == current_hour)
                or (last_main_date == today_str and last_main_hour == current_hour)
            )

            if not already_sent:
                up_count, down_count, _ = get_true_24h_counts(stats_data, data)
                if (up_count + down_count) == 0:
                    up_count, down_count, _ = get_true_24h_counts(stats_data, data, force=True)

                if (up_count + down_count) > 0:
                    market_trend = build_market_status_line(up_count, down_count)
                    if market_trend:
                        hourly_msg = (
                            f"حال بازار {market_trend}\n"
                            f"تعداد ارزهای مثبت {up_count}\n"
                            f"تعداد ارزهای منفی {down_count}\n\n"
                            f"تاریخ {today_str} ساعت {exact_hour_str}"
                        )
                        if send_hourly_report_to_all(hourly_msg):
                            data["last_roshd_report_hour"] = current_hour
                            data["last_roshd_report_date"] = today_str
                            data["last_main_report_hour"] = current_hour
                            data["last_main_report_date"] = today_str
                        else:
                            send_error_to_channels(
                                "Telegram Send Failed (Hourly Haal Bazaar)",
                                f"ارسال گزارش ساعتی حال بازار به کانال {CHANNEL_REPORT_MAIN} ناموفق بود. بررسی کنید ربات در کانال ادمین باشد و توکن معتبر باشد.",
                                stage_hint=current_stage
                            )

        current_stage = "بخش ذخیره نهایی اطلاعات در فایل (save data)"
        try:
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Error saving data: {e}")

    except Exception as e:
        tb_str = traceback.format_exc()
        print(f"Error occurred:\n{tb_str}")
        send_error_to_channels(str(e), tb_str, stage_hint=current_stage)
        raise

if __name__ == "__main__":
    main()