import hashlib
import uuid
from decimal import Decimal

from django.conf import settings
from django.db import models


class Category(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Guide(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    trust_text = models.TextField()
    intro_text = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="guides")
    author_name = models.CharField(max_length=100, default="Editorial Team")
    featured_image_url = models.URLField(blank=True, default="")
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-updated_at"]

    def __str__(self):
        return self.title


class Product(models.Model):
    class Merchant(models.TextChoices):
        AMAZON = "Amazon", "Amazon"
        WALMART = "Walmart", "Walmart"

    class AwardBadge(models.TextChoices):
        OUR_PICK = "Our Pick", "Our Pick"
        RUNNER_UP = "Runner Up", "Runner Up"
        BUDGET_PICK = "Budget Pick", "Budget Pick"
        UPGRADE_PICK = "Upgrade Pick", "Upgrade Pick"
        NONE = "None", "None"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    asin = models.CharField(max_length=20, blank=True, default="", db_index=True)
    walmart_item_id = models.CharField(max_length=20, blank=True, default="", db_index=True)
    guide = models.ForeignKey(
        Guide,
        related_name="products",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    award_badge = models.CharField(
        max_length=20,
        choices=AwardBadge.choices,
        default=AwardBadge.NONE,
    )
    description = models.TextField()
    pros = models.TextField(help_text="Bullet points, separated by newlines")
    cons = models.TextField(help_text="Bullet points, separated by newlines")
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_display = models.CharField(max_length=50)
    merchant = models.CharField(
        max_length=100,
        choices=Merchant.choices,
        default=Merchant.AMAZON,
    )
    image_url = models.URLField()
    affiliate_url = models.URLField()
    is_daily_deal = models.BooleanField(default=False)
    click_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_pros_list(self):
        return [line.strip() for line in self.pros.splitlines() if line.strip()]

    def get_cons_list(self):
        return [line.strip() for line in self.cons.splitlines() if line.strip()]

    def badge_css_class(self):
        mapping = {
            "Our Pick": "bg-coral text-white",
            "Runner Up": "bg-navy text-white",
            "Budget Pick": "bg-sage text-white",
            "Upgrade Pick": "bg-gold text-navy",
            "None": "bg-stone-400 text-white",
        }
        return mapping.get(self.award_badge, "bg-stone-400 text-white")

    @property
    def discount_percent(self):
        if self.price and self.original_price and self.original_price > self.price:
            pct = (1 - float(self.price) / float(self.original_price)) * 100
            return round(pct)
        return None

    @property
    def has_discount(self):
        return self.discount_percent is not None and self.discount_percent > 0

    @property
    def checkout_cta(self) -> str:
        return f"Check Price on {self.merchant}"

    def save(self, *args, **kwargs):
        from .affiliates import refresh_product_affiliate_url

        refresh_product_affiliate_url(self)
        super().save(*args, **kwargs)


class ClickEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="click_events")
    clicked_at = models.DateTimeField(auto_now_add=True, db_index=True)
    ip_hash = models.CharField(max_length=64, blank=True, default="")
    user_agent = models.CharField(max_length=512, blank=True, default="")
    referrer = models.CharField(max_length=512, blank=True, default="")

    class Meta:
        ordering = ["-clicked_at"]

    def __str__(self):
        return f"{self.product.name} @ {self.clicked_at}"

    @staticmethod
    def hash_ip(ip_address):
        salt = settings.SECRET_KEY
        return hashlib.sha256(f"{salt}:{ip_address}".encode()).hexdigest()


class Subscriber(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-joined_at"]

    def __str__(self):
        return self.email


class BlogPost(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    excerpt = models.TextField(max_length=500)
    body = models.TextField()
    featured_image_url = models.URLField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="blog_posts")
    author_name = models.CharField(max_length=100, default="Editorial Team")
    recommended_products = models.ManyToManyField(Product, blank=True, related_name="blog_posts")
    is_featured = models.BooleanField(default=False)
    published_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-published_at"]

    def __str__(self):
        return self.title

    def get_body_paragraphs(self):
        return [p.strip() for p in self.body.split("\n\n") if p.strip()]
