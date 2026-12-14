#!/usr/bin/env python3
"""全球指数平台数据管道: full=日线历史+快照, quotes=仅快照"""
import argparse, json, os, time, datetime as dt

ASSETS = [
    ("^GSPC",  "spx",   "标普500",       "美股", "USD"),
    ("^NDX",   "ndx",   "纳斯达克100",   "美股", "USD"),
    ("^DJI",   "dji",   "道琼斯工业",    "美股", "USD"),
    ("^RUT",   "rut",   "罗素2000",      "美股", "USD"),
    ("^VIX",   "vix",   "VIX波动率",     "情绪", "USD"),
    ("^HSI",   "hsi",   "恒生指数",      "港股", "HKD"),
    ("^HSTECH","hstech","恒生科技",      "港股", "HKD"),
    ("^N225",  "n225",  "日经225",       "日股", "JPY"),
    ("^GDAXI", "dax",   "德国DAX",       "欧洲", "EUR"),
    ("^FTSE",  "ftse",  "英国富时100",   "欧洲", "GBP"),
    ("^FCHI",  "cac",   "法国CAC40",     "欧洲", "EUR"),
    ("^STOXX50E","stx", "欧洲斯托克50",  "欧洲", "EUR"),
    ("^FTSEMIB","mib",  "意大利MIB",     "欧洲", "EUR"),
    ("^BFX",   "aex",   "比利时BEL20",   "欧洲", "EUR"),
    ("^SSMI",  "ssmi",  "瑞士SMI",       "欧洲", "CHF"),
    ("^GSPTSE","tsx",   "加拿大TSX",     "美洲", "CAD"),
    ("^BVSP",  "bvp",   "巴西Bovespa",   "美洲", "BRL"),
    ("^KS11",  "ksp",   "韩国KOSPI",     "亚太", "KRW"),
    ("^TWII",  "twi",   "台湾加权",      "亚太", "TWD"),
    ("000001.SS","shc", "上证指数",      "A股",  "CNY"),
    ("399001.SZ","szc", "深证成指",      "A股",  "CNY"),
    ("000300.SS","csi300","沪深300",     "A股",  "CNY"),
    ("^AXJO",  "axj",   "澳洲ASX200",    "亚太", "AUD"),
    ("DX-Y.NYB","dxy",  "美元指数DXY",   "汇率", "USD"),
    ("EURUSD=X","eurusd","欧元/美元",    "汇率", "FX"),
    ("USDJPY=X","usdjpy","美元/日元",    "汇率", "FX"),
    ("CNY=X",  "usdcny","美元/离岸人民币","汇率","FX"),
    ("GBPUSD=X","gbpusd","英镑/美元",    "汇率", "FX"),
    ("AUDUSD=X","audusd","澳元/美元",    "汇率", "FX"),
    ("GC=F",   "gold",  "COMEX黄金",     "商品", "USD"),
    ("SI=F",   "silver","COMEX白银",     "商品", "USD"),
    ("CL=F",   "wti",   "WTI原油",       "商品", "USD"),
    ("^TNX",   "us10y", "美债10年收益率","利率", "USD"),
    ("^IRX",   "us13w", "美债13周收益率","利率", "USD"),
]

def yf_history(symbol, period="10y"):
    import yfinance as yf
    df = yf.download(symbol, period=period, interval="1d", progress=False, auto_adjust=True)
    if df is None or df.empty:
        return None
    df = df.dropna(subset=["Close"])
    dates = [d.strftime("%Y-%m-%d") for d in df.index]
    close = [round(float(v), 4) for v in df["Close"].values]
    return {"dates": dates, "close": close}

def yf_quotes(symbols):
    import yfinance as yf
    out = {}
    for sym, key, *_ in symbols:
        try:
            t = yf.Ticker(sym)
            fi = t.fast_info
            prev = fi.get("previous_close") or fi.get("regularMarketPreviousClose")
            last = fi.get("last_price") or fi.get("regularMarketPrice")
            if last:
                out[key] = {"price": round(float(last), 4), "prev": round(float(prev), 4) if prev else None, "ts": dt.datetime.utcnow().isoformat() + "Z"}
        except Exception as e:
            out[key] = {"error": str(e)[:100]}
        time.sleep(0.3)
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["full", "quotes"], default="quotes")
    ap.add_argument("--out", default="data")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    status = {"mode": args.mode, "ts": dt.datetime.utcnow().isoformat() + "Z", "errors": {}}

    try:
        quotes = yf_quotes(ASSETS)
        with open(os.path.join(args.out, "quotes.json"), "w") as f:
            json.dump({"ts": status["ts"], "quotes": quotes}, f)
    except Exception as e:
        status["errors"]["quotes"] = str(e)[:200]

    if args.mode == "full":
        hist = {}
        for sym, key, *_ in ASSETS:
            try:
                h = yf_history(sym)
                if h and len(h["dates"]) )> 100:
                    hist[key] = h
                else:
                    status["errors"][key] = "empty"
            except Exception as e:
                status["errors"][key] = str(e)[:120]
            time.sleep(0.4)
        with open(os.path.join(args.out, "history.json"), "w") as f:
            json.dump(hist, f, separators=(",", ":"))

    with open(os.path.join(args.out, "status.json"), "w") as f:
        json.dump(status, f, indent=1)
    print(json.dumps(status, indent=1)[:800])

if __name__ == "__main__":
    main()
