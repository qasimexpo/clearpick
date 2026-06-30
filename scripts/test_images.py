import re
import requests

asin = "B08QQ59L7D"
patterns = [
    f"https://images-na.ssl-images-amazon.com/images/P/{asin}.01.L.jpg",
    f"https://images-na.ssl-images-amazon.com/images/P/{asin}.01._SL500_.jpg",
    f"https://images-na.ssl-images-amazon.com/images/P/{asin}.MAIN._SL500_.jpg",
    f"https://m.media-amazon.com/images/P/{asin}.01._SL500_.jpg",
]

for url in patterns:
    r = requests.get(url, timeout=10)
    print(r.status_code, len(r.content), url)

r = requests.get(
    f"https://www.amazon.com/dp/{asin}",
    headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"},
    timeout=15,
)
imgs = re.findall(r"https://m\.media-amazon\.com/images/I/[A-Za-z0-9+_.-]+", r.text)
print("page imgs", len(set(imgs)))
for u in list(dict.fromkeys(imgs))[:3]:
    rr = requests.get(u + "._SL500_.jpg", timeout=10)
    print(rr.status_code, len(rr.content), u[:60])
