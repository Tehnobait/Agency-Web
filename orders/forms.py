from django import forms
from django.utils import timezone

from main.models import Service, EVENT_TYPES
from .models import Request, Message


# Форма подачи заявки на расчет мероприятия с валидацией по ТЗ и 152-ФЗ (Ф6)
class RequestForm(forms.ModelForm):
    consent = forms.BooleanField(
        label='Я согласен на обработку персональных данных',
        error_messages={'required': 'Без согласия отправка заявки невозможна.'},
    )

    class Meta:
        model = Request
        fields = ('name', 'phone', 'email', 'service', 'event_type',
                  'event_date', 'guests', 'budget', 'comment', 'consent')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Ваше имя', 'autocomplete': 'name'}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (___) ___-__-__', 'autocomplete': 'tel'}),
            'email': forms.EmailInput(attrs={'placeholder': 'name@example.com', 'autocomplete': 'email'}),
            'event_date': forms.DateInput(attrs={'type': 'date'}),
            'guests': forms.NumberInput(attrs={'min': 1, 'placeholder': 'например, 40'}),
            'budget': forms.NumberInput(attrs={'min': 0, 'step': 1000, 'placeholder': 'например, 150000'}),
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Пожелания, формат, площадка'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['service'].queryset = Service.objects.select_related('category')
        self.fields['service'].empty_label = '- не выбрано -'
        self.fields['service'].required = False
        self.fields['event_type'].choices = [('', '- не выбрано -')] + EVENT_TYPES
        self.fields['event_type'].required = False

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) != 11:
            raise forms.ValidationError('Номер телефона должен содержать 11 цифр.')
        return phone

    def clean_event_date(self):
        event_date = self.cleaned_data.get('event_date')
        if event_date and event_date < timezone.localdate():
            raise forms.ValidationError('Дата мероприятия не может быть в прошлом.')
        return event_date


# Форма отправки сообщения в переписке по заявке (Ф8)
class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ('text',)
        widgets = {'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Введите сообщение'})}
        labels = {'text': 'Сообщение'}


# Форма обработки заявки сотрудником: смена статуса, менеджера и бюджета (Ф7)
class StatusForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ('status', 'manager', 'budget')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['manager'].queryset = self.fields['manager'].queryset.filter(is_staff=True)
        self.fields['manager'].empty_label = '- не назначен -'
