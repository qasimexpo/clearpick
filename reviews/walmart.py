"""Walmart affiliate link builder (Impact / Walmart Affiliates)."""
from __future__ import annotations

from urllib.parse import quote

from django.conf import settings


def build_walmart_affiliate_url(item_id: str) -> str:
    """
    Build a tracked Walmart deep link.

    Sign up: https://affiliates.walmart.com/
    In Impact, copy your link prefix (goto.walmart.com/c/...) into WALMART_GOTO_BASE.
    """
    product_url = f"https://www.walmart.com/ip/{item_id}"
    goto_base = (settings.WALMART_GOTO_BASE or "").strip()

    if goto_base:
        separator = "&" if "?" in goto_base else "?"
        return f"{goto_base}{separator}u={quote(product_url, safe='')}"

    return product_url


def is_walmart_configured() -> bool:
    return bool(settings.WALMART_GOTO_BASE)
