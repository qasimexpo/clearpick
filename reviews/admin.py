from django.contrib import admin
from django.utils.html import format_html

from .amazon import get_redirect_url, is_api_configured
from .models import BlogPost, Category, ClickEvent, Guide, Product, Subscriber


class ProductInline(admin.StackedInline):
    model = Product
    extra = 1
    fields = (
        "name",
        "merchant",
        "asin",
        "walmart_item_id",
        "award_badge",
        "description",
        "pros",
        "cons",
        "price",
        "original_price",
        "price_display",
        "image_url",
        "affiliate_url",
        "is_daily_deal",
        "click_count",
    )
    readonly_fields = ("click_count", "affiliate_url")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_featured", "author_name", "updated_at")
    list_filter = ("category", "is_featured")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "intro_text")
    fields = ("title", "slug", "category", "author_name", "is_featured", "featured_image_url", "trust_text", "intro_text")
    inlines = [ProductInline]


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "merchant",
        "asin",
        "walmart_item_id",
        "guide",
        "award_badge",
        "price",
        "is_daily_deal",
        "click_count",
        "tag_status",
    )
    list_filter = ("award_badge", "is_daily_deal", "merchant")
    search_fields = ("name", "asin", "walmart_item_id")
    readonly_fields = ("click_count", "created_at", "affiliate_link_preview")
    actions = ["import_from_asin"]

    @admin.display(description="Affiliate tag")
    def tag_status(self, obj):
        if obj.merchant == "Walmart":
            from reviews.walmart import is_walmart_configured

            if is_walmart_configured():
                return format_html('<span style="color:green;">Walmart Impact</span>')
            return format_html('<span style="color:orange;">Plain URL</span>')
        url = get_redirect_url(obj)
        tag = url.split("tag=")[-1] if "tag=" in url else "missing"
        if tag == "missing":
            return format_html('<span style="color:red;">No tag</span>')
        return format_html('<span style="color:green;">{}</span>', tag)

    @admin.display(description="Affiliate URL preview")
    def affiliate_link_preview(self, obj):
        return get_redirect_url(obj)

    @admin.action(description="Import details from ASIN via PA-API")
    def import_from_asin(self, request, queryset):
        if not is_api_configured():
            self.message_user(
                request,
                "PA-API not configured. Add AMAZON_ACCESS_KEY and AMAZON_SECRET_KEY to .env.",
                level="error",
            )
            return

        from .amazon import fetch_product_by_asin

        updated = 0
        for product in queryset:
            if not product.asin:
                continue
            data = fetch_product_by_asin(product.asin)
            if not data:
                continue
            for field in ("name", "image_url", "price", "original_price", "price_display", "affiliate_url"):
                if data.get(field) is not None:
                    setattr(product, field, data[field])
            product.save()
            updated += 1
        self.message_user(request, f"Updated {updated} product(s) from PA-API.")


@admin.register(ClickEvent)
class ClickEventAdmin(admin.ModelAdmin):
    list_display = ("product", "clicked_at", "referrer")
    list_filter = ("clicked_at",)
    search_fields = ("product__name",)
    readonly_fields = ("product", "clicked_at", "ip_hash", "user_agent", "referrer")
    date_hierarchy = "clicked_at"


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "author_name", "is_featured", "published_at")
    list_filter = ("category", "is_featured")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "excerpt", "body")
    filter_horizontal = ("recommended_products",)


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("email", "joined_at")
    search_fields = ("email",)
    readonly_fields = ("joined_at",)
