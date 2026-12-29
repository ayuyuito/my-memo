import json, urllib.request
from datetime import datetime, timezone, timedelta

# 表示する銘柄（コード, 表示名）
STOCKS = [
    ("GC=F", "金"),
    ("^GSPC", "S&P500"),
    ("^IXIC", "NASDAQ"),
    ("JPY=X", "ドル円"),
    ("CL=F", "原油(WTI)"),
]

result = []
for code, name in STOCKS:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{code}?range=1d&interval=1m"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        data = json.load(res)["chart"]["result"][0]
    meta = data["meta"]
    closes = data["indicators"]["quote"][0].get("close", [])
    times = data.get("timestamp", [])
    price = meta["regularMarketPrice"]
    prev = meta["chartPreviousClose"]
    result.append({"name": name, "price": round(price, 2),
                   "change": round(price - prev, 2),
                   "percent": round((price - prev) / prev * 100, 2),
                   "chart": [[t, round(v, 2)] for t, v in zip(times, closes) if v is not None]})

now = datetime.now(timezone(timedelta(hours=9))).strftime("%m/%d %H:%M")
with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump({"updated": now, "stocks": result}, f, ensure_ascii=False)