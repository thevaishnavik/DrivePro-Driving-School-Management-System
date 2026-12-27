

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.shortcuts import render, redirect, get_object_or_404
from accounts.models import Notification
from accounts.models import UserProfile
from .models import Booking, CourseEnrollment
from .forms import BookingForm
from django.views.decorators.http import require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from courses.models import Course
from .models import CourseEnrollment
from .forms import CourseEnrollmentForm
from django.db import models

@staff_member_required
def manage_bookings(request):

    search_query = request.GET.get('search', '').strip()

    bookings = Booking.objects.select_related(
        'student__user',
        'course',
        'instructor__user',
        'vehicle'
    ).order_by('-lesson_date')

    if search_query:
        bookings = bookings.filter(
            models.Q(student__user__first_name__icontains=search_query) |
            models.Q(student__user__last_name__icontains=search_query) |
            models.Q(student__user__username__icontains=search_query) |
            models.Q(course__name__icontains=search_query) |
            models.Q(instructor__user__first_name__icontains=search_query) |
            models.Q(instructor__user__last_name__icontains=search_query) |
            models.Q(vehicle__registration_number__icontains=search_query) |
            models.Q(status__icontains=search_query)
        )

    return render(
        request,
        'dashboard/manage_bookings.html',
        {
            'bookings': bookings,
            'search_query': search_query
        }
    )



@staff_member_required
def add_booking(request):

    if request.method == 'POST':

        form = BookingForm(request.POST)

        if form.is_valid():

            booking = form.save(commit=False)
            booking.booking_date = timezone.localdate()
            booking.save()

            # Create notification for the student
            Notification.objects.create(
                recipient=booking.student,
                title='New Driving Lesson Booked',
                message=(
                    f'Your {booking.course.name} lesson has been '
                    f'booked for {booking.lesson_date} from '
                    f'{booking.start_time} to {booking.end_time}.'
                ),
                notification_type='BOOKING'
            )

            messages.success(
                request,
                'Booking created successfully!'
            )

            return redirect('manage_bookings')

    else:
        form = BookingForm()

    return render(
        request,
        'dashboard/add_booking.html',
        {'form': form}
    )






@staff_member_required
def edit_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    if request.method == 'POST':

        # Store existing booking details before updating
        old_status = booking.status
        old_lesson_date = booking.lesson_date
        old_start_time = booking.start_time
        old_end_time = booking.end_time
        old_instructor_id = booking.instructor_id

        form = BookingForm(request.POST, instance=booking)

        if form.is_valid():

            updated_booking = form.save()

            # BOOKING STATUS NOTIFICATIONS
            if old_status != updated_booking.status:

                if updated_booking.status == 'CONFIRMED':

                    Notification.objects.create(
                        recipient=updated_booking.student,
                        title='Booking Confirmed',
                        message=(
                            f'Your {updated_booking.course.name} '
                            f'driving lesson on '
                            f'{updated_booking.lesson_date} '
                            f'has been confirmed.'
                        ),
                        notification_type='BOOKING'
                    )

                elif updated_booking.status == 'CANCELLED':

                    Notification.objects.create(
                        recipient=updated_booking.student,
                        title='Booking Cancelled',
                        message=(
                            f'Your {updated_booking.course.name} '
                            f'driving lesson scheduled for '
                            f'{updated_booking.lesson_date} '
                            f'has been cancelled.'
                        ),
                        notification_type='BOOKING'
                    )

            # LESSON SCHEDULE CHANGE NOTIFICATION
            changes = []

            if old_lesson_date != updated_booking.lesson_date:
                changes.append(
                    f"New lesson date: {updated_booking.lesson_date}"
                )

            if old_start_time != updated_booking.start_time:
                changes.append(
                    f"New start time: "
                    f"{updated_booking.start_time.strftime('%I:%M %p')}"
                )

            if old_end_time != updated_booking.end_time:
                changes.append(
                    f"New end time: "
                    f"{updated_booking.end_time.strftime('%I:%M %p')}"
                )

            if old_instructor_id != updated_booking.instructor_id:

                instructor_name = (
                    updated_booking.instructor.user.get_full_name()
                    or updated_booking.instructor.user.username
                )

                changes.append(
                    f"New instructor: {instructor_name}"
                )

            if changes:

                change_details = "\n".join(changes)

                Notification.objects.create(
                    recipient=updated_booking.student,
                    title='Lesson Schedule Updated',
                    message=(
                        f'Your {updated_booking.course.name} '
                        f'driving lesson schedule has been updated.\n'
                        f'{change_details}'
                    ),
                    notification_type='SCHEDULE'
                )

            messages.success(
                request,
                'Booking updated successfully!'
            )

            return redirect('manage_bookings')

    else:
        form = BookingForm(instance=booking)

    return render(
        request,
        'dashboard/edit_booking.html',
        {'form': form, 'booking': booking}
    )





@staff_member_required
@require_POST
def delete_booking(request, booking_id):

    booking = get_object_or_404(Booking, id=booking_id)

    booking.delete()

    messages.success(
        request,
        'Booking deleted successfully!'
    )

    return redirect('manage_bookings')




@staff_member_required
def student_progress(request):

    enrollments = CourseEnrollment.objects.select_related(
        'student__user',
        'course'
    ).order_by('-id')

    progress_data = []

    for enrollment in enrollments:

        # Get bookings for this student's enrolled course
        bookings = Booking.objects.filter(
            student=enrollment.student,
            course=enrollment.course
        )

        # Count completed lessons
        total_lessons = enrollment.course.total_lessons

        completed_lessons = bookings.filter(
            status='COMPLETED'
        ).count()

        remaining_lessons = max(
            total_lessons - completed_lessons, 0
        )

        progress_percentage = (
            min((completed_lessons / total_lessons) * 100, 100)
            if total_lessons > 0 else 0
        )

        # Calculate attendance percentage
        attendance_records = bookings.filter(
            attendance__isnull=False
        )

        total_attendance = attendance_records.count()

        present_days = attendance_records.filter(
            attendance__status='PRESENT'
        ).count()

        attendance_percentage = (
            (present_days / total_attendance) * 100
            if total_attendance > 0 else 0
        )

        # Calculate payment details
        amount_paid = enrollment.amount_paid
        pending_balance = max(
            enrollment.remaining_balance, 0
        )

        progress_data.append({
            'enrollment': enrollment,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'remaining_lessons': remaining_lessons,
            'progress_percentage': round(progress_percentage, 2),
            'attendance_percentage': round(attendance_percentage, 2),
            'amount_paid': amount_paid,
            'pending_balance': pending_balance,
        })

    return render(
        request,
        'dashboard/student_progress.html',
        {'progress_data': progress_data}
    )


@staff_member_required
def manage_enrollments(request):

    search_query = request.GET.get('search', '').strip()

    enrollments = CourseEnrollment.objects.select_related(
        'student__user',
        'course'
    ).order_by('-id')

    if search_query:
        enrollments = enrollments.filter(
            models.Q(student__user__first_name__icontains=search_query) |
            models.Q(student__user__last_name__icontains=search_query) |
            models.Q(student__user__username__icontains=search_query) |
            models.Q(course__name__icontains=search_query) |
            models.Q(status__icontains=search_query)
        )

    return render(
        request,
        'dashboard/manage_enrollments.html',
        {
            'enrollments': enrollments,
            'search_query': search_query
        }
    )




@staff_member_required
def add_enrollment(request):

    courses = Course.objects.all()

    if request.method == 'POST':
        form = CourseEnrollmentForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Course enrollment added successfully!'
            )

            return redirect('manage_enrollments')

    else:
        form = CourseEnrollmentForm()

    return render(
        request,
        'dashboard/add_enrollment.html',
        {
            'form': form,
            'courses': courses
        }
    )



@staff_member_required
def edit_enrollment(request, enrollment_id):

    enrollment = get_object_or_404(CourseEnrollment, id=enrollment_id)

    courses = Course.objects.all()

    if request.method == 'POST':
        form = CourseEnrollmentForm(request.POST, instance=enrollment)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Course enrollment updated successfully!'
            )

            return redirect('manage_enrollments')

    else:
        form = CourseEnrollmentForm(instance=enrollment)

    return render(
        request,
        'dashboard/edit_enrollment.html',
        {
            'form': form,
            'enrollment': enrollment,
            'courses': courses
        }
    )



@staff_member_required
def delete_enrollment(request, enrollment_id):

    enrollment = get_object_or_404(
        CourseEnrollment,
        id=enrollment_id
    )

    if request.method == 'POST':

        if enrollment.payments.exists():
            messages.error(
                request,
                'This enrollment cannot be deleted because payment records exist.'
            )

        else:
            enrollment.delete()

            messages.success(
                request,
                'Course enrollment deleted successfully!'
            )

        return redirect('manage_enrollments')

    return redirect('manage_enrollments')


@login_required
def my_learning_progress(request):

    try:
        profile = UserProfile.objects.get(
            user=request.user,
            role='STUDENT'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    enrollments = CourseEnrollment.objects.filter(
        student=profile
    ).select_related(
        'student__user',
        'course'
    ).order_by('-id')

    progress_data = []

    for enrollment in enrollments:

        bookings = Booking.objects.filter(
            student=profile,
            course=enrollment.course
        )

        total_lessons = enrollment.course.total_lessons

        completed_lessons = bookings.filter(
            status='COMPLETED'
        ).count()

        remaining_lessons = max(
            total_lessons - completed_lessons, 0
        )

        progress_percentage = (
            min((completed_lessons / total_lessons) * 100, 100)
            if total_lessons > 0 else 0
        )

        attendance_records = bookings.filter(
            attendance__isnull=False
        )

        total_attendance = attendance_records.count()

        present_days = attendance_records.filter(
            attendance__status='PRESENT'
        ).count()

        attendance_percentage = (
            (present_days / total_attendance) * 100
            if total_attendance > 0 else 0
        )

        amount_paid = enrollment.amount_paid

        pending_balance = max(
            enrollment.remaining_balance, 0
        )

        progress_data.append({
            'enrollment': enrollment,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'remaining_lessons': remaining_lessons,
            'progress_percentage': round(progress_percentage, 2),
            'attendance_percentage': round(attendance_percentage, 2),
            'amount_paid': amount_paid,
            'pending_balance': pending_balance,
        })

    return render(
        request,
        'accounts/my_learning_progress.html',
        {'progress_data': progress_data}
    )
