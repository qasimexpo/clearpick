from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import DetailView, ListView

from .amazon import get_redirect_url
from .models import BlogPost, Category, ClickEvent, Guide, Product, Subscriber


class HomeView(ListView):
    template_name = "reviews/home.html"
    context_object_name = "latest_guides"

    def get_queryset(self):
        return Guide.objects.select_related("category").exclude(is_featured=True)[:6]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["featured_guide"] = (
            Guide.objects.filter(is_featured=True).select_related("category").first()
            or Guide.objects.select_related("category").first()
        )
        context["daily_deals"] = Product.objects.filter(is_daily_deal=True)[:12]
        context["latest_blogs"] = BlogPost.objects.select_related("category")[:4]
        context["featured_blog"] = BlogPost.objects.filter(is_featured=True).select_related("category").first()
        context["category_sections"] = []
        for cat in Category.objects.prefetch_related("guides"):
            guides = list(cat.guides.select_related("category").order_by("-updated_at")[:4])
            if guides:
                context["category_sections"].append({"category": cat, "guides": guides})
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
        return BlogPost.objects.select_related("category").prefetch_related("recommended_products")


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
