"""Unified affiliate link routing for Amazon, Walmart, and other merchants."""
from __future__ import annotations

from .amazon import build_affiliate_url as build_amazon_affiliate_url
from .amazon import ensure_tagged_url
from .walmart import build_walmart_affiliate_url


def refresh_product_affiliate_url(product) -> None:
    """Set product.affiliate_url from merchant + product IDs."""
    merchant = (product.merchant or "Amazon").strip()

    if merchant == "Walmart" and product.walmart_item_id:
        product.affiliate_url = build_walmart_affiliate_url(product.walmart_item_id)
        return

    if product.asin:
        product.affiliate_url = build_amazon_affiliate_url(product.asin)
        return

    if product.affiliate_url:
        product.affiliate_url = ensure_tagged_url(product.affiliate_url)


def get_redirect_url(product) -> str:
    refresh_product_affiliate_url(product)
    return product.affiliate_url or "#"
