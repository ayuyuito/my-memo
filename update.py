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
# 天気（緯度, 経度） 鶴岡, 尾花沢の順
CITIES = [(38.73, 139.83), (38.60, 140.41)]

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

result = []
for code, name in STOCKS:
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{code}?range=1d&interval=1m"
    data = get(url)["chart"]["result"][0]
    meta = data["meta"]
    closes = data["indicators"]["quote"][0].get("close", [])
    times = data.get("timestamp", [])
    price = meta["regularMarketPrice"]
    prev = meta["chartPreviousClose"]
    result.append({"name": name, "price": round(price, 2),
                   "change": round(price - prev, 2),
                   "percent": round((price - prev) / prev * 100, 2),
                   "chart": [[t, round(v, 2)] for t, v in zip(times, closes) if v is not None]})

weather = []
for lat, lon in CITIES:
    try:
        url = f"https://api.open-meteo.com/v1/forecast?current_weather=true&latitude={lat}&longitude={lon}"
        weather.append(get(url)["current_weather"])
    except Exception as e:
        print("天気の取得に失敗:", e)
        weather.append(None)

now = datetime.now(timezone(timedelta(hours=9))).strftime("%m/%d %H:%M")
with open("stocks.json", "w", encoding="utf-8") as f:
    json.dump({"updated": now, "stocks": result, "weather": weather}, f, ensure_ascii=False)