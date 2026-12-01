from django.urls import path

from . import views

# Маршруты оформления и обработки заявок, переписки и аналитики (Ф6-Ф9, Ф17)
urlpatterns = [
    path('create/', views.request_create, name='request_create'),
    path('my/', views.MyRequestsView.as_view(), name='my_requests'),
    path('my/<int:pk>/', views.request_detail, name='request_detail'),

    path('staff/', views.StaffRequestsView.as_view(), name='staff_requests'),
    path('staff/<int:pk>/', views.staff_request_update, name='staff_request_update'),
    path('staff/client/new/', views.staff_create_client, name='staff_create_client'),

    path('analytics/', views.analytics, name='analytics'),
    path('analytics/csv/', views.analytics_csv, name='analytics_csv'),
]