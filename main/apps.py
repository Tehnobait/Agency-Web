from django.apps import AppConfig


# Конфигурация приложения сайта
class MainConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'main'
    verbose_name = 'Контент сайта'