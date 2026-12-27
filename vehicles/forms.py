
from django import forms
from .models import Vehicle


class VehicleForm(forms.ModelForm):

    class Meta:
        model = Vehicle

        fields = [
            'registration_number',
            'brand',
            'model',
            'vehicle_type',
            'manufacture_year',
            'insurance_expiry',
            'assigned_instructor',
            'status',
        ]

        widgets = {
            'registration_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter registration number (e.g. KL-07-AB-1234)'
            }),

            'brand': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter vehicle brand'
            }),

            'model': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter vehicle model'
            }),

            'vehicle_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'manufacture_year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter manufacture year',
                'min': 1900
            }),

            'insurance_expiry': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'assigned_instructor': forms.Select(attrs={
                'class': 'form-select'
            }),

            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
        }
