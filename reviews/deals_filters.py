"""Query parsing and filtering for the deals catalog page."""
from decimal import Decimal, InvalidOperation

from django.db.models import Case, F, FloatField, Q, When

from .models import Category, Guide, Product

SORT_OPTIONS = {
    "featured": ("-is_daily_deal", "-click_count", "-created_at"),
    "newest": ("-created_at",),
    "price_low": ("price", "name"),
    "price_high": ("-price", "name"),
    "discount": ("-savings_pct", "-created_at"),
    "popular": ("-click_count", "-created_at"),
}

PRICE_RANGES = [
    ("", "Any price"),
    ("0-25", "Under $25"),
    ("25-50", "$25 – $50"),
    ("50-100", "$50 – $100"),
    ("100+", "$100+"),
]

MERCHANT_OPTIONS = [
    ("", "All stores"),
    (Product.Merchant.AMAZON, "Amazon"),
    (Product.Merchant.WALMART, "Walmart"),
]

BADGE_OPTIONS = [
    ("", "All picks"),
    (Product.AwardBadge.OUR_PICK, "Our Pick"),
    (Product.AwardBadge.RUNNER_UP, "Runner Up"),
    (Product.AwardBadge.BUDGET_PICK, "Budget Pick"),
    (Product.AwardBadge.UPGRADE_PICK, "Upgrade Pick"),
]


def _parse_decimal(value: str) -> Decimal | None:
    if not value:
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def _apply_price_range(qs, price_range: str):
    if price_range == "0-25":
        return qs.filter(price__isnull=False, price__lte=Decimal("25"))
    if price_range == "25-50":
        return qs.filter(price__gt=Decimal("25"), price__lte=Decimal("50"))
    if price_range == "50-100":
        return qs.filter(price__gt=Decimal("50"), price__lte=Decimal("100"))
    if price_range == "100+":
        return qs.filter(price__gt=Decimal("100"))
    return qs


def get_filter_params(request) -> dict:
    return {
        "category": request.GET.get("category", "").strip(),
        "guide": request.GET.get("guide", "").strip(),
        "deals": request.GET.get("deals", "").strip(),
        "merchant": request.GET.get("merchant", "").strip(),
        "badge": request.GET.get("badge", "").strip(),
        "price": request.GET.get("price", "").strip(),
        "min_price": request.GET.get("min_price", "").strip(),
        "max_price": request.GET.get("max_price", "").strip(),
        "sort": request.GET.get("sort", "featured").strip() or "featured",
        "q": request.GET.get("q", "").strip(),
    }


def build_query_string(params: dict, exclude: frozenset | None = None) -> str:
    exclude = exclude or frozenset()
    parts = []
    for key, value in params.items():
        if key in exclude or not value:
            continue
        parts.append(f"{key}={value}")
    return "&".join(parts)


def filter_deals_queryset(request):
    params = get_filter_params(request)
    qs = Product.objects.select_related("guide", "guide__category").annotate(
        savings_pct=Case(
            When(
                price__isnull=False,
                original_price__isnull=False,
                original_price__gt=F("price"),
                then=(F("original_price") - F("price")) * 100 / F("original_price"),
            ),
            default=0,
            output_field=FloatField(),
        )
    )

    if params["q"]:
        qs = qs.filter(
            Q(name__icontains=params["q"]) | Q(description__icontains=params["q"])
        )

    if params["deals"] == "1":
        qs = qs.filter(is_daily_deal=True)

    if params["category"]:
        qs = qs.filter(guide__category__slug=params["category"])

    if params["guide"]:
        qs = qs.filter(guide__slug=params["guide"])

    if params["merchant"] in {Product.Merchant.AMAZON, Product.Merchant.WALMART}:
        qs = qs.filter(merchant=params["merchant"])

    if params["badge"]:
        qs = qs.filter(award_badge=params["badge"])

    min_p = _parse_decimal(params["min_price"])
    max_p = _parse_decimal(params["max_price"])
    if min_p is not None:
        qs = qs.filter(price__gte=min_p)
    if max_p is not None:
        qs = qs.filter(price__lte=max_p)

    if params["price"] and not (min_p or max_p):
        qs = _apply_price_range(qs, params["price"])

    sort_key = params["sort"] if params["sort"] in SORT_OPTIONS else "featured"
    qs = qs.order_by(*SORT_OPTIONS[sort_key])

    return qs, params


def get_deals_filter_context(params: dict) -> dict:
    guides = (
        Guide.objects.filter(products__isnull=False)
        .select_related("category")
        .distinct()
        .order_by("title")
    )
    categories = Category.objects.filter(guides__products__isnull=False).distinct().order_by("name")

    active_filters = []
    if params.get("q"):
        active_filters.append({"key": "q", "label": f'Search: "{params["q"]}"'})
    if params.get("deals") == "1":
        active_filters.append({"key": "deals", "label": "Daily deals"})
    if params.get("category"):
        cat = Category.objects.filter(slug=params["category"]).first()
        active_filters.append({"key": "category", "label": cat.name if cat else params["category"]})
    if params.get("guide"):
        guide = Guide.objects.filter(slug=params["guide"]).first()
        active_filters.append({"key": "guide", "label": guide.title if guide else params["guide"]})
    if params.get("merchant"):
        merchant_label = dict(MERCHANT_OPTIONS).get(params["merchant"], params["merchant"])
        active_filters.append({"key": "merchant", "label": merchant_label})
    if params.get("badge"):
        badge_label = dict(BADGE_OPTIONS).get(params["badge"], params["badge"])
        active_filters.append({"key": "badge", "label": badge_label})
    if params.get("price"):
        label = dict(PRICE_RANGES).get(params["price"], params["price"])
        active_filters.append({"key": "price", "label": label})
    if params.get("min_price") or params.get("max_price"):
        lo = params.get("min_price") or "0"
        hi = params.get("max_price") or "∞"
        active_filters.append({"key": "custom_price", "label": f"${lo} – ${hi}"})

    for item in active_filters:
        cleared = {k: v for k, v in params.items() if v}
        key = item["key"]
        if key == "custom_price":
            cleared.pop("min_price", None)
            cleared.pop("max_price", None)
        else:
            cleared.pop(key, None)
        qs = build_query_string(cleared)
        item["clear_url"] = f"?{qs}" if qs else ""

    return {
        "filter_params": params,
        "filter_query": build_query_string(params, exclude=frozenset({"page"})),
        "categories": categories,
        "guides": guides,
        "price_ranges": PRICE_RANGES,
        "merchant_options": MERCHANT_OPTIONS,
        "badge_options": BADGE_OPTIONS,
        "sort_options": [
            ("featured", "Featured deals"),
            ("newest", "Newest"),
            ("price_low", "Price: Low to High"),
            ("price_high", "Price: High to Low"),
            ("discount", "Biggest discount"),
            ("popular", "Most popular"),
        ],
        "active_filters": active_filters,
        "show_deals_only": params.get("deals") == "1",
        "current_sort": params.get("sort", "featured"),
    }
