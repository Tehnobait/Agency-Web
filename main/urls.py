from django.urls import path

from . import views

# Маршруты сайта: разделы каталога, поиск, карта сайта и смена темы
urlpatterns = [
    path('', views.HomeView.as_view(), name='home'),

    path('services/', views.ServiceListView.as_view(), name='services'),
    path('services/<slug:slug>/', views.ServiceDetailView.as_view(), name='service_detail'),

    path('portfolio/', views.CaseListView.as_view(), name='portfolio'),
    path('portfolio/<slug:slug>/', views.CaseDetailView.as_view(), name='case_detail'),

    path('news/', views.ArticleListView.as_view(), name='news'),
    path('news/<slug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),

    path('reviews/', views.ReviewListView.as_view(), name='reviews'),
    path('reviews/add/', views.review_create, name='review_create'),

    path('contacts/', views.ContactsView.as_view(), name='contacts'),
    path('privacy/', views.PrivacyView.as_view(), name='privacy'),

    path('search/', views.SearchView.as_view(), name='search'),
    path('search/suggest/', views.search_suggest, name='search_suggest'),

    path('sitemap/', views.SitemapPageView.as_view(), name='sitemap_page'),
    path('set-theme/<str:theme>/', views.set_theme, name='set_theme'),
]