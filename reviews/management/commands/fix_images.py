"""Refresh product images (local cache) and editorial hero images."""
from django.core.management.base import BaseCommand

from reviews.affiliates import refresh_product_affiliate_url
from reviews.images import editorial_image_for_blog, editorial_image_for_guide
from reviews.models import BlogPost, Guide, Product
from reviews.product_images import (
    local_image_url,
    local_walmart_image_url,
    resolve_product_image_url,
    resolve_walmart_image_url,
)


class Command(BaseCommand):
    help = "Update product, guide, and blog images"

    def handle(self, *args, **options):
        product_count = 0
        for product in Product.objects.all():
            if product.merchant == Product.Merchant.WALMART and product.walmart_item_id:
                product.image_url = resolve_walmart_image_url(
                    product.walmart_item_id, product.image_url
                )
            elif product.asin:
                product.image_url = resolve_product_image_url(product.asin, product.name)
            else:
                continue

            refresh_product_affiliate_url(product)
            product.save(update_fields=["image_url", "affiliate_url"])
            product_count += 1
            if product.merchant == Product.Merchant.WALMART:
                cached = "local" if local_walmart_image_url(product.walmart_item_id) else "remote"
            else:
                cached = "local" if local_image_url(product.asin) else "remote"
            self.stdout.write(f"  Product ({cached}): {product.name[:50]}")

        guide_count = 0
        for guide in Guide.objects.all():
            guide.featured_image_url = editorial_image_for_guide(guide.slug)
            guide.save(update_fields=["featured_image_url"])
            guide_count += 1
            self.stdout.write(f"  Guide: {guide.title[:50]}")

        blog_count = 0
        for blog in BlogPost.objects.all():
            blog.featured_image_url = editorial_image_for_blog(blog.slug)
            blog.save(update_fields=["featured_image_url"])
            blog_count += 1
            self.stdout.write(f"  Blog: {blog.title[:50]}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Updated {product_count} products, {guide_count} guides, {blog_count} blogs."
            )
        )
