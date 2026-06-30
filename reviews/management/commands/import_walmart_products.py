"""Import curated Walmart baby products with affiliate links."""
from django.core.management.base import BaseCommand

from reviews.affiliates import refresh_product_affiliate_url
from reviews.models import Category, Guide, Product
from reviews.walmart import is_walmart_configured
from reviews.walmart_catalog import WALMART_GUIDE, WALMART_PRODUCTS


class Command(BaseCommand):
    help = "Import curated Walmart baby products (no API required)"

    def handle(self, *args, **options):
        if not is_walmart_configured():
            self.stdout.write(
                self.style.WARNING(
                    "WALMART_GOTO_BASE not set — products will use plain Walmart URLs. "
                    "Add your Impact link prefix after Walmart Affiliates approval."
                )
            )

        baby_cat, _ = Category.objects.get_or_create(
            slug="baby-and-kid", defaults={"name": "Kids & Baby"}
        )

        guide, _ = Guide.objects.get_or_create(
            slug=WALMART_GUIDE["slug"],
            defaults={
                **WALMART_GUIDE,
                "category": baby_cat,
            },
        )
        if not _:
            for field in ("title", "trust_text", "intro_text", "author_name", "is_featured"):
                setattr(guide, field, WALMART_GUIDE[field])
            guide.category = baby_cat
            guide.save()

        created = 0
        updated = 0
        self.stdout.write(f"\n[Walmart] {guide.title}")

        for data in WALMART_PRODUCTS:
            price = data["price"]
            price_display = f"${price:.2f}"
            if data.get("original_price") and data["original_price"] > price:
                price_display = f"On Sale: ${price:.2f}"

            product, was_created = Product.objects.update_or_create(
                walmart_item_id=data["walmart_item_id"],
                merchant=Product.Merchant.WALMART,
                defaults={
                    "name": data["name"],
                    "guide": guide,
                    "asin": "",
                    "award_badge": data.get("award_badge", Product.AwardBadge.NONE),
                    "description": data["description"],
                    "pros": data["pros"],
                    "cons": data["cons"],
                    "price": price,
                    "original_price": data.get("original_price"),
                    "price_display": price_display,
                    "image_url": data["image_url"],
                    "is_daily_deal": data.get("is_daily_deal", False),
                },
            )
            refresh_product_affiliate_url(product)
            product.save(update_fields=["affiliate_url"])

            if was_created:
                created += 1
                marker = "+"
            else:
                updated += 1
                marker = "~"
            self.stdout.write(f"  {marker} {data['name'][:55]}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {created} new, {updated} updated Walmart products "
                f"({Product.objects.filter(merchant=Product.Merchant.WALMART).count()} total)."
            )
        )
