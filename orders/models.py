from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse

from main.models import EVENT_TYPES, Service


# Реестр заявок на расчет и организацию мероприятий (сущность С9, Ф6, Ф7)
class Request(models.Model):
    STATUS = [
        ('new', 'Новая'),
        ('work', 'В работе'),
        ('approve', 'Согласование сметы'),
        ('done', 'Выполнена'),
        ('reject', 'Отклонена'),
    ]
    SOURCE = [
        ('site', 'Форма на сайте'),
        ('phone', 'Телефонное обращение'),
    ]

    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name='requests', verbose_name='Пользователь')
    manager = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL,
                                related_name='managed_requests', verbose_name='Менеджер')
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL,
                                verbose_name='Услуга')
    event_type = models.CharField('Тип мероприятия', max_length=20,
                                  choices=EVENT_TYPES, blank=True)
    name = models.CharField('Имя', max_length=120)
    phone = models.CharField('Телефон', max_length=20)
    email = models.EmailField('E-mail', blank=True)
    event_date = models.DateField('Дата мероприятия', null=True, blank=True)
    guests = models.PositiveSmallIntegerField('Число гостей', null=True, blank=True)
    budget = models.DecimalField('Бюджет, руб.', max_digits=10, decimal_places=2,
                                 null=True, blank=True)
    comment = models.TextField('Комментарий', blank=True)
    consent = models.BooleanField('Согласие на обработку персональных данных',
                                  default=False)
    status = models.CharField('Статус', max_length=10, choices=STATUS, default='new')
    source = models.CharField('Источник', max_length=10, choices=SOURCE, default='site')
    created = models.DateTimeField('Создана', auto_now_add=True)
    updated = models.DateTimeField('Изменена', auto_now=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'
        ordering = ['-created']
        indexes = [models.Index(fields=['status']), models.Index(fields=['-created'])]

    def __str__(self):
        return f'Заявка №{self.pk} — {self.name}'

    def get_absolute_url(self):
        return reverse('request_detail', kwargs={'pk': self.pk})

    @property
    def status_css(self):
        return {'new': 'badge-new', 'work': 'badge-work', 'approve': 'badge-approve',
                'done': 'badge-done', 'reject': 'badge-reject'}.get(self.status, '')

    @property
    def status_icon(self):
        #Дублирование статуса значком — смысл не передаётся только цветом
        return {'new': '●', 'work': '◐', 'approve': '◑',
                'done': '✓', 'reject': '✕'}.get(self.status, '')


# Сообщения переписки между клиентом и менеджером внутри заявки (сущность С10, Ф8)
class Message(models.Model):
    request = models.ForeignKey(Request, on_delete=models.CASCADE,
                                related_name='messages', verbose_name='Заявка')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='Автор')
    text = models.TextField('Сообщение')
    is_read = models.BooleanField('Прочитано', default=False)
    created = models.DateTimeField('Отправлено', auto_now_add=True)

    class Meta:
        verbose_name = 'Сообщение'
        verbose_name_plural = 'Сообщения'
        ordering = ['created']

    def __str__(self):
        return f'{self.author} → заявка №{self.request_id}'