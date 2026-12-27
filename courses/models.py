
from django.db import models


class Course(models.Model):

    VEHICLE_CHOICES = (
        ('TWO_WHEELER', 'Two Wheeler'),
        ('FOUR_WHEELER', 'Four Wheeler'),
        ('HEAVY_VEHICLE', 'Heavy Vehicle'),
    )

    GEAR_TYPE_CHOICES = (
        ('GEAR', 'With Gear'),
        ('GEARLESS', 'Gearless'),
        ('BOTH', 'Both'),
        ('NA', 'Not Applicable'),
    )

    name = models.CharField(max_length=150)

    vehicle_type = models.CharField(
        max_length=30,
        choices=VEHICLE_CHOICES
    )

    gear_type = models.CharField(
        max_length=10,
        choices=GEAR_TYPE_CHOICES,
        default='NA'
    )

    description = models.TextField(blank=True)

    duration_days = models.PositiveIntegerField()
    total_lessons = models.PositiveIntegerField(default=15)
    fees = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
