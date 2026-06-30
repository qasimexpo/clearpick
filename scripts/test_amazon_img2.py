import re
import requests

ASIN = "B08QQ59L7D"
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
})

tests = [
    f"https://ws-na.amazon-adsystem.com/widgets/q?ServiceVersion=20070822&MarketPlace=US&ASIN={ASIN}&Template=Image&IS2=1",
    f"https://www.amazon.com/gp/product/images/{ASIN}",
    f"https://m.media-amazon.com/images/P/{ASIN}.jpg",
]

for url in tests:
    try:
        r = session.get(url, timeout=15, allow_redirects=True)
        print("---", url[:80])
        print("status", r.status_code, "len", len(r.content), "type", r.headers.get("content-type", "")[:40])
        if "image" in r.headers.get("content-type", ""):
            print("IMAGE OK", len(r.content))
        imgs = re.findall(r"https://m\.media-amazon\.com/images/I/[A-Za-z0-9+_.-]+", r.text[:50000] if r.text else "")
        if imgs:
            print("found imgs", imgs[:2])
    except Exception as e:
        print("err", e)
