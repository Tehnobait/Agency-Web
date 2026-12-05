import csv

from django.contrib import messages as flash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.models import User, Group
from django.db.models import Count, Avg, Q
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView

from accounts.forms import StaffClientForm
from accounts.utils import send_set_password_link
from .forms import RequestForm, MessageForm, StatusForm
from .models import Request, Message


# Проверка принадлежности пользователя к группе сотрудников или администраторов
def is_staff_member(user):
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name='Staff').exists()
    )


# Миксин ограничения доступа к разделам обработки заявок (только для сотрудников)
class StaffRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        return is_staff_member(self.request.user)


# Обработка отправки заявки на расчет мероприятия с сайта (Ф6)
def request_create(request):
    if request.method != 'POST':
        return redirect('home')

    form = RequestForm(request.POST)
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or '/'

    if form.is_valid():
        obj = form.save(commit=False)
        if request.user.is_authenticated:
            obj.user = request.user
        obj.source = 'site'
        obj.save()

        flash.success(
            request,
            f'Заявка №{obj.pk} принята. Менеджер свяжется с вами в течение рабочего дня.',
        )
        return redirect(next_url)

    flash.error(request, 'Заявка не отправлена: проверьте правильность заполнения полей.')
    return render(request, 'main/home.html', {'request_form': form, 'form_errors': True})


# Список заявок текущего авторизованного клиента в личном кабинете (Ф7)
class MyRequestsView(LoginRequiredMixin, ListView):
    template_name = 'orders/my_requests.html'
    context_object_name = 'requests'
    paginate_by = 10

    def get_queryset(self):
        return Request.objects.filter(user=self.request.user).select_related('service', 'manager')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['page_title'] = 'Мои заявки'
        ctx['breadcrumbs'] = [('Личный кабинет', 'profile'), ('Мои заявки', None)]
        return ctx


# Карточка заявки и переписка между клиентом и менеджером (Ф8)
@login_required
def request_detail(request, pk):
    obj = get_object_or_404(Request.objects.select_related('service', 'manager', 'user'), pk=pk)
    staff = is_staff_member(request.user)
    if not staff and obj.user_id != request.user.id:
        raise Http404('Заявка не найдена')

    Message.objects.filter(request=obj, is_read=False).exclude(author=request.user).update(is_read=True)

    form = MessageForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        msg = form.save(commit=False)
        msg.request = obj
        msg.author = request.user
        msg.save()
        flash.success(request, 'Сообщение отправлено.')
        return redirect('request_detail', pk=obj.pk)

    return render(request, 'orders/request_detail.html', {
        'req': obj,
        'form': form,
        'messages_list': obj.messages.select_related('author'),
        'page_title': f'Заявка №{obj.pk}',
        'breadcrumbs': [
            ('Личный кабинет', 'profile'),
            ('Мои заявки', 'my_requests'),
            (f'Заявка №{obj.pk}', None),
        ],
    })


# Рабочее место сотрудника: реестр всех заявок с фильтрацией и поиском (Ф7)
class StaffRequestsView(StaffRequiredMixin, ListView):
    template_name = 'orders/staff_requests.html'
    context_object_name = 'requests'
    paginate_by = 20

    def get_queryset(self):
        qs = Request.objects.select_related('service', 'manager', 'user')
        status = self.request.GET.get('status')
        q = self.request.GET.get('q')
        if status:
            qs = qs.filter(status=status)
        if q:
            qs = qs.filter(
                Q(name__icontains=q)
                | Q(phone__icontains=q)
                | Q(email__icontains=q)
                | Q(comment__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['statuses'] = Request.STATUS
        ctx['active_status'] = self.request.GET.get('status', '')
        ctx['q'] = self.request.GET.get('q', '')
        ctx['counters'] = {
            code: Request.objects.filter(status=code).count() for code, _ in Request.STATUS
        }
        ctx['page_title'] = 'Обработка заявок'
        ctx['breadcrumbs'] = [('Личный кабинет', 'profile'), ('Обработка заявок', None)]
        return ctx


# Карточка обработки заявки сотрудником: смена статуса, менеджера и переписка (Ф7, Ф8)
@login_required
def staff_request_update(request, pk):
    if not is_staff_member(request.user):
        raise Http404
    obj = get_object_or_404(Request, pk=pk)
    form = StatusForm(request.POST or None, instance=obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        flash.success(request, f'Заявка №{obj.pk} обновлена.')
        return redirect('staff_request_update', pk=obj.pk)

    return render(request, 'orders/staff_request_detail.html', {
        'req': obj,
        'form': form,
        'message_form': MessageForm(),
        'messages_list': obj.messages.select_related('author'),
        'managers': User.objects.filter(groups__name='Staff'),
        'page_title': f'Обработка заявки №{obj.pk}',
        'breadcrumbs': [
            ('Обработка заявок', 'staff_requests'),
            (f'Заявка №{obj.pk}', None),
        ],
    })


# Регистрация клиента и создание заявки сотрудником при телефонном обращении (Ф9)
@login_required
def staff_create_client(request):
    if not is_staff_member(request.user):
        raise Http404
    form = StaffClientForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.username = form.cleaned_data['email']
        user.set_unusable_password()
        user.is_active = True
        user.save()
        group, _ = Group.objects.get_or_create(name='Client')
        group.user_set.add(user)

        req_obj = Request.objects.create(
            user=user,
            manager=request.user,
            name=user.get_full_name(),
            phone=form.cleaned_data['phone'],
            email=user.email,
            comment=form.cleaned_data.get('comment', ''),
            consent=True,
            source='phone',
            status='new',
        )

        link = send_set_password_link(request, user)
        flash.info(
            request,
            f'Клиент {user.get_full_name()} создан, заявка №{req_obj.pk} зарегистрирована в статусе "Новая". '
            f'Ссылка для установки пароля: {link}',
        )
        return redirect('staff_requests')

    return render(request, 'accounts/staff_create_client.html', {
        'form': form,
        'page_title': 'Создание учётной записи клиента',
        'breadcrumbs': [
            ('Обработка заявок', 'staff_requests'),
            ('Новый клиент', None),
        ],
    })


# Сводная аналитика по заявкам: конверсия, средний бюджет, распределение по месяцам (Ф17)
@login_required
def analytics(request):
    if not is_staff_member(request.user):
        raise Http404

    by_service = (
        Request.objects.values('service__title')
        .annotate(
            total=Count('id'),
            done=Count('id', filter=Q(status='done')),
            avg_budget=Avg('budget'),
        )
        .order_by('-total')
    )
    from collections import Counter
    month_counts = Counter(
        dt.strftime('%Y-%m') for dt in Request.objects.values_list('created', flat=True) if dt
    )
    by_month = [{'m': m, 'total': cnt} for m, cnt in sorted(month_counts.items())]
    by_status = Request.objects.values('status').annotate(total=Count('id')).order_by('-total')

    total = Request.objects.count()
    done = Request.objects.filter(status='done').count()

    return render(request, 'orders/analytics.html', {
        'by_service': by_service,
        'by_month': by_month,
        'by_status': dict(Request.STATUS),
        'status_rows': by_status,
        'total': total,
        'done': done,
        'conversion': round(done / total * 100, 1) if total else 0,
        'avg_budget': Request.objects.aggregate(a=Avg('budget'))['a'],
        'page_title': 'Аналитика заявок',
        'breadcrumbs': [('Личный кабинет', 'profile'), ('Аналитика', None)],
    })


# Экспорт реестра заявок в CSV-файл в кодировке UTF-8 с BOM для Excel (Ф17)
@login_required
def analytics_csv(request):
    if not is_staff_member(request.user):
        raise Http404
    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="requests.csv"'
    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'ID', 'Дата', 'Клиент', 'Телефон', 'E-mail', 'Услуга',
        'Тип', 'Дата мероприятия', 'Гостей', 'Бюджет',
        'Статус', 'Менеджер', 'Источник',
    ])
    for r in Request.objects.select_related('service', 'manager'):
        writer.writerow([
            r.pk, r.created.strftime('%d.%m.%Y %H:%M'), r.name, r.phone, r.email,
            r.service or '', r.get_event_type_display(),
            r.event_date or '', r.guests or '', r.budget or '',
            r.get_status_display(), r.manager or '', r.get_source_display(),
        ])
    return response
