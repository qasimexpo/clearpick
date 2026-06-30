"""Create and update site categories."""
from django.core.management.base import BaseCommand

from reviews.models import Category


CATEGORIES = [
    ("baby-and-kid", "Kids & Baby"),
    ("women", "Women"),
    ("cosmetics", "Cosmetics"),
    ("style", "Style"),
    ("it", "IT"),
]


class Command(BaseCommand):
    help = "Seed editorial categories for guides and blogs"

    def handle(self, *args, **options):
        created = 0
        updated = 0
        for slug, name in CATEGORIES:
            _, was_created = Category.objects.update_or_create(slug=slug, defaults={"name": name})
            if was_created:
                created += 1
                self.stdout.write(f"  + {name}")
            else:
                updated += 1
                self.stdout.write(f"  ~ {name}")

        self.stdout.write(
            self.style.SUCCESS(f"Done: {created} new, {updated} updated ({Category.objects.count()} total).")
        )
