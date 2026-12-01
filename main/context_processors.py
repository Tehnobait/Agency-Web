from django.conf import settings

from main.models import ServiceCategory
from orders.models import Message


# Передает во все шаблоны активную тему, меню услуг, контакты и счетчик непрочитанных сообщений (Ф8, Ф14)
def site_context(request):
    theme = request.session.get('theme') or request.COOKIES.get('theme') or 'default'
    if theme not in ('default', 'accessible'):
        theme = 'default'

    unread = 0
    is_staff_member = False
    if request.user.is_authenticated:
        is_staff_member = (
            request.user.is_superuser or request.user.groups.filter(name='Staff').exists()
        )
        if is_staff_member:
            unread = Message.objects.filter(is_read=False).exclude(author=request.user).count()
        else:
            unread = (
                Message.objects.filter(request__user=request.user, is_read=False)
                .exclude(author=request.user)
                .count()
            )

    return {
        'theme': theme,
        'menu_categories': ServiceCategory.objects.all(),
        'site_name': settings.SITE_NAME,
        'site_phone': settings.SITE_PHONE,
        'site_email': settings.SITE_EMAIL,
        'site_address': settings.SITE_ADDRESS,
        'unread_messages': unread,
        'is_staff_member': is_staff_member,
    }
