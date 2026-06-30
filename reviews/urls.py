from django.urls import path

from . import views

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("deals/", views.DealsListView.as_view(), name="deals_list"),
    path("api/guides/", views.guides_by_category, name="guides_by_category"),
    path("guides/<slug:slug>/", views.GuideDetailView.as_view(), name="guide_detail"),
    path("category/<slug:slug>/", views.CategoryListView.as_view(), name="category_list"),
    path("blogs/", views.BlogListView.as_view(), name="blog_list"),
    path("blog/<slug:slug>/", views.BlogDetailView.as_view(), name="blog_detail"),
    path("search/", views.SearchView.as_view(), name="search"),
    path("out/<uuid:product_id>/", views.track_and_redirect, name="track_and_redirect"),
    path("subscribe/", views.subscribe, name="subscribe"),
]
