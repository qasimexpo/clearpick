"""
Import Baby & Kids products from Amazon PA-API (under $100).
Usage: python manage.py import_amazon_products
"""
from decimal import Decimal

from django.core.management.base import BaseCommand

from reviews.amazon import BROWSE_NODES, fetch_product_by_asin, is_api_configured, search_items
from reviews.models import Category, Guide, Product

BADGES = [
    Product.AwardBadge.OUR_PICK,
    Product.AwardBadge.RUNNER_UP,
    Product.AwardBadge.BUDGET_PICK,
    Product.AwardBadge.NONE,
]


class Command(BaseCommand):
    help = "Import Baby & Kids products under $100 via Amazon PA-API"

    def add_arguments(self, parser):
        parser.add_argument("--max-price", type=int, default=100)
        parser.add_argument("--count", type=int, default=10)
        parser.add_argument("--asin", type=str, help="Import a single ASIN")

    def handle(self, *args, **options):
        if options["asin"]:
            self._import_single(options["asin"])
            return

        if not is_api_configured():
            self.stdout.write(
                self.style.ERROR(
                    "PA-API not configured. Add AMAZON_ACCESS_KEY, AMAZON_SECRET_KEY, "
                    "and AMAZON_PARTNER_TAG to .env. Use seed_baby_kids as fallback."
                )
            )
            return

        baby_cat, _ = Category.objects.get_or_create(
            slug="baby-and-kid",
            defaults={"name": "Baby & Kid"},
        )
        guide, _ = Guide.objects.get_or_create(
            slug="best-baby-kids-picks-under-100",
            defaults={
                "title": "The Best Baby & Kids Picks Under $100",
                "trust_text": "We independently research baby and kids products.",
                "intro_text": "Our top picks under $100, imported from Amazon.",
                "category": baby_cat,
                "author_name": "Editorial Team",
                "is_featured": True,
            },
        )

        imported = 0
        badge_idx = 0
        for node_name, node_id in BROWSE_NODES.items():
            self.stdout.write(f"Searching browse node: {node_name} ({node_id})")
            items = search_items(node_id, max_price=options["max_price"], item_count=options["count"])
            for item in items:
                asin = item.get("asin")
                if not asin or Product.objects.filter(asin=asin).exists():
                    continue

                badge = BADGES[badge_idx % len(BADGES)]
                badge_idx += 1

                Product.objects.create(
                    asin=asin,
                    name=item["name"],
                    guide=guide,
                    award_badge=badge,
                    description=f"Top-rated pick in {node_name}. {item['name']}.",
                    pros="Highly rated on Amazon\nGood value under $100\nFast shipping with Prime",
                    cons="Availability may vary\nPrices change frequently",
                    price=item.get("price"),
                    original_price=item.get("original_price"),
                    price_display=item.get("price_display", "See price on Amazon"),
                    merchant="Amazon",
                    image_url=item.get("image_url", ""),
                    affiliate_url=item.get("affiliate_url", ""),
                    is_daily_deal=bool(
                        item.get("original_price")
                        and item.get("price")
                        and item["original_price"] > item["price"]
                    ),
                )
                imported += 1
                self.stdout.write(f"  + {item['name'][:60]}")

        self.stdout.write(self.style.SUCCESS(f"Imported {imported} products."))

    def _import_single(self, asin):
        if not is_api_configured():
            self.stdout.write(self.style.ERROR("PA-API not configured."))
            return

        data = fetch_product_by_asin(asin)
        if not data:
            self.stdout.write(self.style.ERROR(f"Could not fetch ASIN {asin}"))
            return

        product, created = Product.objects.update_or_create(
            asin=asin,
            defaults={
                "name": data["name"],
                "description": data["name"],
                "pros": "See Amazon listing",
                "cons": "See Amazon listing",
                "price": data.get("price"),
                "original_price": data.get("original_price"),
                "price_display": data.get("price_display", "See price on Amazon"),
                "merchant": "Amazon",
                "image_url": data.get("image_url", ""),
                "affiliate_url": data.get("affiliate_url", ""),
            },
        )
        action = "Created" if created else "Updated"
        self.stdout.write(self.style.SUCCESS(f"{action}: {product.name}"))
