"""
Amazon Associates URL builder and PA-API 5.0 client.

PA-API docs: https://webservices.amazon.com/paapi5/documentation/
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

PAAPI_ENDPOINT = f"https://{settings.AMAZON_HOST}/paapi5/getitems"
PAAPI_SEARCH_ENDPOINT = f"https://{settings.AMAZON_HOST}/paapi5/searchitems"

# Browse node IDs for Baby & Kids
BROWSE_NODES = {
    "baby": "165796011",
    "toys": "165793011",
}


def is_api_configured() -> bool:
    return bool(
        settings.AMAZON_ACCESS_KEY
        and settings.AMAZON_SECRET_KEY
        and settings.AMAZON_PARTNER_TAG
    )


def build_affiliate_url(asin: str) -> str:
    tag = settings.AMAZON_ASSOCIATE_TAG or settings.AMAZON_PARTNER_TAG
    base = f"https://www.amazon.com/dp/{asin}"
    if tag:
        return f"{base}?tag={tag}"
    return base


def amazon_image_url(asin: str) -> str:
    """Resolve best available product image URL for an ASIN."""
    from .product_images import resolve_product_image_url

    return resolve_product_image_url(asin)


def ensure_tagged_url(url: str) -> str:
    tag = settings.AMAZON_ASSOCIATE_TAG or settings.AMAZON_PARTNER_TAG
    if not tag or not url:
        return url

    parsed = urlparse(url)
    query = parse_qs(parsed.query)
    query["tag"] = [tag]
    new_query = urlencode({k: v[0] for k, v in query.items()})
    return urlunparse(parsed._replace(query=new_query))


def get_redirect_url(product) -> str:
    from .affiliates import get_redirect_url as _redirect

    return _redirect(product)


def _sign(key: bytes, msg: str) -> bytes:
    return hmac.new(key, msg.encode("utf-8"), hashlib.sha256).digest()


def _get_signature_key(secret: str, date_stamp: str, region: str, service: str) -> bytes:
    k_date = _sign(("AWS4" + secret).encode("utf-8"), date_stamp)
    k_region = _sign(k_date, region)
    k_service = _sign(k_region, service)
    return _sign(k_service, "aws4_request")


def _paapi_headers(payload: str, target: str) -> dict[str, str]:
    access_key = settings.AMAZON_ACCESS_KEY
    secret_key = settings.AMAZON_SECRET_KEY
    region = settings.AMAZON_REGION
    host = settings.AMAZON_HOST

    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    canonical_headers = (
        f"content-encoding:amz-1.0\n"
        f"content-type:application/json; charset=utf-8\n"
        f"host:{host}\n"
        f"x-amz-date:{amz_date}\n"
        f"x-amz-target:{target}\n"
    )
    signed_headers = "content-encoding;content-type;host;x-amz-date;x-amz-target"
    payload_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    canonical_request = (
        f"POST\n/paapi5/getitems\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    )

    algorithm = "AWS4-HMAC-SHA256"
    credential_scope = f"{date_stamp}/{region}/ProductAdvertisingAPI/aws4_request"
    string_to_sign = (
        f"{algorithm}\n{amz_date}\n{credential_scope}\n"
        f"{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"
    )
    signing_key = _get_signature_key(secret_key, date_stamp, region, "ProductAdvertisingAPI")
    signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

    authorization = (
        f"{algorithm} Credential={access_key}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )

    return {
        "Content-Encoding": "amz-1.0",
        "Content-Type": "application/json; charset=utf-8",
        "Host": host,
        "X-Amz-Date": amz_date,
        "X-Amz-Target": target,
        "Authorization": authorization,
    }


def _parse_price(amount_str: str | None) -> Decimal | None:
    if not amount_str:
        return None
    try:
        value = Decimal(str(amount_str))
        # PA-API Amount is in cents for USD
        if value > 500:
            value = value / 100
        return value
    except Exception:
        return None


def _parse_display_price(display: str | None) -> Decimal | None:
    if not display:
        return None
    import re

    match = re.search(r"[\d,.]+", display.replace(",", ""))
    if match:
        try:
            return Decimal(match.group())
        except Exception:
            return None
    return None


def _parse_item(item: dict[str, Any]) -> dict[str, Any]:
    asin = item.get("ASIN", "")
    title = item.get("ItemInfo", {}).get("Title", {}).get("DisplayValue", "")
    images = item.get("Images", {}).get("Primary", {}).get("Large", {})
    image_url = images.get("URL", "") or amazon_image_url(asin)

    listings = item.get("Offers", {}).get("Listings", [])
    price = None
    original_price = None
    if listings:
        listing = listings[0]
        price_data = listing.get("Price", {})
        price = _parse_price(price_data.get("Amount"))
        if price is None:
            price = _parse_display_price(price_data.get("DisplayAmount"))
        savings = listing.get("SavingBasis", {})
        original_price = _parse_price(savings.get("Amount")) if savings else None
        if original_price is None and savings:
            original_price = _parse_display_price(savings.get("DisplayAmount"))

    return {
        "asin": asin,
        "name": title,
        "image_url": image_url,
        "price": price,
        "original_price": original_price,
        "price_display": f"${price:.2f}" if price else "See price on Amazon",
        "affiliate_url": build_affiliate_url(asin),
        "merchant": "Amazon",
    }


def _paapi_request(endpoint: str, target: str, payload: dict) -> dict | None:
    if not is_api_configured():
        return None

    body = json.dumps(payload)
    headers = _paapi_headers(body, target)
    # Fix endpoint path in signature for search
    if "searchitems" in endpoint:
        headers = _paapi_headers_for_path(body, target, "/paapi5/searchitems")

    try:
        response = requests.post(endpoint, data=body, headers=headers, timeout=15)
        if response.status_code != 200:
            logger.warning("PA-API error %s: %s", response.status_code, response.text[:500])
            return None
        return response.json()
    except Exception as exc:
        logger.warning("PA-API request failed: %s", exc)
        return None


def _paapi_headers_for_path(payload: str, target: str, path: str) -> dict[str, str]:
    access_key = settings.AMAZON_ACCESS_KEY
    secret_key = settings.AMAZON_SECRET_KEY
    region = settings.AMAZON_REGION
    host = settings.AMAZON_HOST

    now = datetime.now(timezone.utc)
    amz_date = now.strftime("%Y%m%dT%H%M%SZ")
    date_stamp = now.strftime("%Y%m%d")

    canonical_headers = (
        f"content-encoding:amz-1.0\n"
        f"content-type:application/json; charset=utf-8\n"
        f"host:{host}\n"
        f"x-amz-date:{amz_date}\n"
        f"x-amz-target:{target}\n"
    )
    signed_headers = "content-encoding;content-type;host;x-amz-date;x-amz-target"
    payload_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    canonical_request = (
        f"POST\n{path}\n\n{canonical_headers}\n{signed_headers}\n{payload_hash}"
    )

    algorithm = "AWS4-HMAC-SHA256"
    credential_scope = f"{date_stamp}/{region}/ProductAdvertisingAPI/aws4_request"
    string_to_sign = (
        f"{algorithm}\n{amz_date}\n{credential_scope}\n"
        f"{hashlib.sha256(canonical_request.encode('utf-8')).hexdigest()}"
    )
    signing_key = _get_signature_key(secret_key, date_stamp, region, "ProductAdvertisingAPI")
    signature = hmac.new(signing_key, string_to_sign.encode("utf-8"), hashlib.sha256).hexdigest()

    authorization = (
        f"{algorithm} Credential={access_key}/{credential_scope}, "
        f"SignedHeaders={signed_headers}, Signature={signature}"
    )

    return {
        "Content-Encoding": "amz-1.0",
        "Content-Type": "application/json; charset=utf-8",
        "Host": host,
        "X-Amz-Date": amz_date,
        "X-Amz-Target": target,
        "Authorization": authorization,
    }


def _base_payload() -> dict[str, Any]:
    return {
        "PartnerTag": settings.AMAZON_PARTNER_TAG,
        "PartnerType": "Associates",
        "Marketplace": settings.AMAZON_MARKETPLACE,
        "Resources": [
            "Images.Primary.Large",
            "ItemInfo.Title",
            "Offers.Listings.Price",
            "Offers.Listings.SavingBasis",
        ],
    }


def fetch_products_by_asins(asins: list[str]) -> list[dict[str, Any]]:
    """Fetch up to 10 ASINs per PA-API request."""
    if not is_api_configured() or not asins:
        return []

    results = []
    for i in range(0, len(asins), 10):
        batch = asins[i : i + 10]
        payload = {**_base_payload(), "ItemIds": batch}
        data = _paapi_request(
            PAAPI_ENDPOINT,
            "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.GetItems",
            payload,
        )
        if not data:
            continue
        for item in data.get("ItemsResult", {}).get("Items", []):
            results.append(_parse_item(item))
    return results


def fetch_product_by_asin(asin: str) -> dict[str, Any] | None:
    payload = {
        **_base_payload(),
        "ItemIds": [asin],
    }
    data = _paapi_request(
        PAAPI_ENDPOINT,
        "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.GetItems",
        payload,
    )
    if not data:
        return None

    items = data.get("ItemsResult", {}).get("Items", [])
    if not items:
        return None
    return _parse_item(items[0])


def search_items(browse_node_id: str, max_price: int = 100, item_count: int = 10) -> list[dict[str, Any]]:
    payload = {
        **_base_payload(),
        "BrowseNodeId": browse_node_id,
        "SearchIndex": "All",
        "ItemCount": min(item_count, 10),
        "MinPrice": 100,
        "MaxPrice": max_price * 100,
        "SortBy": "AvgCustomerReviews",
    }
    body = json.dumps(payload)
    headers = _paapi_headers_for_path(
        body,
        "com.amazon.paapi5.v1.ProductAdvertisingAPIv1.SearchItems",
        "/paapi5/searchitems",
    )

    try:
        response = requests.post(PAAPI_SEARCH_ENDPOINT, data=body, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()
    except Exception as exc:
        logger.warning("PA-API search failed: %s", exc)
        return []

    items = data.get("SearchResult", {}).get("Items", [])
    results = []
    for item in items:
        parsed = _parse_item(item)
        if parsed.get("price") and parsed["price"] <= max_price:
            results.append(parsed)
    return results
