from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User

from .models import Profile


# Вспомогательная проверка номера телефона на наличие 11 цифр
def validate_phone_digits(phone):
    digits = ''.join(ch for ch in phone if ch.isdigit())
    if len(digits) != 11:
        raise forms.ValidationError('Номер телефона должен содержать 11 цифр.')
    return phone


# Форма входа пользователя в личный кабинет по e-mail или логину (Ф9)
class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label='E-mail или логин',
        widget=forms.TextInput(attrs={'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )


# Форма самостоятельной регистрации клиента с проверкой согласия по 152-ФЗ (Ф9)
class RegisterForm(UserCreationForm):
    first_name = forms.CharField(label='Имя', max_length=60)
    last_name = forms.CharField(label='Фамилия', max_length=60, required=False)
    email = forms.EmailField(label='E-mail')
    phone = forms.CharField(label='Телефон', max_length=20)
    consent = forms.BooleanField(
        label='Я согласен на обработку персональных данных',
        error_messages={'required': 'Без согласия регистрация невозможна.'},
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email', 'phone', 'password1', 'password2', 'consent')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким e-mail уже зарегистрирован.')
        return email

    def clean_phone(self):
        return validate_phone_digits(self.cleaned_data['phone'])

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        user.is_active = True
        if commit:
            user.save()
            user.profile.phone = self.cleaned_data['phone']
            user.profile.save()
        return user


# Форма создания учетной записи клиента сотрудником при обращении по телефону (Ф9)
class StaffClientForm(forms.ModelForm):
    phone = forms.CharField(label='Телефон', max_length=20)
    comment = forms.CharField(
        label='Суть обращения', required=False, widget=forms.Textarea(attrs={'rows': 3})
    )

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'email')
        labels = {'first_name': 'Имя', 'last_name': 'Фамилия', 'email': 'E-mail'}

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Пользователь с таким e-mail уже существует.')
        return email

    def clean_phone(self):
        return validate_phone_digits(self.cleaned_data['phone'])

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            user.profile.phone = self.cleaned_data['phone']
            user.profile.save()
        return user


# Форма редактирования контактных данных и настроек доступности в профиле (Ф9, Ф14)
class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(label='Имя', max_length=60)
    last_name = forms.CharField(label='Фамилия', max_length=60, required=False)

    class Meta:
        model = Profile
        fields = ('phone', 'company', 'prefers_accessible_theme')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '')
        return validate_phone_digits(phone) if phone else phone

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        if commit:
            user.save()
            profile.save()
        return profile
