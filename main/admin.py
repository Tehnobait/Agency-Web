from django.contrib import admin
from django.utils.html import format_html

from .models import (ServiceCategory, Service, PortfolioCase, CaseImage,
                     ArticleCategory, Tag, Article, Review, Banner, ContactMessage)


# Настройка раздела категорий услуг в админ-панели
@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'order', 'services_count')
    prepopulated_fields = {'slug': ('name',)}
    ordering = ('order',)

    @admin.display(description='Услуг в категории')
    def services_count(self, obj):
        return obj.services.count()


# Управление каталогом услуг в админ-панели
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'price_from', 'guests_range',
                    'is_popular', 'views')
    list_filter = ('category', 'is_popular')
    list_editable = ('is_popular',)
    search_fields = ('title', 'short_description', 'content')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Основное', {'fields': ('category', 'title', 'slug', 'short_description')}),
        ('Содержание', {'fields': ('content',)}),
        ('Параметры', {'fields': ('price_from', 'guests_min', 'guests_max', 'prep_days')}),
        ('Изображение', {'fields': ('image', 'alt_text')}),
        ('Публикация', {'fields': ('is_popular',)}),
    )

    @admin.display(description='Гостей')
    def guests_range(self, obj):
        return f'{obj.guests_min}–{obj.guests_max}'


# Встроенная форма загрузки фотогалереи внутри карточки кейса
class CaseImageInline(admin.TabularInline):
    model = CaseImage
    extra = 3
    fields = ('image', 'alt_text', 'order')


# Управление кейсами портфолио в админ-панели
@admin.register(PortfolioCase)
class PortfolioCaseAdmin(admin.ModelAdmin):
    list_display = ('title', 'event_type', 'guests', 'event_date',
                    'is_published', 'views')
    list_filter = ('event_type', 'is_published')
    list_editable = ('is_published',)
    search_fields = ('title', 'task', 'result', 'big_idea')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [CaseImageInline]
    fieldsets = (
        ('Основное', {'fields': ('title', 'slug', 'event_type', 'service',
                                 'event_date', 'guests', 'budget')}),
        ('Концепция', {'fields': ('big_idea', 'slogan', 'activities', 'nominations')}),
        ('Описание', {'fields': ('task', 'result')}),
        ('Обложка', {'fields': ('cover', 'alt_text')}),
        ('Публикация', {'fields': ('is_published',)}),
    )


# Настройка справочника категорий публикаций
@admin.register(ArticleCategory)
class ArticleCategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    prepopulated_fields = {'slug': ('name',)}


# Настройка справочника тегов
@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name',)
    prepopulated_fields = {'slug': ('name',)}


# Управление новостями и статьями в админ-панели
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title', 'kind', 'category', 'published_at', 'is_published', 'views')
    list_filter = ('kind', 'category', 'is_published', 'tags')
    list_editable = ('is_published',)
    search_fields = ('title', 'lead', 'body')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    date_hierarchy = 'published_at'


# Управление отзывами и массовая модерация (Ф5)
@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('author_name', 'event_type', 'rating', 'is_approved', 'created')
    list_filter = ('is_approved', 'event_type', 'rating')
    list_editable = ('is_approved',)
    search_fields = ('author_name', 'text')
    actions = ['approve_selected', 'reject_selected']

    @admin.action(description='Одобрить выбранные отзывы')
    def approve_selected(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'Одобрено отзывов: {updated}')

    @admin.action(description='Снять с публикации')
    def reject_selected(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'Снято с публикации: {updated}')


# Управление баннерами с превью изображений в списке (Ф15)
@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'preview', 'is_active', 'start_at', 'end_at', 'order')
    list_filter = ('is_active',)
    list_editable = ('is_active', 'order')

    @admin.display(description='Превью')
    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height:40px">', obj.image.url)
        return '—'


# Просмотр входящих сообщений с формы контактов без права редактирования (Ф16)
@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'subject', 'is_processed', 'created')
    list_filter = ('is_processed',)
    list_editable = ('is_processed',)
    search_fields = ('name', 'email', 'text')
    readonly_fields = ('name', 'email', 'phone', 'subject', 'text', 'consent', 'created')