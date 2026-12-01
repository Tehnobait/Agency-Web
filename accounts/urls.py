from django.urls import path

from . import views

# Маршруты аутентификации, регистрации, личного кабинета и установки пароля (Ф9)
urlpatterns = [
    path('login/', views.SiteLoginView.as_view(), name='login'),
    path('logout/', views.SiteLogoutView.as_view(), name='logout'),
    path('register/', views.RegisterView.as_view(), name='register'),

    path('', views.profile_view, name='profile'),

    path('set-password/<uidb64>/<token>/', views.SetPasswordConfirmView.as_view(),
         name='password_set_confirm'),
]
