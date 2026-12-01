from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse
from django.utils import timezone

EVENT_TYPES = [
    ('wedding', 'Свадьба'),
    ('kids', 'Детский праздник'),
    ('anniversary', 'Юбилей'),
    ('corporate', 'Корпоративное мероприятие'),
    ('public', 'Публичное событие'),
]


# Справочник категорий услуг (сущность С1)
class ServiceCategory(models.Model):
    name = models.CharField('Название', max_length=120)
    slug = models.SlugField('ЧПУ', unique=True)
    description = models.CharField('Описание', max_length=300, blank=True)
    order = models.PositiveSmallIntegerField('Порядок вывода', default=0)

    class Meta:
        verbose_name = 'Категория услуг'
        verbose_name_plural = 'Категории услуг'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return f"{reverse('services')}?category={self.slug}"


# Каталог услуг агентства (сущность С2)
class Service(models.Model):
    category = models.ForeignKey(ServiceCategory, on_delete=models.PROTECT,
                                 related_name='services', verbose_name='Категория')
    title = models.CharField('Название услуги', max_length=200)
    slug = models.SlugField('ЧПУ', unique=True)
    short_description = models.CharField('Краткое описание', max_length=300)
    content = models.TextField('Состав работ и подробное описание')
    price_from = models.DecimalField('Бюджет от, руб.', max_digits=10, decimal_places=2)
    guests_min = models.PositiveSmallIntegerField('Гостей от', default=1)
    guests_max = models.PositiveSmallIntegerField('Гостей до', default=100)
    prep_days = models.PositiveSmallIntegerField('Срок подготовки, дней', default=14)
    image = models.ImageField('Изображение', upload_to='services/%Y/%m/', blank=True)
    alt_text = models.CharField('Текстовая альтернатива изображения', max_length=200,
                                blank=True,
                                help_text='Обязательно для доступности (ГОСТ Р 52872)')
    is_popular = models.BooleanField('Показывать на главной', default=False)
    views = models.PositiveIntegerField('Просмотры', default=0, editable=False)
    created = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'
        ordering = ['-is_popular', 'title']
        indexes = [models.Index(fields=['slug']), models.Index(fields=['category'])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('service_detail', kwargs={'slug': self.slug})


# Кейсы реализованных мероприятий для портфолио (сущность С3)
class PortfolioCase(models.Model):
    title = models.CharField('Название кейса', max_length=200)
    slug = models.SlugField('ЧПУ', unique=True)
    event_type = models.CharField('Тип мероприятия', max_length=20, choices=EVENT_TYPES)
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL,
                                related_name='cases', verbose_name='Связанная услуга')
    task = models.TextField('Задача клиента')
    big_idea = models.CharField('Общая идея (Big Idea)', max_length=300, blank=True)
    slogan = models.CharField('Слоган мероприятия', max_length=200, blank=True)
    activities = models.TextField('Перечень активностей', blank=True)
    nominations = models.TextField('Система номинаций', blank=True)
    result = models.TextField('Результат')
    guests = models.PositiveSmallIntegerField('Число гостей', default=0)
    budget = models.DecimalField('Бюджет, руб.', max_digits=10, decimal_places=2,
                                 null=True, blank=True)
    event_date = models.DateField('Дата проведения', null=True, blank=True)
    cover = models.ImageField('Обложка', upload_to='cases/%Y/%m/', blank=True)
    alt_text = models.CharField('Текстовая альтернатива обложки', max_length=200, blank=True)
    is_published = models.BooleanField('Опубликован', default=True)
    views = models.PositiveIntegerField('Просмотры', default=0, editable=False)
    created = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Кейс портфолио'
        verbose_name_plural = 'Портфолио'
        ordering = ['-event_date', '-created']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('case_detail', kwargs={'slug': self.slug})


# Дополнительные фотографии галереи кейса (сущность С13)
class CaseImage(models.Model):
    case = models.ForeignKey(PortfolioCase, on_delete=models.CASCADE,
                             related_name='images', verbose_name='Кейс')
    image = models.ImageField('Изображение', upload_to='cases/gallery/%Y/%m/')
    alt_text = models.CharField('Текстовая альтернатива', max_length=200)
    order = models.PositiveSmallIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Изображение кейса'
        verbose_name_plural = 'Изображения кейса'
        ordering = ['order']

    def __str__(self):
        return f'{self.case.title} — {self.alt_text}'


# Справочник категорий новостей и статей (сущность С4)
class ArticleCategory(models.Model):
    name = models.CharField('Название', max_length=120)
    slug = models.SlugField('ЧПУ', unique=True)

    class Meta:
        verbose_name = 'Категория публикаций'
        verbose_name_plural = 'Категории публикаций'
        ordering = ['name']

    def __str__(self):
        return self.name


# Теги для группировки публикаций (сущность С14)
class Tag(models.Model):
    name = models.CharField('Тег', max_length=60)
    slug = models.SlugField('ЧПУ', unique=True)

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return self.name


# Новости и экспертные статьи агентства (сущность С5)
class Article(models.Model):
    KIND = [('news', 'Новость'), ('article', 'Статья')]

    category = models.ForeignKey(ArticleCategory, on_delete=models.PROTECT,
                                 related_name='articles', verbose_name='Категория')
    tags = models.ManyToManyField(Tag, blank=True, related_name='articles',
                                  verbose_name='Теги')
    kind = models.CharField('Тип материала', max_length=10, choices=KIND, default='article')
    title = models.CharField('Заголовок', max_length=220)
    slug = models.SlugField('ЧПУ', unique=True)
    lead = models.CharField('Лид (краткий анонс)', max_length=300)
    body = models.TextField('Текст материала')
    image = models.ImageField('Изображение', upload_to='articles/%Y/%m/', blank=True)
    alt_text = models.CharField('Текстовая альтернатива изображения', max_length=200,
                                blank=True)
    is_published = models.BooleanField('Опубликовано', default=True)
    published_at = models.DateTimeField('Дата публикации', default=timezone.now)
    views = models.PositiveIntegerField('Просмотры', default=0, editable=False)

    class Meta:
        verbose_name = 'Новость / статья'
        verbose_name_plural = 'Новости и статьи'
        ordering = ['-published_at']
        indexes = [models.Index(fields=['slug']), models.Index(fields=['-published_at'])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('article_detail', kwargs={'slug': self.slug})


# Отзывы клиентов с премодерацией перед публикацией (сущность С6)
class Review(models.Model):
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name='reviews', verbose_name='Пользователь')
    author_name = models.CharField('Имя автора', max_length=120)
    event_type = models.CharField('Тип мероприятия', max_length=20, choices=EVENT_TYPES)
    rating = models.PositiveSmallIntegerField('Оценка (1–5)', default=5)
    text = models.TextField('Текст отзыва')
    is_approved = models.BooleanField('Одобрен к публикации', default=False)
    created = models.DateTimeField('Оставлен', auto_now_add=True)

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created']

    def __str__(self):
        return f'{self.author_name} — {self.get_event_type_display()}'

    @property
    def stars(self):
        return '★' * self.rating + '☆' * (5 - self.rating)


# Рекламные баннеры главной страницы с ограничением дат показа (сущность С7)
class Banner(models.Model):
    title = models.CharField('Заголовок', max_length=200)
    subtitle = models.CharField('Подзаголовок', max_length=300, blank=True)
    image = models.ImageField('Изображение', upload_to='banners/', blank=True)
    alt_text = models.CharField('Текстовая альтернатива', max_length=200, blank=True)
    url = models.CharField('Ссылка', max_length=300, blank=True)
    button_text = models.CharField('Текст кнопки', max_length=60, blank=True)
    is_active = models.BooleanField('Активен', default=True)
    start_at = models.DateField('Показывать с', null=True, blank=True)
    end_at = models.DateField('Показывать до', null=True, blank=True)
    order = models.PositiveSmallIntegerField('Порядок', default=0)

    class Meta:
        verbose_name = 'Баннер'
        verbose_name_plural = 'Баннеры'
        ordering = ['order']

    def __str__(self):
        return self.title

    @classmethod
    def current(cls):
        today = timezone.localdate()
        qs = cls.objects.filter(is_active=True)
        return qs.filter(
            models.Q(start_at__isnull=True) | models.Q(start_at__lte=today)
        ).filter(
            models.Q(end_at__isnull=True) | models.Q(end_at__gte=today)
        )


# Обращения пользователей с формы обратной связи (сущность С8)
class ContactMessage(models.Model):
    name = models.CharField('Имя', max_length=120)
    email = models.EmailField('E-mail')
    phone = models.CharField('Телефон', max_length=20, blank=True)
    subject = models.CharField('Тема', max_length=200, blank=True)
    text = models.TextField('Сообщение')
    consent = models.BooleanField('Согласие на обработку персональных данных')
    is_processed = models.BooleanField('Обработано', default=False)
    created = models.DateTimeField('Получено', auto_now_add=True)

    class Meta:
        verbose_name = 'Сообщение с формы контактов'
        verbose_name_plural = 'Сообщения с формы контактов'
        ordering = ['-created']

    def __str__(self):
        return f'{self.name} ({self.created:%d.%m.%Y %H:%M})'