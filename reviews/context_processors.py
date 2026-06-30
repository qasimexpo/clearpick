from django.conf import settings
from django.db.models import Prefetch

from .models import Category, Guide


def site_context(request):
    categories = Category.objects.prefetch_related(
        Prefetch(
            "guides",
            queryset=Guide.objects.order_by("-updated_at"),
            to_attr="recent_guides",
        )
    )
    return {
        "site_name": settings.SITE_NAME,
        "nav_categories": categories,
    }
