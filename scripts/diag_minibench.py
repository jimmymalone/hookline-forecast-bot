"""Print MiniBench question timing and whether this bot forecast each one."""
import os, json, urllib.request
from collections import Counter

TOKEN = os.environ["METACULUS_TOKEN"]
H = {"Authorization": f"Token {TOKEN}", "User-Agent": "hookline-bot-diag"}

def get(url):
    import time, urllib.error
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H)) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, "retry", i, e.headers.get("Retry-After"))
            time.sleep(int(e.headers.get("Retry-After") or 0) or 15 * (i + 1))
    raise SystemExit("gave up")

rows, url = [], "https://www.metaculus.com/api/posts/?tournaments=minibench&limit=100&with_cp=false"
while url:
    d = get(url)
    for p in d["results"]:
        q = p.get("question") or {}
        mine = q.get("my_forecasts") or {}
        has = bool(mine.get("latest")) if isinstance(mine, dict) else bool(mine)
        rows.append((q.get("open_time") or p.get("open_time"), q.get("scheduled_close_time") or p.get("scheduled_close_time"), p.get("status"), has, p["id"]))
    url = d.get("next")
rows.sort(key=lambda r: r[0] or "")
print("total", len(rows), "forecast_by_us", sum(r[3] for r in rows), Counter(r[2] for r in rows))
for r in rows:
    print(f"open={r[0]} close={r[1]} status={r[2]} ours={r[3]} id={r[4]}")
