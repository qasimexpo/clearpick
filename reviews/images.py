"""Product images (Amazon CDN) and editorial hero images (local static assets)."""

from reviews.amazon import amazon_image_url

HERO_ASIN = "B08QQ59L7D"


def static_image(path: str) -> str:
    return f"/static/images/{path}"


def blog_image_url(slug: str) -> str:
    """Unique editorial hero per blog post."""
    return f"https://picsum.photos/seed/clearpick-blog-{slug}/1200/675"


EDITORIAL_IMAGES = {
    "guide_baby_kids": static_image("guides/baby-kids-hero.png"),
    "blog_nursery": static_image("blogs/nursery-essentials.png"),
    "blog_toys": static_image("blogs/budget-toys.png"),
    "blog_deals": static_image("blogs/daily-deals.png"),
}

GUIDE_SLUG_IMAGES = {
    "best-baby-kids-picks-under-100": EDITORIAL_IMAGES["guide_baby_kids"],
}

BLOG_SLUG_IMAGES = {
    "nursery-essentials-new-parents": EDITORIAL_IMAGES["blog_nursery"],
    "best-budget-baby-toys": EDITORIAL_IMAGES["blog_toys"],
    "daily-deals-worth-buying": EDITORIAL_IMAGES["blog_deals"],
}

# Amazon product thumbnails (affiliate listings)
IMAGES = {
    "baby": amazon_image_url(HERO_ASIN),
    "toys": amazon_image_url("B08F7PTF53"),
    "diaper_bag": amazon_image_url("B08QQ59L7D"),
    "bottles": amazon_image_url("B07DCRDM4H"),
    "walker": amazon_image_url("B07Y3H4N4K"),
    "play_gym": amazon_image_url("B00DJUK80S"),
    "high_chair": amazon_image_url("B07FNB39H2"),
    "blocks": amazon_image_url("B08F7PTF53"),
    "sound_machine": amazon_image_url("B07BRB3X2V"),
    "cup": amazon_image_url("B00MRK2WIQ"),
    "default": amazon_image_url(HERO_ASIN),
}

PRODUCT_KEYWORDS = [
    (["diaper", "skip hop", "backpack", "genie"], "diaper_bag"),
    (["bottle", "avent", "nuk"], "bottles"),
    (["walker", "vtech"], "walker"),
    (["piano", "gym", "fisher"], "play_gym"),
    (["high chair", "graco"], "high_chair"),
    (["block", "melissa"], "blocks"),
    (["hatch", "sound"], "sound_machine"),
    (["munchkin", "cup"], "cup"),
    (["monitor", "infant optics"], "baby"),
    (["swaddle", "boppy", "thermometer"], "baby"),
]


def editorial_image_for_guide(slug: str) -> str:
    return GUIDE_SLUG_IMAGES.get(slug, EDITORIAL_IMAGES["guide_baby_kids"])


def editorial_image_for_blog(slug: str) -> str:
    return BLOG_SLUG_IMAGES.get(slug, blog_image_url(slug))


def image_for_product(name: str) -> str:
    lower = name.lower()
    for keywords, key in PRODUCT_KEYWORDS:
        if any(kw in lower for kw in keywords):
            return IMAGES[key]
    return IMAGES["default"]


def image_for_category(slug: str) -> str:
    return IMAGES.get(slug.replace("-and-kid", "").replace("-", "_"), IMAGES["default"])
