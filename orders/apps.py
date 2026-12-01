from django.apps import AppConfig


# Конфигурация приложения заявок и переписки
class OrdersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'orders'
    verbose_name = 'Заявки и сообщения'