from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from main.models import Service, PortfolioCase, Article


# Карта статических разделов сайта для поисковых систем (Ф12)
class StaticSitemap(Sitemap):
    priority = 0.8
    changefreq = 'weekly'

    def items(self):
        return ['home', 'services', 'portfolio', 'news', 'reviews', 'contacts', 'sitemap_page']

    def location(self, item):
        return reverse(item)


# Карта страниц услуг агентства для sitemap.xml
class ServiceSitemap(Sitemap):
    priority = 0.9
    changefreq = 'monthly'

    def items(self):
        return Service.objects.all()


# Карта опубликованных кейсов портфолио для sitemap.xml
class CaseSitemap(Sitemap):
    priority = 0.7
    changefreq = 'monthly'

    def items(self):
        return PortfolioCase.objects.filter(is_published=True)


# Карта опубликованных новостей и статей для sitemap.xml
class ArticleSitemap(Sitemap):
    priority = 0.6
    changefreq = 'weekly'

    def items(self):
        return Article.objects.filter(is_published=True)

    def lastmod(self, obj):
        return obj.published_at


SITEMAPS = {
    'static': StaticSitemap,
    'services': ServiceSitemap,
    'cases': CaseSitemap,
    'articles': ArticleSitemap,
}
