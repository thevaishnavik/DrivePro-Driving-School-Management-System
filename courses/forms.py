
from django import forms
from .models import Course


class CourseForm(forms.ModelForm):

    class Meta:
        model = Course

        fields = [
            'name',
            'vehicle_type',
            'gear_type',
            'description',
            'duration_days',
            'fees',
            'is_active',
        ]

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course name'
            }),

            'vehicle_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'gear_type': forms.Select(attrs={
                'class': 'form-select'
            }),

            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter course description'
            }),

            'duration_days': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter duration in days',
                'min': 1
            }),

            'fees': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter course fees',
                'min': 0,
                'step': '0.01'
            }),

            'is_active': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
