from django.contrib import messages
from django.db.models import Case, F, FloatField, Q, When
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import DetailView, ListView

from .amazon import get_redirect_url
from .deals_filters import filter_deals_queryset, get_deals_filter_context, build_query_string
from .models import BlogPost, Category, ClickEvent, Guide, Product, Subscriber


class DealsListView(ListView):
    model = Product
    template_name = "reviews/deals_list.html"
    context_object_name = "products"
    paginate_by = 24

    def get_queryset(self):
        qs, self._filter_params = filter_deals_queryset(self.request)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_deals_filter_context(self._filter_params))
        context["total_unfiltered"] = Product.objects.count()
        page = self.request.GET.get("page", "")
        exclude = frozenset({"page"})
        if page:
            exclude = frozenset()
        context["pagination_query"] = build_query_string(self._filter_params, exclude=frozenset({"page"}))
        context["hero_chips"] = [
            {"label": "Daily deals", "url": reverse("deals_list") + "?deals=1"},
            {"label": "Under $50", "url": reverse("deals_list") + "?price=25-50"},
            {"label": "Amazon", "url": reverse("deals_list") + "?merchant=Amazon"},
        ]
        params = self._filter_params
        has_filters = any(
            params.get(k)
            for k in ("q", "deals", "category", "guide", "merchant", "badge", "price", "min_price", "max_price")
        )
        context["show_featured_strip"] = not has_filters and not self.request.GET.get("page")
        if context["show_featured_strip"]:
            context["featured_deals"] = (
                Product.objects.filter(is_daily_deal=True)
                .select_related("guide", "guide__category")
                .annotate(
                    savings_pct=Case(
                        When(
                            price__isnull=False,
                            original_price__isnull=False,
                            original_price__gt=F("price"),
                            then=(F("original_price") - F("price")) * 100 / F("original_price"),
                        ),
                        default=0,
                        output_field=FloatField(),
                    )
                )
                .order_by("-savings_pct", "-click_count")[:4]
            )
        else:
            context["featured_deals"] = []
        return context

    def render_to_response(self, context, **response_kwargs):
        if self.request.headers.get("X-Requested-With") == "XMLHttpRequest":
            if self.request.headers.get("X-Deals-Append") == "1":
                return render(
                    self.request,
                    "reviews/partials/deals_append.html",
                    context,
                    **response_kwargs,
                )
            return render(
                self.request,
                "reviews/partials/deals_results.html",
                context,
                **response_kwargs,
            )
        return super().render_to_response(context, **response_kwargs)


class HomeView(ListView):
    template_name = "reviews/home.html"
    context_object_name = "latest_guides"

    def get_queryset(self):
        return Guide.objects.select_related("category").exclude(is_featured=True)[:4]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_guide"] = (
            Guide.objects.filter(is_featured=True).select_related("category").first()
        )
        latest = Guide.objects.select_related("category").order_by("-updated_at").first()
        context["latest_guide_url"] = (
            reverse("guide_detail", kwargs={"slug": latest.slug}) if latest else None
        )
        context["daily_deals"] = Product.objects.filter(is_daily_deal=True).order_by("-created_at")[:6]
        context["total_products"] = Product.objects.count()
        context["total_daily_deals"] = Product.objects.filter(is_daily_deal=True).count()
        context["latest_blogs"] = BlogPost.objects.select_related("category")[:4]
        context["featured_blog"] = BlogPost.objects.filter(is_featured=True).select_related("category").first()
        return context


class GuideDetailView(DetailView):
    model = Guide
    template_name = "reviews/guide_detail.html"
    context_object_name = "guide"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return Guide.objects.select_related("category").prefetch_related("products")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["related_guides"] = (
            Guide.objects.filter(category=self.object.category)
            .exclude(pk=self.object.pk)
            .select_related("category")[:4]
        )
        return context


class CategoryListView(ListView):
    model = Guide
    template_name = "reviews/category_list.html"
    context_object_name = "guides"

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs["slug"])
        return Guide.objects.filter(category=self.category).select_related("category")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["category"] = self.category
        return context


class BlogListView(ListView):
    model = BlogPost
    template_name = "reviews/blog_list.html"
    context_object_name = "blogs"
    paginate_by = 12

    def get_queryset(self):
        qs = BlogPost.objects.select_related("category").prefetch_related("recommended_products")
        category_slug = self.request.GET.get("category", "").strip()
        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.order_by("name")
        context["active_category"] = self.request.GET.get("category", "").strip()
        return context


class BlogDetailView(DetailView):
    model = BlogPost
    template_name = "reviews/blog_detail.html"
    context_object_name = "blog"
    slug_field = "slug"
    slug_url_kwarg = "slug"

    def get_queryset(self):
        return BlogPost.objects.select_related("category").prefetch_related("recommended_products")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["more_blogs"] = (
            BlogPost.objects.exclude(pk=self.object.pk)
            .select_related("category")[:3]
        )
        return context


class SearchView(ListView):
    template_name = "reviews/search.html"
    context_object_name = "guides"
    paginate_by = 12

    def get_queryset(self):
        self.query = self.request.GET.get("q", "").strip()
        if not self.query:
            return Guide.objects.none()
        return (
            Guide.objects.filter(
                Q(title__icontains=self.query) | Q(intro_text__icontains=self.query)
            )
            .select_related("category")
            .distinct()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.query
        if self.query:
            context["products"] = Product.objects.filter(name__icontains=self.query)[:12]
            context["blogs"] = BlogPost.objects.filter(
                Q(title__icontains=self.query) | Q(body__icontains=self.query)
            )[:6]
        else:
            context["products"] = Product.objects.none()
            context["blogs"] = BlogPost.objects.none()
        return context


def track_and_redirect(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    product.click_count += 1
    product.save(update_fields=["click_count"])

    ip = request.META.get("REMOTE_ADDR", "")
    ClickEvent.objects.create(
        product=product,
        ip_hash=ClickEvent.hash_ip(ip),
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:512],
        referrer=request.META.get("HTTP_REFERER", "")[:512],
    )

    return HttpResponseRedirect(get_redirect_url(product))


def guides_by_category(request):
    category_slug = request.GET.get("category", "").strip()
    qs = Guide.objects.filter(products__isnull=False).select_related("category").distinct().order_by("title")
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    guides = [{"slug": g.slug, "title": g.title} for g in qs]
    return JsonResponse({"guides": guides})


def subscribe(request):
    if request.method != "POST":
        return redirect("home")

    email = request.POST.get("email", "").strip().lower()
    next_url = request.POST.get("next", "/")

    if not email:
        messages.error(request, "Please enter a valid email address.")
        return redirect(next_url)

    _, created = Subscriber.objects.get_or_create(email=email)
    if created:
        messages.success(request, "You're subscribed! Watch your inbox for deals.")
    else:
        messages.info(request, "You're already on our list.")

    return redirect(next_url)
