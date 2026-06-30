"""Reliable product and hero image URLs (Unsplash CDN)."""

IMAGES = {
    "baby": "https://images.unsplash.com/photo-1515488042361-ee00e945e4ab?auto=format&fit=crop&w=800&q=80",
    "toys": "https://images.unsplash.com/photo-1558060370-d644479cb6e7?auto=format&fit=crop&w=800&q=80",
    "laptop": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?auto=format&fit=crop&w=800&q=80",
    "headphones": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=800&q=80",
    "diaper_bag": "https://images.unsplash.com/photo-1596464716127-f2a82984de8b?auto=format&fit=crop&w=800&q=80",
    "bottles": "https://images.unsplash.com/photo-1584834366007-ae2a52d7744d?auto=format&fit=crop&w=800&q=80",
    "walker": "https://images.unsplash.com/photo-1516627145497-ae6968895b74?auto=format&fit=crop&w=800&q=80",
    "play_gym": "https://images.unsplash.com/photo-1515488042361-ee00e945e4ab?auto=format&fit=crop&w=800&q=80",
    "high_chair": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?auto=format&fit=crop&w=800&q=80",
    "blocks": "https://images.unsplash.com/photo-1587654780291-39c9404d746b?auto=format&fit=crop&w=800&q=80",
    "sound_machine": "https://images.unsplash.com/photo-1584100596663-83196a093393?auto=format&fit=crop&w=800&q=80",
    "cup": "https://images.unsplash.com/photo-1584834366007-ae2a52d7744d?auto=format&fit=crop&w=800&q=80",
    "play_mat": "https://images.unsplash.com/photo-1555252333-9f8e92e65df9?auto=format&fit=crop&w=800&q=80",
    "tech": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=800&q=80",
    "home": "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?auto=format&fit=crop&w=800&q=80",
    "blog_nursery": "https://images.unsplash.com/photo-1555252333-9f8e92e65df9?auto=format&fit=crop&w=1200&q=80",
    "blog_travel": "https://images.unsplash.com/photo-1586281380349-632531db7ed4?auto=format&fit=crop&w=1200&q=80",
    "blog_tech": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1200&q=80",
    "blog_deals": "https://images.unsplash.com/photo-1607083206869-4c7d2294dd12?auto=format&fit=crop&w=1200&q=80",
    "default": "https://images.unsplash.com/photo-1472851294608-062f824d29cc?auto=format&fit=crop&w=800&q=80",
}

PRODUCT_KEYWORDS = [
    (["diaper", "skip hop", "backpack"], "diaper_bag"),
    (["bottle", "avent", "nuk"], "bottles"),
    (["walker", "vtech"], "walker"),
    (["piano", "gym", "fisher"], "play_gym"),
    (["high chair", "graco"], "high_chair"),
    (["block", "melissa"], "blocks"),
    (["hatch", "sound"], "sound_machine"),
    (["munchkin", "cup"], "cup"),
    (["lovevery", "play"], "play_mat"),
    (["macbook", "laptop", "dell", "acer"], "laptop"),
    (["headphone", "sony", "xm5"], "headphones"),
]


def image_for_product(name: str) -> str:
    lower = name.lower()
    for keywords, key in PRODUCT_KEYWORDS:
        if any(kw in lower for kw in keywords):
            return IMAGES[key]
    return IMAGES["default"]


def image_for_category(slug: str) -> str:
    return IMAGES.get(slug.replace("-and-kid", "").replace("-", "_"), IMAGES["default"])
