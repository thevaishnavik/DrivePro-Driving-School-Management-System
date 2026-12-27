
from django import forms
from django.utils import timezone
from .models import Booking, CourseEnrollment
from courses.models import Course

class BookingForm(forms.ModelForm):

    class Meta:
        model = Booking
        fields = [
            'student',
            'course',
            'instructor',
            'vehicle',
            'lesson_date',
            'start_time',
            'end_time',
            'status',
        ]

        widgets = {
            'student': forms.Select(attrs={'class': 'form-select'}),
            'course': forms.Select(attrs={'class': 'form-select'}),
            'instructor': forms.Select(attrs={'class': 'form-select'}),
            'vehicle': forms.Select(attrs={'class': 'form-select'}),
            'lesson_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'start_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'end_time': forms.TimeInput(attrs={
                'class': 'form-control',
                'type': 'time'
            }),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_lesson_date(self):
        lesson_date = self.cleaned_data.get('lesson_date')

        if lesson_date and lesson_date < timezone.localdate():
            raise forms.ValidationError(
                "Lesson date cannot be in the past."
            )

        return lesson_date

    def clean(self):
        cleaned_data = super().clean()

        lesson_date = cleaned_data.get('lesson_date')
        start_time = cleaned_data.get('start_time')
        end_time = cleaned_data.get('end_time')
        instructor = cleaned_data.get('instructor')
        vehicle = cleaned_data.get('vehicle')
        course = cleaned_data.get('course')
        status = cleaned_data.get('status')

        if not all([
            lesson_date, start_time, end_time,
            instructor, vehicle, course, status
        ]):
            return cleaned_data

        if end_time <= start_time:
            self.add_error(
                'end_time',
                "End time must be later than start time."
            )
            return cleaned_data

        # Course and vehicle types must match.
        if course.vehicle_type != vehicle.vehicle_type:
            self.add_error(
                'vehicle',
                "Please select a vehicle matching the course type."
            )

        # Cancelled bookings do not occupy an instructor or vehicle.
        if status == 'CANCELLED':
            return cleaned_data

        overlapping = Booking.objects.filter(
            lesson_date=lesson_date,
            start_time__lt=end_time,
            end_time__gt=start_time,
        ).exclude(status='CANCELLED')

        # When editing, exclude the current booking.
        if self.instance and self.instance.pk:
            overlapping = overlapping.exclude(pk=self.instance.pk)

        # A vehicle cannot be used for two overlapping lessons.
        if overlapping.filter(vehicle=vehicle).exists():
            self.add_error(
                'vehicle',
                "This vehicle is already booked during this time."
            )

        # Check the instructor's simultaneous bookings.
        instructor_bookings = overlapping.filter(
            instructor=instructor
        )

        existing_count = instructor_bookings.count()

        if existing_count:
            existing_courses = [
                booking.course.vehicle_type
                for booking in instructor_bookings.select_related('course')
            ]

            # All simultaneous lessons must be two-wheeler.
            if course.vehicle_type != 'TWO_WHEELER' or any(
                vehicle_type != 'TWO_WHEELER'
                for vehicle_type in existing_courses
            ):
                self.add_error(
                    'instructor',
                    "This instructor is already assigned to another lesson."
                )

            elif existing_count >= 2:
                self.add_error(
                    'instructor',
                    "This instructor can handle only 2 two-wheeler students at a time."
                )

        return cleaned_data






class CourseEnrollmentForm(forms.ModelForm):

    class Meta:
        model = CourseEnrollment
        fields = [
            'student',
            'course',
            'enrollment_date',
            'total_fee',
            'status',
        ]

        widgets = {
            'student': forms.Select(attrs={
                'class': 'form-select'
            }),
            'course': forms.Select(attrs={
                'class': 'form-select',
                'id': 'course'
            }),
            'enrollment_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'total_fee': forms.NumberInput(attrs={
                'class': 'form-control',
                'id': 'total_fee',
                'readonly': 'readonly'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        student = cleaned_data.get('student')
        course = cleaned_data.get('course')

        if course:
            cleaned_data['total_fee'] = course.fees

        if student and course:
            duplicate = CourseEnrollment.objects.filter(
                student=student,
                course=course,
                status='ACTIVE'
            ).exclude(
                pk=self.instance.pk
            ).exists()

            if duplicate:
                raise forms.ValidationError(
                    'This student is already actively enrolled in this course.'
                )

        return cleaned_data

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['total_fee'].required = False
