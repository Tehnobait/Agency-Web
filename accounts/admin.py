from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User

from .models import Profile


# Встроенный блок редактирования профиля внутри карточки пользователя в админ-панели
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Профиль'
    fields = ('phone', 'company', 'prefers_accessible_theme')


# Расширенная админ-панель пользователей с отображением роли и полей профиля
class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]
    list_display = ('username', 'get_full_name', 'email', 'get_role', 'is_active', 'date_joined')
    list_filter = ('is_active', 'is_superuser', 'groups')

    @admin.display(description='Роль')
    def get_role(self, obj):
        return obj.profile.role if hasattr(obj, 'profile') else '-'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)


# Отдельный раздел просмотра профилей пользователей в админ-панели
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'company', 'role')
    search_fields = ('user__username', 'user__email', 'phone', 'company')
