# leader/accounts/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, Post

class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('email', 'first_name', 'last_name') # No username

class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ('first_name', 'last_name', 'email', 'bio', 'profile_picture', 'cover_photo')

class EmailAuthenticationForm(AuthenticationForm):
    """
    Custom authentication form that uses email instead of username.
    """
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={'autofocus': True})
    )

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'code_snippet', 'time_complexity', 'difficulty']
        widgets = {
            'title': forms.TextInput(attrs={'id': 'problem-title'}),
            'code_snippet': forms.Textarea(attrs={'id': 'problem-code', 'rows': 10, 'placeholder': 'Paste your code here...'}),
            'time_complexity': forms.Select(attrs={'id': 'time-complexity'}),
            'difficulty': forms.Select(attrs={'id': 'difficulty-level'}),
        }