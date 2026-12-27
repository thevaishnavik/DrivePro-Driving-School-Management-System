
from django.contrib import admin
from courses.models import Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):

    list_display = (
        'name',
        'vehicle_type',
        'gear_type',
        'duration_days',
        'total_lessons',
        'fees',
        'is_active',
    )

    list_filter = (
        'vehicle_type',
        'gear_type',
        'is_active',
    )

    search_fields = ('name',)

    list_editable = ('total_lessons', 'is_active')
