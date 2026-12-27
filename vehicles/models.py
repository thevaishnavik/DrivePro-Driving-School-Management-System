
from django.db import models
from django.conf import settings
from accounts.models import UserProfile


class Vehicle(models.Model):

    VEHICLE_CHOICES = (
        ('TWO_WHEELER', 'Two Wheeler'),
        ('FOUR_WHEELER', 'Four Wheeler'),
        ('HEAVY_VEHICLE', 'Heavy Vehicle'),
    )

    STATUS_CHOICES = (
        ('AVAILABLE', 'Available'),
        ('IN_USE', 'In Use'),
        ('MAINTENANCE', 'Under Maintenance'),
    )

    registration_number = models.CharField(
        max_length=30,
        unique=True
    )

    brand = models.CharField(max_length=100)

    model = models.CharField(max_length=100)

    vehicle_type = models.CharField(
        max_length=30,
        choices=VEHICLE_CHOICES
    )

    manufacture_year = models.PositiveIntegerField()

    insurance_expiry = models.DateField()

    assigned_instructor = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'role': 'INSTRUCTOR'},
        related_name='assigned_vehicles'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.registration_number} - {self.brand} {self.model}"
