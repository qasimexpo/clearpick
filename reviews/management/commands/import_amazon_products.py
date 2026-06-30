"""
Import Amazon products by ASIN with images and affiliate links.

Usage:
  python manage.py import_amazon_products --curated              # all 5 guides (~39 products)
  python manage.py import_amazon_products --curated --batch feeding
  python manage.py import_amazon_products --list-batches
  python manage.py import_amazon_products --asin B00MRK2WIQ      # PA-API (needs keys)
"""
from django.core.management.base import BaseCommand

from reviews.amazon import (
    BROWSE_NODES,
    build_affiliate_url,
    fetch_product_by_asin,
    is_api_configured,
    search_items,
)
from reviews.curated_catalog import get_all_asins, get_guides, list_batches
from reviews.images import EDITORIAL_IMAGES
from reviews.models import Category, Guide, Product

BADGES = [
    Product.AwardBadge.OUR_PICK,
    Product.AwardBadge.RUNNER_UP,
    Product.AwardBadge.BUDGET_PICK,
    Product.AwardBadge.NONE,
]


class Command(BaseCommand):
    help = "Import Amazon products with images and affiliate links"

    def add_arguments(self, parser):
        parser.add_argument("--max-price", type=int, default=100)
        parser.add_argument("--count", type=int, default=10)
        parser.add_argument("--asin", type=str, help="Import a single ASIN via PA-API")
        parser.add_argument(
            "--curated",
            action="store_true",
            help="Import curated catalog (works without PA-API keys)",
        )
        parser.add_argument(
            "--batch",
            type=str,
            default="all",
            help=f"Which catalog batch to import: all, {', '.join(list_batches())}",
        )
        parser.add_argument(
            "--list-batches",
            action="store_true",
            help="Show available curated batches and product counts",
        )
        parser.add_argument(
            "--refresh",
            action="store_true",
            help="Update existing products (re-apply affiliate tag and images)",
        )

    def handle(self, *args, **options):
        if options["list_batches"]:
            self._list_batches()
            return

        if options["asin"]:
            self._import_single(options["asin"])
            return

        if options["curated"] or not is_api_configured():
            if not options["curated"] and not is_api_configured():
                self.stdout.write(
                    self.style.WARNING(
                        "PA-API keys not set — using curated import. "
                        "Add AMAZON_ACCESS_KEY + AMAZON_SECRET_KEY for live Amazon search."
                    )
                )
            batch = options["batch"]
            if batch != "all" and batch not in list_batches():
                self.stdout.write(
                    self.style.ERROR(
                        f"Unknown batch '{batch}'. Use --list-batches to see options."
                    )
                )
                return
            created, updated, guides = self._import_curated(batch)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Done: {created} new, {updated} updated across {guides} guide(s). "
                    f"({Product.objects.count()} products total in database)"
                )
            )
            return

        self._import_via_api(options)

    def _list_batches(self):
        self.stdout.write("Curated catalog batches:\n")
        total = 0
        for guide_data in get_guides("all"):
            count = len(guide_data["products"])
            total += count
            featured = " (featured)" if guide_data.get("is_featured") else ""
            self.stdout.write(
                f"  {guide_data['batch']:8}  {count:2} products  — {guide_data['title']}{featured}"
            )
        self.stdout.write(f"\nTotal: {total} products across {len(get_guides('all'))} guides")
        self.stdout.write("\nExamples:")
        self.stdout.write("  python manage.py import_amazon_products --curated")
        self.stdout.write("  python manage.py import_amazon_products --curated --batch toys")

    def _get_or_create_guide(self, guide_data: dict) -> Guide:
        baby_cat, _ = Category.objects.get_or_create(
            slug="baby-and-kid", defaults={"name": "Kids & Baby"}
        )
        defaults = {
            "title": guide_data["title"],
            "trust_text": guide_data["trust_text"],
            "intro_text": guide_data["intro_text"],
            "category": baby_cat,
            "author_name": guide_data["author_name"],
            "is_featured": guide_data.get("is_featured", False),
        }
        if guide_data.get("is_featured"):
            defaults["featured_image_url"] = EDITORIAL_IMAGES["guide_baby_kids"]

        guide, created = Guide.objects.get_or_create(
            slug=guide_data["slug"],
            defaults=defaults,
        )
        if not created:
            for field, value in defaults.items():
                setattr(guide, field, value)
            guide.save()

        if guide_data.get("is_featured"):
            Guide.objects.exclude(pk=guide.pk).update(is_featured=False)

        return guide

    def _import_curated(self, batch: str):
        created = 0
        updated = 0
        guide_count = 0

        for guide_data in get_guides(batch):
            guide = self._get_or_create_guide(guide_data)
            guide_count += 1
            self.stdout.write(f"\n[{guide_data['batch']}] {guide.title}")

            for data in guide_data["products"]:
                price = data["price"]
                price_display = f"${price:.2f}"
                if data.get("original_price") and data["original_price"] > price:
                    price_display = f"On Sale: ${price:.2f}"

                _, was_created = Product.objects.update_or_create(
                    asin=data["asin"],
                    defaults={
                        "name": data["name"],
                        "guide": guide,
                        "award_badge": data.get("award_badge", Product.AwardBadge.NONE),
                        "description": data["description"],
                        "pros": data["pros"],
                        "cons": data["cons"],
                        "price": price,
                        "original_price": data.get("original_price"),
                        "price_display": price_display,
                        "merchant": "Amazon",
                        "image_url": data["image_url"],
                        "affiliate_url": build_affiliate_url(data["asin"]),
                        "is_daily_deal": data.get("is_daily_deal", False),
                    },
                )
                if was_created:
                    created += 1
                    marker = "+"
                else:
                    updated += 1
                    marker = "~"
                self.stdout.write(f"  {marker} {data['name'][:55]}")

        featured = Guide.objects.filter(is_featured=True).first()
        if featured:
            featured.featured_image_url = EDITORIAL_IMAGES["guide_baby_kids"]
            featured.save(update_fields=["featured_image_url"])

        return created, updated, guide_count

    def _import_via_api(self, options):
        guide_data = get_guides("core")[0]
        guide = self._get_or_create_guide(guide_data)
        imported = 0
        badge_idx = 0

        for node_name, node_id in BROWSE_NODES.items():
            self.stdout.write(f"Searching: {node_name}")
            items = search_items(
                node_id, max_price=options["max_price"], item_count=options["count"]
            )
            for item in items:
                if not item.get("asin"):
                    continue
                badge = BADGES[badge_idx % len(BADGES)]
                badge_idx += 1
                self._save_product(guide, item, badge)
                imported += 1
                self.stdout.write(f"  + {item['name'][:60]}")

        self.stdout.write(self.style.SUCCESS(f"Imported {imported} products via PA-API."))

    def _save_product(self, guide, item, badge):
        Product.objects.update_or_create(
            asin=item["asin"],
            defaults={
                "name": item["name"],
                "guide": guide,
                "award_badge": badge,
                "description": item["name"],
                "pros": "Highly rated on Amazon\nPrime eligible",
                "cons": "Price may change",
                "price": item.get("price"),
                "original_price": item.get("original_price"),
                "price_display": item.get("price_display", "See price on Amazon"),
                "merchant": "Amazon",
                "image_url": item.get("image_url", ""),
                "affiliate_url": item.get("affiliate_url", ""),
                "is_daily_deal": bool(
                    item.get("original_price")
                    and item.get("price")
                    and item["original_price"] > item["price"]
                ),
            },
        )

    def _import_single(self, asin):
        if is_api_configured():
            data = fetch_product_by_asin(asin)
            if data:
                guide = self._get_or_create_guide(get_guides("core")[0])
                self._save_product(guide, data, Product.AwardBadge.NONE)
                self.stdout.write(self.style.SUCCESS(f"Imported: {data['name']}"))
                return

        self.stdout.write(self.style.ERROR(f"PA-API not configured or ASIN {asin} not found."))
