from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import path, include, re_path
from django.views.generic import TemplateView
from django.views.static import serve

from .sitemaps import SITEMAPS

admin.site.site_header = 'Администрирование сайта "AgencyWEB"'
admin.site.site_title = 'AgencyWEB'
admin.site.index_title = 'Управление контентом и заявками'

# Корневая маршрутизация проекта: админка, SEO-файлы и приложения
urlpatterns = [
    path('admin/', admin.site.urls),

    path('sitemap.xml', sitemap, {'sitemaps': SITEMAPS}, name='sitemap_xml'),
    path(
        'robots.txt',
        TemplateView.as_view(template_name='robots.txt', content_type='text/plain'),
        name='robots',
    ),

    path('account/', include('accounts.urls')),
    path('orders/', include('orders.urls')),
    path('', include('main.urls')),
]

handler404 = 'main.views.custom_404'

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')
else:
    urlpatterns += [
        re_path(r'^uploads/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT}),
    ]