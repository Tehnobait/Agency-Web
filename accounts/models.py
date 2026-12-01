from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


# Дополнительные атрибуты профиля пользователя и определение его роли (сущность С12)
class Profile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name='profile', verbose_name='Пользователь'
    )
    phone = models.CharField('Телефон', max_length=20, blank=True)
    company = models.CharField('Организация', max_length=200, blank=True)
    prefers_accessible_theme = models.BooleanField(
        'Всегда использовать версию для слабовидящих', default=False
    )
    created = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'

    def __str__(self):
        return f'Профиль {self.user}'

    @property
    def role(self):
        if self.user.is_superuser:
            return 'Администратор'
        if self.user.groups.filter(name='Staff').exists():
            return 'Сотрудник'
        if self.user.groups.filter(name='Client').exists():
            return 'Клиент'
        return 'Пользователь'


# Автоматическое создание профиля при регистрации или первом сохранении пользователя
@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
    elif not hasattr(instance, 'profile'):
        Profile.objects.create(user=instance)
