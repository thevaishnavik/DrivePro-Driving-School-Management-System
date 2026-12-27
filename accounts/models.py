
from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    ROLE_CHOICES = (
        ('STUDENT', 'Student'),
        ('INSTRUCTOR', 'Instructor'),
    )

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='STUDENT'
    )

    phone = models.CharField(max_length=15)

    address = models.TextField(blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class Notification(models.Model):

    NOTIFICATION_TYPES = (
        ('BOOKING', 'Booking'),
        ('SCHEDULE', 'Schedule'),
        ('ATTENDANCE', 'Attendance'),
        ('PAYMENT', 'Payment'),
        ('GENERAL', 'General'),
    )

    recipient = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES,
        default='GENERAL'
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.recipient.user.username}"
