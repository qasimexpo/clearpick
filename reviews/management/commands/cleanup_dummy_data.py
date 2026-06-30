"""Remove dummy products with broken/placeholder images and empty guides."""
from django.core.management.base import BaseCommand
from django.db.models import Q

from reviews.curated_catalog import get_all_asins
from reviews.models import BlogPost, Category, Guide, Product
from reviews.walmart_catalog import get_all_walmart_item_ids


class Command(BaseCommand):
    help = "Remove dummy products without valid ASINs/images"

    def handle(self, *args, **options):
        valid_asins = get_all_asins()
        valid_walmart_ids = get_all_walmart_item_ids()

        to_delete = Product.objects.exclude(
            Q(asin__in=valid_asins) | Q(walmart_item_id__in=valid_walmart_ids)
        )
        count = to_delete.count()
        names = list(to_delete.values_list("name", flat=True))
        to_delete.delete()

        for name in names:
            self.stdout.write(f"  Removed: {name}")

        for guide in Guide.objects.all():
            if not guide.products.exists():
                self.stdout.write(f"  Removed empty guide: {guide.title}")
                guide.delete()

        BlogPost.objects.filter(slug="laptop-buying-guide-2026").delete()

        for cat in Category.objects.all():
            if not cat.guides.exists() and not cat.blog_posts.exists():
                self.stdout.write(f"  Removed empty category: {cat.name}")
                cat.delete()

        baby_guide = Guide.objects.filter(slug="best-baby-kids-picks-under-100").first()
        if baby_guide:
            Guide.objects.update(is_featured=False)
            baby_guide.is_featured = True
            baby_guide.save(update_fields=["is_featured"])

        for blog in BlogPost.objects.all():
            valid = blog.recommended_products.filter(
                Q(asin__in=valid_asins) | Q(walmart_item_id__in=valid_walmart_ids)
            )
            blog.recommended_products.set(valid)

        self.stdout.write(
            self.style.SUCCESS(
                f"Removed {count} dummy products. "
                f"{Product.objects.count()} products remain."
            )
        )
