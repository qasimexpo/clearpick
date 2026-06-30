"""Seed editorial blog posts with product recommendations."""
from django.core.management.base import BaseCommand
from django.utils import timezone

from reviews.images import IMAGES
from reviews.models import BlogPost, Category, Product


BLOGS = [
    {
        "slug": "nursery-essentials-new-parents",
        "title": "5 Nursery Essentials Every New Parent Actually Needs",
        "excerpt": "Skip the clutter. These are the baby gear items our editors use daily — all under $100.",
        "body": """Setting up a nursery can feel overwhelming. Store displays push dozens of gadgets, but most new parents only need a handful of well-chosen items.

After talking to pediatricians, experienced parents, and testing products ourselves, we narrowed the list to five essentials that earn their place in your home.

A good diaper bag is non-negotiable. You'll carry it everywhere for the first two years. Look for insulated bottle pockets, a wipe-clean changing pad, and comfortable straps.

Sound machines help babies (and parents) sleep through the night. White noise mimics the womb and masks household sounds that might startle a light sleeper.

Play gyms support tummy time and sensory development from week one. Choose one with detachable toys so it grows with your baby.

Finally, don't overspend on bottles before your baby arrives. Start with a small set of highly rated bottles and expand once you know what your little one prefers.""",
        "featured_image_url": IMAGES["blog_nursery"],
        "category_slug": "baby-and-kid",
        "author_name": "Caitlin Giddings",
        "product_keywords": ["diaper", "hatch", "fisher", "avent"],
    },
    {
        "slug": "best-budget-baby-toys",
        "title": "The Best Budget Baby Toys That Actually Hold Their Attention",
        "excerpt": "You don't need expensive electronics. These affordable picks keep babies engaged for months.",
        "body": """Babies don't need the latest smart toy with an app. The best playthings are simple, safe, and designed for developmental stages.

Wooden blocks remain unbeatable for toddlers. They build fine motor skills, creativity, and hand-eye coordination without screens or batteries.

Activity walkers bridge the gap between sitting and walking. Choose one with adjustable speed and a removable play panel for floor play.

For under $20, stacking cups and soft books deliver hours of exploration. Rotate toys weekly to keep things fresh without buying more.

Our editors tested these picks with real families. Every recommendation costs under $100 and holds up to daily use.""",
        "featured_image_url": IMAGES["toys"],
        "category_slug": "baby-and-kid",
        "author_name": "Joshua Lyon",
        "product_keywords": ["block", "walker", "vtech", "melissa"],
    },
    {
        "slug": "laptop-buying-guide-2026",
        "title": "How to Choose the Right Laptop in 2026 (Without Overspending)",
        "excerpt": "Mac or Windows? Ultrabook or budget? Our editors break down what matters — and what doesn't.",
        "body": """Buying a laptop in 2026 means navigating a sea of M-series MacBooks, OLED Windows machines, and budget options that punch above their weight.

Start with how you'll use it. Students and office workers need all-day battery and a comfortable keyboard. Creatives need RAM and a good display. Gamers need a discrete GPU.

For most people, our top pick balances performance, portability, and price. Apple's MacBook Air with the M4 chip remains the default recommendation for anyone in the Apple ecosystem.

Windows users who want a premium experience should look at ultrabooks with OLED screens. Budget shoppers can find capable machines under $500 — just manage expectations on build quality and battery life.

Read our full buying guide for detailed picks with pros, cons, and current prices.""",
        "featured_image_url": IMAGES["blog_tech"],
        "category_slug": "tech",
        "author_name": "Sarah Chen",
        "product_keywords": ["macbook", "dell", "acer", "laptop"],
    },
    {
        "slug": "daily-deals-worth-buying",
        "title": "Today's Best Deals: What We'd Actually Buy",
        "excerpt": "Not every sale is worth it. These discounted picks passed our quality bar.",
        "body": """Sale season brings endless discounts, but most aren't worth your money. We track prices on products we've already tested and recommend.

A good deal has three qualities: it's a product we'd recommend at full price, the discount is meaningful (at least 15% off), and it's sold by a reputable seller.

Baby gear deals are especially common right now. Bottles, trainer cups, and play gyms frequently drop below their usual price — perfect for stocking up or gifting.

Tech deals on headphones and accessories rotate weekly. We only feature items with strong review scores and reliable return policies.

Bookmark our daily deals section and check back often. We update picks as prices change.""",
        "featured_image_url": IMAGES["blog_deals"],
        "category_slug": "baby-and-kid",
        "author_name": "Maxine Builder",
        "product_keywords": ["munchkin", "sony", "nuk", "fisher"],
        "is_featured": True,
    },
]


class Command(BaseCommand):
    help = "Seed blog posts with linked product recommendations"

    def handle(self, *args, **options):
        created_count = 0
        for data in BLOGS:
            category = Category.objects.filter(slug=data["category_slug"]).first()
            if not category:
                continue

            blog, created = BlogPost.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "excerpt": data["excerpt"],
                    "body": data["body"],
                    "featured_image_url": data["featured_image_url"],
                    "category": category,
                    "author_name": data["author_name"],
                    "is_featured": data.get("is_featured", False),
                    "published_at": timezone.now(),
                },
            )

            products = []
            for kw in data["product_keywords"]:
                matches = Product.objects.filter(name__icontains=kw)[:2]
                products.extend(matches)

            if products:
                blog.recommended_products.set(list({p.id: p for p in products}.values()))

            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f"Seeded {created_count} new blogs ({BlogPost.objects.count()} total)."))
