from django import forms

from .models import Review, ContactMessage, EVENT_TYPES


# Форма обратной связи с проверкой согласия на обработку ПДн (Ф16, 152-ФЗ)
class ContactForm(forms.ModelForm):
    consent = forms.BooleanField(
        label='Я согласен на обработку персональных данных',
        error_messages={'required': 'Без согласия отправка сообщения невозможна.'})

    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'phone', 'subject', 'text', 'consent')
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Как к вам обращаться'}),
            'email': forms.EmailInput(attrs={'placeholder': 'name@example.com'}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (___) ___-__-__'}),
            'subject': forms.TextInput(attrs={'placeholder': 'Тема обращения'}),
            'text': forms.Textarea(attrs={'rows': 5,
                                          'placeholder': 'Текст сообщения'}),
        }


# Форма добавления отзыва авторизованным клиентом (Ф5)
class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(
        label='Оценка', coerce=int, initial=5,
        choices=[(i, '★' * i) for i in range(5, 0, -1)],
        widget=forms.RadioSelect)

    class Meta:
        model = Review
        fields = ('event_type', 'rating', 'text')
        widgets = {
            'text': forms.Textarea(attrs={'rows': 5,
                                          'placeholder': 'Расскажите о мероприятии'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['event_type'].choices = [('', '— выберите тип —')] + EVENT_TYPES


# Форма сквозного поиска по материалам сайта (Ф11)
class SearchForm(forms.Form):
    q = forms.CharField(
        label='Поиск по сайту', required=False, max_length=100,
        widget=forms.TextInput(attrs={
            'placeholder': 'Что вы ищете?', 'autocomplete': 'off',
            'aria-label': 'Поиск по сайту', 'id': 'site-search-input',
        }))