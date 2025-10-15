from django import forms
from .models import Vehicle

class VehicleForm(forms.ModelForm):
    class Meta:
        model = Vehicle
        fields = [
            'plate_number', 'vehicle_type', 'make', 'model', 'year', 
            'color', 'engine_number', 'chassis_number', 'owner_name',
            'owner_contact', 'owner_address', 'registration_date'
        ]
        widgets = {
            'registration_date': forms.DateInput(attrs={'type': 'date'}),
            'owner_address': forms.Textarea(attrs={'rows': 3}),
        }

class PlateVerificationForm(forms.Form):
    plate_number = forms.CharField(
        max_length=15,
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter plate number (e.g., ABC123)',
            'autofocus': True
        })
    )

class ImageUploadForm(forms.Form):
    plate_image = forms.ImageField(
        required=True,
        widget=forms.FileInput(attrs={
            'class': 'form-control',
            'accept': 'image/*'
        })
    )