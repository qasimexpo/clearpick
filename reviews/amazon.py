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
    if product.asin:
        return build_affiliate_url(product.asin)
    return ensure_tagged_url(product.affiliate_url)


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
        return Decimal(amount_str)
    except Exception:
        return None


def _parse_item(item: dict[str, Any]) -> dict[str, Any]:
    asin = item.get("ASIN", "")
    title = item.get("ItemInfo", {}).get("Title", {}).get("DisplayValue", "")
    images = item.get("Images", {}).get("Primary", {}).get("Large", {})
    image_url = images.get("URL", "")

    listings = item.get("Offers", {}).get("Listings", [])
    price = None
    if listings:
        price = _parse_price(listings[0].get("Price", {}).get("Amount"))

    savings = item.get("Offers", {}).get("Listings", [{}])[0].get("SavingBasis", {})
    original_price = _parse_price(savings.get("Amount")) if savings else None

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
        response.raise_for_status()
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
