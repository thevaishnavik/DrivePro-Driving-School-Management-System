
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from bookings.models import CourseEnrollment
from .models import Payment
from .forms import PaymentForm
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from io import BytesIO
import os
from django.contrib.staticfiles import finders
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum, Q
from decimal import Decimal
from django.db import models
from payments.models import Payment



@staff_member_required
def manage_payments(request):

    search_query = request.GET.get('search', '').strip()

    payments = Payment.objects.select_related(
        'enrollment__student__user',
        'enrollment__course',
        'received_by'
    ).order_by('-id')

    if search_query:
        payments = payments.filter(
            models.Q(enrollment__student__user__first_name__icontains=search_query) |
            models.Q(enrollment__student__user__last_name__icontains=search_query) |
            models.Q(enrollment__student__user__username__icontains=search_query) |
            models.Q(enrollment__course__name__icontains=search_query) |
            models.Q(transaction_id__icontains=search_query) |
            models.Q(payment_status__icontains=search_query) |
            models.Q(payment_method__icontains=search_query)
        )

    return render(
        request,
        'dashboard/manage_payments.html',
        {
            'payments': payments,
            'search_query': search_query
        }
    )

@staff_member_required
def add_payment(request):

    if request.method == 'POST':
        form = PaymentForm(request.POST)

        if form.is_valid():
            payment = form.save(commit=False)
            payment.received_by = request.user
            payment.save()

            messages.success(request, 'Payment recorded successfully!')
            return redirect('manage_payments')

    else:
        form = PaymentForm()

    return render(
        request,
        'dashboard/add_payment.html',
        {'form': form}
    )


@staff_member_required
def edit_payment(request, payment_id):

    payment = get_object_or_404(Payment, id=payment_id)

    if request.method == 'POST':
        form = PaymentForm(request.POST, instance=payment)

        if form.is_valid():
            form.save()
            messages.success(request, 'Payment updated successfully!')
            return redirect('manage_payments')

    else:
        form = PaymentForm(instance=payment)

    return render(
        request,
        'dashboard/edit_payment.html',
        {'form': form, 'payment': payment}
    )


@staff_member_required
@require_POST
def delete_payment(request, payment_id):

    payment = get_object_or_404(Payment, id=payment_id)
    payment.delete()

    messages.success(request, 'Payment deleted successfully!')
    return redirect('manage_payments')





@staff_member_required
def course_balance(request):
    search = request.GET.get('q', '').strip()
    status = request.GET.get('status', '')

    enrollments = CourseEnrollment.objects.select_related(
        'student__user',
        'course'
    ).order_by('-id')

    # Search student name or username
    if search:
        search_words = search.split()

        for word in search_words:
            enrollments = enrollments.filter(
                Q(student__user__first_name__icontains=word) |
                Q(student__user__last_name__icontains=word) |
                Q(student__user__username__icontains=word)
            )

    enrollment_list = []

    for enrollment in enrollments:
        paid = enrollment.amount_paid
        balance = enrollment.remaining_balance

        if balance <= 0:
            enrollment.balance_status = 'PAID'
        elif paid > 0:
            enrollment.balance_status = 'PARTIAL'
        else:
            enrollment.balance_status = 'UNPAID'

        if status and enrollment.balance_status != status:
            continue

        enrollment_list.append(enrollment)

    return render(request, 'dashboard/course_balance.html', {
        'enrollments': enrollment_list,
        'search': search,
        'selected_status': status
    })



@staff_member_required
def payment_history(request, enrollment_id):
    enrollment = get_object_or_404(
        CourseEnrollment.objects.select_related(
            'student__user',
            'course'
        ),
        id=enrollment_id
    )

    payments = Payment.objects.filter(
        enrollment=enrollment
    ).select_related(
        'received_by'
    ).order_by('-payment_date', '-id')

    return render(request, 'dashboard/payment_history.html', {
        'enrollment': enrollment,
        'payments': payments
    })



@staff_member_required
def payment_receipt(request, payment_id):
    payment = get_object_or_404(
        Payment.objects.select_related(
            'enrollment__student__user',
            'enrollment__course',
            'received_by'
        ),
        id=payment_id
    )

    return render(request, 'dashboard/payment_receipt.html', {
        'payment': payment
    })


def link_callback(uri, rel):
    if uri.startswith('/static/'):
        path = finders.find(uri.replace('/static/', '', 1))
        if path:
            return os.path.abspath(path)

    return uri


def download_receipt(request, payment_id):
    payment = get_object_or_404(Payment, id=payment_id)

    template = get_template('dashboard/payment_receipt.html')
    context = {
        'payment': payment,
    }

    html = template.render(context, request)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = (
        f'attachment; filename="receipt_{payment.id}.pdf"'
    )

    pisa_status = pisa.CreatePDF(
        html,
        dest=response,
        link_callback=link_callback
    )

    if pisa_status.err:
        return HttpResponse('PDF generation failed')

    return response


def payment_reports(request):

    today = timezone.localdate()

    completed_payments = Payment.objects.filter(
        payment_status='COMPLETED'
    )

    # Total Collection
    total_collection = completed_payments.aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Today's Collection
    today_collection = completed_payments.filter(
        payment_date=today
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Monthly Collection
    month_collection = completed_payments.filter(
        payment_date__year=today.year,
        payment_date__month=today.month
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Pending Course Balance
    pending_balance = Decimal('0.00')

    enrollments = CourseEnrollment.objects.annotate(
        paid_amount=Sum(
            'payments__amount',
            filter=Q(payments__payment_status='COMPLETED')
        )
    )

    for enrollment in enrollments:
        paid = enrollment.paid_amount or Decimal('0.00')

        balance = enrollment.total_fee - paid

        if balance > 0:
            pending_balance += balance

    # Payment History Date Filter
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    payments = Payment.objects.select_related(
        'enrollment__student__user',
        'enrollment__course'
    ).order_by('-payment_date', '-id')

    if start_date:
        payments = payments.filter(payment_date__gte=start_date)

    if end_date:
        payments = payments.filter(payment_date__lte=end_date)

    context = {
        'total_collection': total_collection,
        'today_collection': today_collection,
        'month_collection': month_collection,
        'pending_balance': pending_balance,
        'payments': payments,
        'start_date': start_date,
        'end_date': end_date,
    }

    return render(
        request,
        'dashboard/payment_reports.html',
        context
    )