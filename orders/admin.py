from django.contrib import admin

from .models import Request, Message


# Встроенный просмотр истории переписки внутри карточки заявки (Ф8)
class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('author', 'text', 'created')
    can_delete = False


# Управление реестром заявок и массовая смена статусов в админ-панели (Ф7)
@admin.register(Request)
class RequestAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'name', 'phone', 'service', 'event_date',
        'guests', 'budget', 'status', 'manager', 'created',
    )
    list_filter = ('status', 'source', 'event_type', 'service')
    list_editable = ('status', 'manager')
    search_fields = ('name', 'phone', 'email', 'comment')
    date_hierarchy = 'created'
    inlines = [MessageInline]
    readonly_fields = ('created', 'updated', 'consent')
    fieldsets = (
        ('Клиент', {'fields': ('user', 'name', 'phone', 'email', 'consent')}),
        (
            'Мероприятие',
            {'fields': ('service', 'event_type', 'event_date', 'guests', 'budget', 'comment')},
        ),
        ('Обработка', {'fields': ('status', 'manager', 'source', 'created', 'updated')}),
    )
    actions = ['mark_work', 'mark_done']

    @admin.action(description='Перевести в статус "В работе"')
    def mark_work(self, request, queryset):
        self.message_user(request, f'Обновлено: {queryset.update(status="work")}')

    @admin.action(description='Перевести в статус "Выполнена"')
    def mark_done(self, request, queryset):
        self.message_user(request, f'Обновлено: {queryset.update(status="done")}')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == 'manager':
            kwargs['queryset'] = db_field.related_model.objects.filter(is_staff=True)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


# Просмотр всех сообщений переписки по заявкам в админ-панели (Ф8)
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('request', 'author', 'short_text', 'is_read', 'created')
    list_filter = ('is_read',)
    search_fields = ('text',)

    @admin.display(description='Текст')
    def short_text(self, obj):
        return obj.text[:60] + ('...' if len(obj.text) > 60 else '')