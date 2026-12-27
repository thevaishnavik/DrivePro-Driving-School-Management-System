
from django.db import models
from accounts.models import UserProfile
from courses.models import Course
from vehicles.models import Vehicle


class Booking(models.Model):

    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('CONFIRMED', 'Confirmed'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )

    student = models.ForeignKey(
        UserProfile,
        on_delete=models.PROTECT,
        related_name='student_bookings',
        limit_choices_to={'role': 'STUDENT'}
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT
    )

    instructor = models.ForeignKey(
        UserProfile,
        on_delete=models.PROTECT,
        related_name='instructor_bookings',
        limit_choices_to={'role': 'INSTRUCTOR'}
    )

    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT
    )

    booking_date = models.DateField()
    lesson_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.course.name}"

from decimal import Decimal
class CourseEnrollment(models.Model):

    STATUS_CHOICES = (
        ('ACTIVE', 'Active'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )

    student = models.ForeignKey(
        UserProfile,
        on_delete=models.PROTECT,
        limit_choices_to={'role': 'STUDENT'},
        related_name='course_enrollments'
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.PROTECT,
        related_name='enrollments'
    )

    enrollment_date = models.DateField()

    total_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.course.name}"

    @property
    def amount_paid(self):
        from django.db.models import Sum

        total = self.payments.filter(
            payment_status='COMPLETED'
        ).aggregate(total=Sum('amount'))['total']

        return total if total is not None else Decimal('0.00')

    @property
    def remaining_balance(self):
        return self.total_fee - self.amount_paid

    @property
    def fee_payment_status(self):

        if self.amount_paid <= 0:
            return 'Unpaid'

        elif self.amount_paid >= self.total_fee:
            return 'Fully Paid'

        else:
            return 'Partially Paid'
