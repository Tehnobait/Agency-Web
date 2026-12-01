from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F, Q
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.generic import ListView, DetailView, TemplateView, FormView

from orders.forms import RequestForm
from .forms import ContactForm, ReviewForm, SearchForm
from .models import (Service, ServiceCategory, PortfolioCase, Article,
                     ArticleCategory, Tag, Review, Banner, EVENT_TYPES)


# Главная страница: баннеры, выборка услуг, кейсов, статей и форма заявки (Ф1)
class HomeView(TemplateView):
    template_name = 'main/home.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx.update({
            'banners': Banner.current(),
            'popular_services': Service.objects.select_related('category')
                                               .filter(is_popular=True)[:3],
            'cases': PortfolioCase.objects.filter(is_published=True)[:3],
            'articles': Article.objects.select_related('category')
                                       .filter(is_published=True)[:3],
            'reviews': Review.objects.filter(is_approved=True)[:2],
            'request_form': RequestForm(),
            'page_title': 'Организация праздников под ключ',
        })
        return ctx


# Каталог услуг с фильтрацией по категориям и пагинацией (Ф2)
class ServiceListView(ListView):
    model = Service
    template_name = 'main/service_list.html'
    context_object_name = 'services'
    paginate_by = settings.PAGINATE_BY

    def get_queryset(self):
        qs = Service.objects.select_related('category')
        slug = self.request.GET.get('category')
        if slug:
            qs = qs.filter(category__slug=slug)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ServiceCategory.objects.all()
        ctx['active_category'] = self.request.GET.get('category', '')
        ctx['page_title'] = 'Услуги'
        ctx['breadcrumbs'] = [('Услуги', None)]
        return ctx


# Детальная страница услуги с подсчетом просмотров и похожими услугами (Ф2)
class ServiceDetailView(DetailView):
    model = Service
    template_name = 'main/service_detail.html'
    context_object_name = 'service'

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        Service.objects.filter(pk=obj.pk).update(views=F('views') + 1)
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        s = self.object
        ctx['related'] = Service.objects.filter(category=s.category).exclude(pk=s.pk)[:3]
        ctx['cases'] = s.cases.filter(is_published=True)[:3]
        ctx['request_form'] = RequestForm(initial={'service': s})
        ctx['page_title'] = s.title
        ctx['breadcrumbs'] = [('Услуги', 'services'), (s.title, None)]
        return ctx


# Список кейсов портфолио с фильтром по типу мероприятия (Ф3)
class CaseListView(ListView):
    model = PortfolioCase
    template_name = 'main/case_list.html'
    context_object_name = 'cases'
    paginate_by = settings.PAGINATE_BY

    def get_queryset(self):
        qs = PortfolioCase.objects.filter(is_published=True)
        t = self.request.GET.get('type')
        if t:
            qs = qs.filter(event_type=t)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['event_types'] = EVENT_TYPES
        ctx['active_type'] = self.request.GET.get('type', '')
        ctx['page_title'] = 'Портфолио'
        ctx['breadcrumbs'] = [('Портфолио', None)]
        return ctx


# Детальная страница кейса портфолио с фотогалереей (Ф3)
class CaseDetailView(DetailView):
    model = PortfolioCase
    template_name = 'main/case_detail.html'
    context_object_name = 'case'

    def get_queryset(self):
        return PortfolioCase.objects.filter(is_published=True).prefetch_related('images')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        PortfolioCase.objects.filter(pk=obj.pk).update(views=F('views') + 1)
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        c = self.object
        ctx['related'] = PortfolioCase.objects.filter(
            is_published=True, event_type=c.event_type).exclude(pk=c.pk)[:3]
        ctx['request_form'] = RequestForm(initial={'service': c.service})
        ctx['page_title'] = c.title
        ctx['breadcrumbs'] = [('Портфолио', 'portfolio'), (c.title, None)]
        return ctx


# Лента новостей и статей с фильтрацией по категориям, тегам и типу (Ф4)
class ArticleListView(ListView):
    model = Article
    template_name = 'main/article_list.html'
    context_object_name = 'articles'
    paginate_by = settings.PAGINATE_BY

    def get_queryset(self):
        qs = Article.objects.select_related('category').prefetch_related('tags') \
                            .filter(is_published=True)
        cat = self.request.GET.get('category')
        tag = self.request.GET.get('tag')
        kind = self.request.GET.get('kind')
        if cat:
            qs = qs.filter(category__slug=cat)
        if tag:
            qs = qs.filter(tags__slug=tag)
        if kind in ('news', 'article'):
            qs = qs.filter(kind=kind)
        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ArticleCategory.objects.all()
        ctx['tags'] = Tag.objects.all()
        ctx['active_category'] = self.request.GET.get('category', '')
        ctx['active_tag'] = self.request.GET.get('tag', '')
        ctx['page_title'] = 'Новости и статьи'
        ctx['breadcrumbs'] = [('Новости и статьи', None)]
        return ctx


# Детальная страница новости или статьи (Ф4)
class ArticleDetailView(DetailView):
    model = Article
    template_name = 'main/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        return Article.objects.filter(is_published=True).select_related('category')

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        Article.objects.filter(pk=obj.pk).update(views=F('views') + 1)
        return obj

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        a = self.object
        ctx['related'] = Article.objects.filter(
            is_published=True, category=a.category).exclude(pk=a.pk)[:3]
        ctx['page_title'] = a.title
        ctx['breadcrumbs'] = [('Новости и статьи', 'news'), (a.title, None)]
        return ctx


# Список одобренных отзывов и форма добавления нового (Ф5)
class ReviewListView(ListView):
    model = Review
    template_name = 'main/review_list.html'
    context_object_name = 'reviews'
    paginate_by = 10

    def get_queryset(self):
        return Review.objects.filter(is_approved=True)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['form'] = ReviewForm()
        ctx['page_title'] = 'Отзывы'
        ctx['breadcrumbs'] = [('Отзывы', None)]
        return ctx


# Обработка отправки нового отзыва авторизованным пользователем (Ф5)
@login_required
def review_create(request):
    if request.method != 'POST':
        return redirect('reviews')
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.author_name = request.user.get_full_name() or request.user.username
        review.is_approved = False
        review.save()
        messages.success(request,
                         'Спасибо! Отзыв отправлен на модерацию и появится после проверки.')
    else:
        messages.error(request, 'Проверьте заполнение полей отзыва.')
    return redirect('reviews')


# Страница контактов и обработка формы обратной связи (Ф16)
class ContactsView(FormView):
    template_name = 'main/contacts.html'
    form_class = ContactForm
    success_url = '/contacts/?sent=1'

    def form_valid(self, form):
        form.save()
        messages.success(self.request,
                         'Сообщение отправлено. Мы ответим в течение рабочего дня.')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = 'Контакты'
        ctx['breadcrumbs'] = [('Контакты', None)]
        return ctx


# Сквозной поиск по услугам, кейсам, публикациям и отзывам (Ф11)
class SearchView(TemplateView):
    template_name = 'main/search.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        form = SearchForm(self.request.GET or None)
        q = ''
        if form.is_valid():
            q = (form.cleaned_data.get('q') or '').strip()
        ctx['form'] = form
        ctx['query'] = q
        ctx['page_title'] = f'Поиск: {q}' if q else 'Поиск по сайту'
        ctx['breadcrumbs'] = [('Поиск', None)]

        if len(q) >= 2:
            ctx['services'] = Service.objects.filter(
                Q(title__icontains=q) | Q(short_description__icontains=q)
                | Q(content__icontains=q))
            ctx['cases'] = PortfolioCase.objects.filter(
                Q(title__icontains=q) | Q(task__icontains=q)
                | Q(result__icontains=q) | Q(big_idea__icontains=q),
                is_published=True)
            ctx['articles'] = Article.objects.filter(
                Q(title__icontains=q) | Q(lead__icontains=q) | Q(body__icontains=q),
                is_published=True)
            ctx['reviews'] = Review.objects.filter(text__icontains=q, is_approved=True)
            ctx['total'] = sum(ctx[k].count() for k in
                               ('services', 'cases', 'articles', 'reviews'))
        else:
            ctx['total'] = None
        return ctx


# JSON-эндпоинт для живых подсказок в строке поиска (Ф11)
def search_suggest(request):
    q = request.GET.get('q', '').strip()
    data = []
    if len(q) >= 2:
        for s in Service.objects.filter(title__icontains=q)[:4]:
            data.append({'title': s.title, 'url': s.get_absolute_url(), 'type': 'Услуга'})
        for c in PortfolioCase.objects.filter(title__icontains=q,
                                              is_published=True)[:3]:
            data.append({'title': c.title, 'url': c.get_absolute_url(), 'type': 'Кейс'})
        for a in Article.objects.filter(title__icontains=q, is_published=True)[:3]:
            data.append({'title': a.title, 'url': a.get_absolute_url(),
                         'type': 'Публикация'})
    return JsonResponse({'results': data})


# HTML-карта сайта, формируемая динамически из записей БД (Ф12)
class SitemapPageView(TemplateView):
    template_name = 'sitemap_page.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['categories'] = ServiceCategory.objects.prefetch_related('services')
        ctx['cases'] = PortfolioCase.objects.filter(is_published=True)
        ctx['articles'] = Article.objects.filter(is_published=True)
        ctx['article_categories'] = ArticleCategory.objects.all()
        ctx['page_title'] = 'Карта сайта'
        ctx['breadcrumbs'] = [('Карта сайта', None)]
        return ctx


# Страница политики обработки персональных данных (152-ФЗ)
class PrivacyView(TemplateView):
    template_name = 'main/privacy.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = 'Политика обработки персональных данных'
        ctx['breadcrumbs'] = [('Политика обработки персональных данных', None)]
        return ctx


# Переключение стандартной темы и версии для слабовидящих (Ф14)
def set_theme(request, theme):
    theme = theme if theme in ('default', 'accessible') else 'default'
    request.session['theme'] = theme
    target = request.META.get('HTTP_REFERER') or '/'
    response = redirect(target)
    response.set_cookie('theme', theme, max_age=60 * 60 * 24 * 365, samesite='Lax')
    return response


# Пользовательский обработчик ошибки 404 (Ф13)
def custom_404(request, exception):
    ctx = {
        'requested_path': request.path,
        'popular_services': Service.objects.filter(is_popular=True)[:3],
        'page_title': 'Страница не найдена',
    }
    return render(request, '404.html', ctx, status=404)