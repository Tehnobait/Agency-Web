from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


# Генерация одноразовой защищенной ссылки с токеном пользователя
def _build_link(request, url_name, user):
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    path = reverse(url_name, kwargs={'uidb64': uid, 'token': token})
    return request.build_absolute_uri(path)


# Формирование ссылки на установку пароля для клиента, созданного сотрудником (Ф9)
def send_set_password_link(request, user):
    return _build_link(request, 'password_set_confirm', user)
