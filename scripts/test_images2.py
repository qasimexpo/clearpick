import requests

ASIN = "B08QQ59L7D"
session = requests.Session()
session.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0.0.0",
        "Referer": "https://www.amazon.com/",
        "Accept": "image/*,*/*;q=0.8",
    }
)

urls = [
    f"https://images-na.ssl-images-amazon.com/images/P/{ASIN}.09._SX300_SY300_.jpg",
    f"https://images-na.ssl-images-amazon.com/images/P/{ASIN}.01._SX300_SY300_.jpg",
    f"https://images-na.ssl-images-amazon.com/images/P/{ASIN}.MAIN._SX300_SY300_.jpg",
    "https://m.media-amazon.com/images/I/71Xx8H8V5aL._AC_SL1500_.jpg",
]

for u in urls:
    r = session.get(u, timeout=10)
    print(r.status_code, len(r.content), u.split("/")[-1][:40])
