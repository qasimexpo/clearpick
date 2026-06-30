"""
Curated Walmart baby & kids products — no API required.

Sign up: https://affiliates.walmart.com/
Run: python manage.py import_walmart_products
"""
from decimal import Decimal

from reviews.models import Product


def _w(
    item_id: str,
    name: str,
    price: str,
    description: str,
    pros: str,
    cons: str,
    image_url: str,
    *,
    original_price: str | None = None,
    award_badge=Product.AwardBadge.NONE,
    is_daily_deal: bool = False,
) -> dict:
    price_d = Decimal(price)
    original_d = Decimal(original_price) if original_price else None
    return {
        "walmart_item_id": item_id,
        "name": name,
        "award_badge": award_badge,
        "price": price_d,
        "original_price": original_d,
        "image_url": image_url,
        "description": description,
        "pros": pros,
        "cons": cons,
        "is_daily_deal": is_daily_deal,
    }


WALMART_GUIDE = {
    "slug": "best-baby-deals-at-walmart",
    "title": "The Best Baby Deals at Walmart",
    "trust_text": "We compare Walmart prices on baby gear parents buy every week.",
    "intro_text": (
        "Walmart often beats Amazon on everyday baby essentials. These are our "
        "favorite bottles, feeding gear, and nursery picks available at Walmart — "
        "with links to check today's price."
    ),
    "author_name": "Maxine Builder",
    "is_featured": False,
}

WALMART_PRODUCTS = [
    _w(
        "290476065",
        "Philips Avent Natural Baby Bottle 9oz",
        "12.22",
        "Natural Response nipple lets baby control flow like breastfeeding.",
        "Anti-colic vent\nEasy to clean\nBPA-free",
        "Nipples wear over time",
        "https://i5.walmartimages.com/seo/Philips-Avent-Natural-Baby-Bottle-with-Natural-Response-Nipple-Clear-9oz-1pk-SCY903-01.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        award_badge=Product.AwardBadge.OUR_PICK,
        is_daily_deal=True,
    ),
    _w(
        "344491802",
        "Philips Avent Natural Baby Bottle 4oz",
        "9.97",
        "Slow-flow bottle ideal for newborns and breastfed babies.",
        "Wide nipple shape\nDishwasher safe",
        "Small capacity outgrown quickly",
        "https://i5.walmartimages.com/seo/Philips-Avent-Natural-Baby-Bottle-with-Natural-Response-Nipple-Clear-4oz-1pk-SCY900-91.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        award_badge=Product.AwardBadge.RUNNER_UP,
    ),
    _w(
        "410426458",
        "Philips Avent Natural Baby Bottle 11oz 2-Pack",
        "26.72",
        "Value twin-pack for older babies who drink more per feeding.",
        "Great value 2-pack\nNatural Response nipple",
        "Not ideal for newborns",
        "https://i5.walmartimages.com/seo/Philips-Avent-Natural-Baby-Bottle-with-Natural-Response-Nipple-Clear-11oz-2pk.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        is_daily_deal=True,
    ),
    _w(
        "5495495547",
        "NUK Perfect Match Anti-Colic Bottle 8oz",
        "11.97",
        "Flexible nipple adapts to baby's mouth for a comfortable latch.",
        "Anti-colic vent\nBreast-like shape",
        "Fewer size options in store",
        "https://i5.walmartimages.com/seo/NUK-Perfect-Match-Medium-Flow-Baby-Bottle-8-oz-1-Pack-Neutral.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        award_badge=Product.AwardBadge.BUDGET_PICK,
        is_daily_deal=True,
    ),
    _w(
        "5612921064",
        "NUK Perfect Match Baby Bottle 8oz 3-Pack",
        "19.97",
        "Stock up on bottles at a lower per-unit price.",
        "Excellent value\nEasy to assemble",
        "Medium flow only",
        "https://i5.walmartimages.com/seo/NUK-Perfect-Match-Medium-Flow-Bottle-8-oz-3-Pack_dff70bf3-d1c7-4ca2-b5a6-5a8bd758f689.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        original_price="24.97",
        is_daily_deal=True,
    ),
    _w(
        "10452423",
        "Parent's Choice Distilled Water 1 Gallon 4-Pack",
        "4.28",
        "Affordable distilled water for formula mixing.",
        "Very low price\nWidely available",
        "Not for drinking alone",
        "https://i5.walmartimages.com/seo/Parent-s-Choice-Distilled-Water-1-Gallon-4-Pack.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        award_badge=Product.AwardBadge.BUDGET_PICK,
    ),
    _w(
        "23591254",
        "Gerber Good Start Gentle Infant Formula 12.7oz",
        "18.98",
        "Popular gentle formula for sensitive tummies.",
        "Easy to find at Walmart\nGentle on stomach",
        "Price varies by location",
        "https://i5.walmartimages.com/seo/Gerber-Good-Start-GentlePro-Powder-Infant-Formula-12-7-oz.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
    ),
    _w(
        "547110450",
        "Parent's Choice Unscented Baby Wipes 900 Count",
        "17.97",
        "Bulk wipes at one of the lowest per-wipe prices.",
        "Huge pack value\nGentle formula",
        "Dispenser not included",
        "https://i5.walmartimages.com/seo/Parent-s-Choice-Unscented-Baby-Wipes-900-Count.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        is_daily_deal=True,
    ),
    _w(
        "816076989",
        "Graco Pack 'n Play On the Go Playard",
        "79.99",
        "Portable playard for naps and play at home or on trips.",
        "Folds compactly\nIncludes carrying bag",
        "Mattress is thin",
        "https://i5.walmartimages.com/seo/Graco-Pack-n-Play-On-the-Go-Playard.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        original_price="99.99",
        is_daily_deal=True,
    ),
    _w(
        "816075227",
        "Evenflo Pivot Modular Travel System",
        "299.99",
        "Stroller + car seat combo for new parents who want one purchase.",
        "Modular seat positions\nLarge storage basket",
        "Bulky in small trunks",
        "https://i5.walmartimages.com/seo/Evenflo-Pivot-Modular-Travel-System.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        award_badge=Product.AwardBadge.UPGRADE_PICK,
    ),
    _w(
        "10415430",
        "Huggies Little Snugglers Diapers Size 1, 84 Count",
        "24.94",
        "Reliable newborn diapers available in every Walmart.",
        "Soft and absorbent\nEasy to find",
        "Not the cheapest per diaper",
        "https://i5.walmartimages.com/seo/Huggies-Little-Snugglers-Baby-Diapers-Size-1-84-Count.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        is_daily_deal=True,
    ),
    _w(
        "10452422",
        "Parent's Choice Fragrance Free Baby Wipes 100 Count",
        "2.27",
        "Ultra-budget wipes for quick changes on the go.",
        "Extremely affordable\nFragrance free",
        "Thinner than premium brands",
        "https://i5.walmartimages.com/seo/Parent-s-Choice-Fragrance-Free-Baby-Wipes-100-Count.3666f8f769eb13cdf2bb552f5dd83c2f.jpeg",
        is_daily_deal=True,
    ),
]


def get_all_walmart_item_ids() -> set[str]:
    return {p["walmart_item_id"] for p in WALMART_PRODUCTS}
