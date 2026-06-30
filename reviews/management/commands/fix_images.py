"""Fix broken product and guide images with reliable Unsplash URLs."""
from django.core.management.base import BaseCommand

from reviews.images import IMAGES, image_for_product
from reviews.models import BlogPost, Guide, Product


class Command(BaseCommand):
    help = "Update all product and guide images to working URLs"

    def handle(self, *args, **options):
        product_count = 0
        for product in Product.objects.all():
            product.image_url = image_for_product(product.name)
            product.save(update_fields=["image_url"])
            product_count += 1

        guide_images = {
            "best-laptops-2026": IMAGES["laptop"],
            "best-baby-kids-picks-under-100": IMAGES["baby"],
        }
        guide_count = 0
        for guide in Guide.objects.all():
            guide.featured_image_url = guide_images.get(guide.slug, IMAGES["default"])
            guide.save(update_fields=["featured_image_url"])
            guide_count += 1

        blog_count = 0
        for blog in BlogPost.objects.all():
            if not blog.featured_image_url or "amazon" in blog.featured_image_url:
                blog.featured_image_url = IMAGES.get("blog_nursery", IMAGES["default"])
                blog.save(update_fields=["featured_image_url"])
                blog_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Updated {product_count} products, {guide_count} guides, {blog_count} blogs."
            )
        )
