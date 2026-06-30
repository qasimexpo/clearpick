"""Product image resolution — local cache, PA-API, or interim placeholders."""
from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path
from urllib.parse import quote

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

PRODUCT_IMAGES_DIR = Path(settings.BASE_DIR) / "static" / "images" / "products"

# Optional manual overrides: ASIN -> Amazon image asset ID (from product page source)
ASIN_IMAGE_IDS: dict[str, str] = {}


def local_image_path(asin: str) -> Path:
    return PRODUCT_IMAGES_DIR / f"{asin}.jpg"


def walmart_image_path(item_id: str) -> Path:
    return PRODUCT_IMAGES_DIR / f"walmart_{item_id}.jpg"


def local_walmart_image_url(item_id: str) -> str | None:
    if item_id and walmart_image_path(item_id).exists():
        return f"/static/images/products/walmart_{item_id}.jpg"
    return None


def local_image_url(asin: str) -> str | None:
    if asin and local_image_path(asin).exists():
        return f"/static/images/products/{asin}.jpg"
    return None


def amazon_cdn_url(image_id: str, size: str = "_AC_SL500_") -> str:
    return f"https://m.media-amazon.com/images/I/{image_id}.{size}.jpg"


def _image_seed(asin: str, product_name: str = "") -> str:
    """Stable unique seed per product (picsum returns different photos per seed)."""
    lower = product_name.lower()
    if any(k in lower for k in ("bottle", "feeding", "nursing", "breast", "burp")):
        topic = "feeding"
    elif any(k in lower for k in ("toy", "block", "walker", "play", "gym", "rattle")):
        topic = "toys"
    elif any(k in lower for k in ("sleep", "swaddle", "sound", "humidifier", "monitor")):
        topic = "sleep"
    elif any(k in lower for k in ("diaper", "bag", "travel", "car seat", "gate")):
        topic = "gear"
    elif any(k in lower for k in ("bath", "shampoo", "rinse")):
        topic = "bath"
    else:
        topic = "baby"
    return f"clearpick-{topic}-{asin}"


def interim_download_url(asin: str, product_name: str = "") -> str:
    """Unique placeholder photo per product until PA-API provides real Amazon images."""
    seed = quote(_image_seed(asin, product_name), safe="")
    return f"https://picsum.photos/seed/{seed}/500/500"


def remote_image_candidates(asin: str, product_name: str = "") -> list[str]:
    urls: list[str] = []
    if asin in ASIN_IMAGE_IDS:
        urls.append(amazon_cdn_url(ASIN_IMAGE_IDS[asin]))
    urls.append(interim_download_url(asin, product_name))
    return urls


def resolve_product_image_url(
    asin: str,
    product_name: str = "",
    *,
    prefer_local: bool = True,
) -> str:
    if prefer_local:
        local = local_image_url(asin)
        if local:
            return local

    if asin in ASIN_IMAGE_IDS:
        return amazon_cdn_url(ASIN_IMAGE_IDS[asin])

    from .amazon import fetch_product_by_asin, is_api_configured

    if is_api_configured() and asin:
        data = fetch_product_by_asin(asin)
        if data and data.get("image_url"):
            return data["image_url"]

    if asin:
        return interim_download_url(asin, product_name)

    return "/static/images/product-placeholder.svg"


def _is_valid_image(content: bytes) -> bool:
    return len(content) > 1000


def download_product_image(asin: str, product_name: str = "") -> str | None:
    """Download image to static/images/products/{asin}.jpg. Returns local URL or None."""
    if not asin:
        return None

    PRODUCT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    dest = local_image_path(asin)

    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        }
    )

    seen_hashes: set[str] = set()
    candidates = remote_image_candidates(asin, product_name)
    # Fallback seeds if primary URL duplicates another product's image
    candidates.append(
        f"https://picsum.photos/seed/{quote(asin, safe='')}/500/500"
    )
    candidates.append(
        f"https://picsum.photos/seed/{quote(product_name[:40] + asin, safe='')}/500/500"
    )

    for url in candidates:
        try:
            response = session.get(url, timeout=30, allow_redirects=True)
            if response.status_code != 200 or not _is_valid_image(response.content):
                continue
            digest = hashlib.md5(response.content).hexdigest()
            if digest in seen_hashes:
                continue
            seen_hashes.add(digest)
            dest.write_bytes(response.content)
            return local_image_url(asin)
        except requests.RequestException as exc:
            logger.warning("Image download failed for %s: %s", asin, exc)

    return None


def download_walmart_product_image(item_id: str, remote_url: str) -> str | None:
    """Cache Walmart CDN image locally. Returns local URL or None."""
    if not item_id or not remote_url:
        return None

    PRODUCT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    dest = walmart_image_path(item_id)

    session = requests.Session()
    session.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        }
    )

    try:
        response = session.get(remote_url, timeout=30, allow_redirects=True)
        if response.status_code == 200 and _is_valid_image(response.content):
            dest.write_bytes(response.content)
            return local_walmart_image_url(item_id)
    except requests.RequestException as exc:
        logger.warning("Walmart image download failed for %s: %s", item_id, exc)

    return None


def resolve_walmart_image_url(item_id: str, remote_url: str, *, prefer_local: bool = True) -> str:
    if prefer_local:
        local = local_walmart_image_url(item_id)
        if local:
            return local
    return remote_url or "/static/images/product-placeholder.svg"


def short_name(name: str, max_len: int = 40) -> str:
    cleaned = re.sub(r"\s+", " ", name).strip()
    if len(cleaned) <= max_len:
        return cleaned
    return cleaned[: max_len - 1].rsplit(" ", 1)[0] + "…"
