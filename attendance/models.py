
from django.db import models
from django.contrib.auth.models import User
from bookings.models import Booking


class Attendance(models.Model):

    ATTENDANCE_CHOICES = (
        ('PRESENT', 'Present'),
        ('ABSENT', 'Absent'),
    )

    booking = models.OneToOneField(
        Booking,
        on_delete=models.CASCADE,
        related_name='attendance'
    )

    status = models.CharField(
        max_length=10,
        choices=ATTENDANCE_CHOICES
    )

    remarks = models.TextField(blank=True)

    marked_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    marked_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.booking.student.user.username} - {self.status}"
