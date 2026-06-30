import json
import re
import requests

ASINS = ["B08QQ59L7D", "B07DCRDM4H", "B00MRK2WIQ"]

session = requests.Session()
session.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
)

for asin in ASINS:
    url = f"https://www.amazon.com/dp/{asin}"
    r = session.get(url, timeout=20)
    print(asin, "status", r.status_code, "len", len(r.text))

    # og:image
    og = re.search(r'property="og:image"\s+content="([^"]+)"', r.text)
    if og:
        img = og.group(1)
        size = session.get(img, timeout=10)
        print("  og:", size.status_code, len(size.content), img[:80])
        continue

    # colorImages JSON blob
    m = re.search(r"'colorImages':\s*(\{.*?\})\s*,\s*'colorToAsin'", r.text, re.DOTALL)
    if m:
        print("  colorImages found", len(m.group(1)))
        continue

    # landingImage
    m2 = re.search(r'"landingImageUrl"\s*:\s*"([^"]+)"', r.text)
    if m2:
        img = m2.group(1).replace("\\u002F", "/")
        size = session.get(img, timeout=10)
        print("  landing:", size.status_code, len(size.content), img[:80])
        continue

    print("  no image found")
