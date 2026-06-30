"""Download product images locally and refresh database image URLs."""
import shutil

from django.core.management.base import BaseCommand

from reviews.affiliates import refresh_product_affiliate_url
from reviews.models import Product
from reviews.product_images import (
    PRODUCT_IMAGES_DIR,
    download_product_image,
    download_walmart_product_image,
    local_image_path,
    local_walmart_image_url,
    resolve_product_image_url,
    resolve_walmart_image_url,
)


class Command(BaseCommand):
    help = "Download product images to static/ and update image_url fields"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset",
            action="store_true",
            help="Delete all cached images in static/images/products/ before downloading",
        )
        parser.add_argument(
            "--skip-download",
            action="store_true",
            help="Only update DB URLs (use existing local files or remote URLs)",
        )

    def handle(self, *args, **options):
        if options["reset"] and PRODUCT_IMAGES_DIR.exists():
            shutil.rmtree(PRODUCT_IMAGES_DIR)
            self.stdout.write(self.style.WARNING("Removed cached product images."))

        PRODUCT_IMAGES_DIR.mkdir(parents=True, exist_ok=True)

        downloaded = 0
        updated = 0
        failed = 0

        for product in Product.objects.all():
            if product.merchant == Product.Merchant.WALMART and product.walmart_item_id:
                local_url = None
                if not options["skip_download"]:
                    local_url = download_walmart_product_image(
                        product.walmart_item_id, product.image_url
                    )
                    if local_url:
                        downloaded += 1
                        self.stdout.write(f"  + [Walmart] {product.name[:50]}")
                    elif local_walmart_image_url(product.walmart_item_id):
                        local_url = local_walmart_image_url(product.walmart_item_id)
                    else:
                        failed += 1
                        self.stdout.write(
                            self.style.WARNING(f"  ! [Walmart] {product.name[:50]} (remote URL)")
                        )

                product.image_url = resolve_walmart_image_url(
                    product.walmart_item_id, product.image_url
                )
            elif product.asin:
                local_url = None
                if not options["skip_download"]:
                    local_url = download_product_image(product.asin, product.name)
                    if local_url:
                        downloaded += 1
                        self.stdout.write(f"  + [Amazon] {product.name[:50]}")
                    elif local_image_path(product.asin).exists():
                        local_url = f"/static/images/products/{product.asin}.jpg"
                    else:
                        failed += 1
                        self.stdout.write(
                            self.style.WARNING(f"  ! [Amazon] {product.name[:50]} (remote URL)")
                        )

                product.image_url = resolve_product_image_url(product.asin, product.name)
            else:
                continue

            refresh_product_affiliate_url(product)
            product.save(update_fields=["image_url", "affiliate_url"])
            updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {downloaded} downloaded, {updated} URLs updated, {failed} without local cache."
            )
        )
        self.stdout.write(
            "Tip: Add AMAZON_ACCESS_KEY + AMAZON_SECRET_KEY for real Amazon product photos via PA-API."
        )
