from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-12 pr-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': 'you@example.com',
        })
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 px-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': 'First name',
        })
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 px-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': 'Last name',
        })
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-20 pr-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': '6XX XXX XXX',
        })
    )
    role = forms.ChoiceField(
        choices=CustomUser.ROLE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 px-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all',
        })
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-12 pr-12 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': '••••••••',
        })
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-12 pr-12 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': '••••••••',
        })
    )

    class Meta:
        model = CustomUser
        fields = ('email', 'first_name', 'last_name', 'phone', 'role', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.phone = self.cleaned_data.get('phone', '')
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-12 pr-4 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': 'you@example.com',
            'autofocus': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'w-full bg-surface-container-high border-none rounded-2xl py-4 pl-12 pr-12 text-on-surface font-semibold focus:ring-2 focus:ring-primary-container transition-all placeholder:text-outline/50',
            'placeholder': '••••••••',
        })
    )
