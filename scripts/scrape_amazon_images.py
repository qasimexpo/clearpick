import json
import re
import requests

ASINS = ["B08QQ59L7D", "B07DCRDM4H", "B00MRK2WIQ", "B07H2VLC9C"]

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; SM-G973F) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
    "Accept": "text/html,application/xhtml+xml",
    "Accept-Language": "en-US,en;q=0.9",
})

for asin in ASINS:
    url = f"https://www.amazon.com/dp/{asin}"
    r = session.get(url, timeout=20)
    text = r.text
    print(asin, "len", len(text))

    patterns = [
        r'"hiRes":"(https://[^"]+)"',
        r'"large":"(https://m\.media-amazon\.com/images/I/[^"]+)"',
        r'data-old-hires="([^"]+)"',
        r'class="a-dynamic-image"[^>]+data-a-dynamic-image="(\{[^"]+\})"',
    ]
    found = False
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            val = m.group(1)
            if val.startswith("{"):
                try:
                    d = json.loads(val.replace("&quot;", '"'))
                    val = max(d.keys(), key=lambda k: int(re.search(r"(\d+)", k).group(1)) if re.search(r"(\d+)", k) else 0)
                except Exception:
                    continue
            val = val.replace("\\u002F", "/")
            img = session.get(val, timeout=10)
            print("  ", len(img.content), val[:90])
            found = True
            break
    if not found:
        print("  no image")
