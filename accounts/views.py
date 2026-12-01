from django.contrib import messages as flash
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetConfirmView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from orders.models import Request
from .forms import LoginForm, RegisterForm, ProfileForm
from .models import Profile


# Вход пользователя в личный кабинет по e-mail или логину (Ф9)
class SiteLoginView(LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True
    extra_context = {
        'page_title': 'Вход в личный кабинет',
        'breadcrumbs': [('Вход', None)],
    }


# Выход пользователя из учетной записи с перенаправлением на главную
class SiteLogoutView(LogoutView):
    next_page = reverse_lazy('home')


# Самостоятельная регистрация клиента с автоматическим входом в личный кабинет (Ф9)
class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    extra_context = {
        'page_title': 'Регистрация',
        'breadcrumbs': [('Регистрация', None)],
    }

    def form_valid(self, form):
        user = form.save()
        group, _ = Group.objects.get_or_create(name='Client')
        group.user_set.add(user)
        login(self.request, user)
        flash.success(self.request, 'Регистрация завершена. Добро пожаловать в личный кабинет!')
        return redirect('profile')


# Установка пароля по одноразовой ссылке для клиентов, созданных сотрудником (Ф9)
class SetPasswordConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_set.html'
    success_url = reverse_lazy('login')
    extra_context = {'page_title': 'Установка пароля'}

    def form_valid(self, form):
        flash.success(self.request, 'Пароль установлен. Теперь можно войти.')
        return super().form_valid(form)


# Личный кабинет пользователя: просмотр последних заявок и редактирование профиля (Ф7, Ф9, Ф14)
class ProfileView(UpdateView):
    model = Profile
    form_class = ProfileForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        profile, _ = Profile.objects.get_or_create(user=self.request.user)
        return profile

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['requests'] = Request.objects.filter(user=self.request.user)[:5]
        ctx['requests_total'] = Request.objects.filter(user=self.request.user).count()
        ctx['page_title'] = 'Личный кабинет'
        ctx['breadcrumbs'] = [('Личный кабинет', None)]
        return ctx

    def form_valid(self, form):
        flash.success(self.request, 'Данные профиля сохранены.')
        return super().form_valid(form)


profile_view = login_required(ProfileView.as_view())
