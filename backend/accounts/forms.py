from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, AgentProfile

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'user_type', 'password1', 'password2']

class AgentProfileForm(forms.ModelForm):
    class Meta:
        model = AgentProfile
        fields = ['badge_number', 'department', 'is_active']