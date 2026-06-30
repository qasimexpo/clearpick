"""
Management command to seed sample data for development.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand

from reviews.models import Category, Guide, Product


class Command(BaseCommand):
    help = "Seed sample categories, guides, and products"

    def handle(self, *args, **options):
        tech, _ = Category.objects.get_or_create(
            slug="tech",
            defaults={"name": "Tech"},
        )
        home, _ = Category.objects.get_or_create(
            slug="home",
            defaults={"name": "Home"},
        )

        guide, created = Guide.objects.get_or_create(
            slug="best-laptops-2026",
            defaults={
                "title": "The Best Laptops of 2026",
                "trust_text": (
                    "We spent over 40 hours researching and testing laptops from every major brand. "
                    "Our team has reviewed computing hardware for more than a decade, and we never "
                    "accept free products from manufacturers in exchange for coverage."
                ),
                "intro_text": (
                    "Whether you need a machine for work, school, or creative projects, the right laptop "
                    "depends on your budget and how you plan to use it. After testing dozens of models, "
                    "we've narrowed the field to the picks that offer the best balance of performance, "
                    "build quality, and value."
                ),
                "category": tech,
                "author_name": "Sarah Chen",
            },
        )

        if created:
            products_data = [
                {
                    "name": "MacBook Air M4 (15-inch)",
                    "award_badge": Product.AwardBadge.OUR_PICK,
                    "description": "The MacBook Air M4 delivers exceptional performance in an impossibly thin chassis. It's our top pick for most people who want a reliable, fast laptop that lasts all day on a single charge.",
                    "pros": "Excellent battery life\nSilent fanless design\nBright, sharp display\nFast M4 chip",
                    "cons": "Limited ports\nNot ideal for heavy gaming\nExpensive storage upgrades",
                    "price_display": "$1,299",
                    "image_url": "https://m.media-amazon.com/images/I/71rP1rq6QgL._AC_SL1500_.jpg",
                    "affiliate_url": "https://www.amazon.com/dp/B0DZDC3WW5",
                },
                {
                    "name": "Dell XPS 14",
                    "award_badge": Product.AwardBadge.RUNNER_UP,
                    "description": "A premium Windows alternative with a stunning OLED display and solid build quality. Great for professionals who need Windows-specific software.",
                    "pros": "Beautiful OLED screen\nCompact footprint\nStrong keyboard",
                    "cons": "Battery life trails MacBook\nRuns warm under load",
                    "price_display": "$1,499",
                    "image_url": "https://m.media-amazon.com/images/I/61+aBx4+T2L._AC_SL1500_.jpg",
                    "affiliate_url": "https://www.amazon.com/dp/B0CQTXWZNK",
                },
                {
                    "name": "Acer Aspire 5",
                    "award_badge": Product.AwardBadge.BUDGET_PICK,
                    "description": "The best laptop under $500. It won't win any design awards, but it handles everyday tasks without breaking a sweat.",
                    "pros": "Very affordable\nDecent performance for the price\nUpgradeable RAM",
                    "cons": "Plastic build\nDim display\nShort battery life",
                    "price_display": "$449",
                    "image_url": "https://m.media-amazon.com/images/I/71Q4+5Xu2BL._AC_SL1500_.jpg",
                    "affiliate_url": "https://www.amazon.com/dp/B0B3F3TM6L",
                },
            ]

            for data in products_data:
                Product.objects.create(guide=guide, **data)

            Product.objects.create(
                name="Sony WH-1000XM5 Headphones",
                award_badge=Product.AwardBadge.NONE,
                description="Industry-leading noise cancellation at a steep discount today only.",
                pros="Best-in-class ANC\n30-hour battery\nComfortable fit",
                cons="Not foldable\nCase is bulky",
                price_display="On Sale: $278",
                image_url="https://m.media-amazon.com/images/I/61vB1cG1qGL._AC_SL1500_.jpg",
                affiliate_url="https://www.amazon.com/dp/B09XS7JWHH",
                is_daily_deal=True,
            )

            self.stdout.write(self.style.SUCCESS("Sample data created successfully."))
        else:
            self.stdout.write("Sample data already exists — skipping.")
