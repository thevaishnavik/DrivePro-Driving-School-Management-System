
from django import forms
from django.db.models import Sum
from decimal import Decimal

from .models import Payment


class PaymentForm(forms.ModelForm):

    class Meta:
        model = Payment

        fields = [
            'enrollment',
            'amount',
            'payment_method',
            'payment_status',
            'transaction_id',
            'payment_date',
            'remarks'
        ]

        widgets = {
            'enrollment': forms.Select(attrs={
                'class': 'form-select'
            }),
            'amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01'
            }),
            'payment_method': forms.Select(attrs={
                'class': 'form-select'
            }),
            'payment_status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'transaction_id': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'payment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'remarks': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        enrollment = cleaned_data.get('enrollment')
        amount = cleaned_data.get('amount')
        payment_status = cleaned_data.get('payment_status')

        if amount is not None and amount <= 0:
            self.add_error('amount', 'Payment amount must be greater than zero.')

        if enrollment and amount and amount > 0 and payment_status == 'COMPLETED':

            existing_payments = enrollment.payments.filter(
                payment_status='COMPLETED'
            )

            if self.instance.pk:
                existing_payments = existing_payments.exclude(
                    pk=self.instance.pk
                )

            total_paid = existing_payments.aggregate(
                total=Sum('amount')
            )['total'] or Decimal('0.00')

            remaining = enrollment.total_fee - total_paid

            if amount > remaining:
                self.add_error(
                    'amount',
                    f'Payment exceeds the remaining course balance of ₹{remaining}.'
                )

        return cleaned_data
