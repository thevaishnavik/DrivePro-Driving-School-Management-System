
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from django.db.models import Count, Q
from bookings.models import Booking
from .models import Attendance
from .forms import AttendanceForm
from accounts.models import Notification, UserProfile


@login_required
def manage_attendance(request):

    if request.user.is_staff:

        bookings = Booking.objects.select_related(
            'student__user',
            'course',
            'instructor__user',
            'vehicle'
        ).order_by('-lesson_date')

    else:

        try:
            profile = UserProfile.objects.get(
                user=request.user,
                role='INSTRUCTOR'
            )
        except UserProfile.DoesNotExist:
            messages.error(
                request,
                "You are not authorized to manage attendance."
            )
            return redirect('home')

        bookings = Booking.objects.filter(
            instructor=profile
        ).select_related(
            'student__user',
            'course',
            'instructor__user',
            'vehicle'
        ).order_by('-lesson_date')

    return render(
        request,
        'attendance/manage_attendance.html',
        {'bookings': bookings}
    )




@login_required
def mark_attendance(request, booking_id):

    booking = get_object_or_404(
        Booking.objects.select_related(
            'instructor__user',
            'student__user',
            'course'
        ),
        id=booking_id
    )

    if not request.user.is_staff and booking.instructor.user != request.user:
        messages.error(
            request,
            "You are not allowed to mark this attendance."
        )
        return redirect('manage_attendance')

    attendance, created = Attendance.objects.get_or_create(
        booking=booking
    )

    if request.method == 'POST':

        old_status = attendance.status if not created else None

        form = AttendanceForm(
            request.POST,
            instance=attendance
        )

        if form.is_valid():

            attendance = form.save(commit=False)
            attendance.marked_by = request.user
            attendance.save()

            # Create notification when attendance is newly marked
            # or when its status changes.
            if old_status != attendance.status:

                if attendance.status == 'PRESENT':

                    Notification.objects.create(
                        recipient=booking.student,
                        title='Attendance Marked - Present',
                        message=(
                            f'Your attendance for '
                            f'{booking.course.name} on '
                            f'{booking.lesson_date} has been marked '
                            f'as Present.'
                        ),
                        notification_type='ATTENDANCE'
                    )

                elif attendance.status == 'ABSENT':

                    Notification.objects.create(
                        recipient=booking.student,
                        title='Attendance Marked - Absent',
                        message=(
                            f'Your attendance for '
                            f'{booking.course.name} on '
                            f'{booking.lesson_date} has been marked '
                            f'as Absent.'
                        ),
                        notification_type='ATTENDANCE'
                    )

            messages.success(
                request,
                "Attendance saved successfully!"
            )

            return redirect('manage_attendance')

    else:
        form = AttendanceForm(instance=attendance)

    return render(
        request,
        'attendance/mark_attendance.html',
        {
            'form': form,
            'booking': booking
        }
    )




@login_required
def attendance_history(request):

    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    if request.user.is_staff:
        attendance_records = Attendance.objects.select_related(
            'booking__student__user',
            'booking__course',
            'booking__instructor__user',
            'marked_by'
        )

    else:
        attendance_records = Attendance.objects.filter(
            booking__instructor__user=request.user
        ).select_related(
            'booking__student__user',
            'booking__course',
            'booking__instructor__user',
            'marked_by'
        )

    if start_date:
        attendance_records = attendance_records.filter(
            booking__lesson_date__gte=start_date
        )

    if end_date:
        attendance_records = attendance_records.filter(
            booking__lesson_date__lte=end_date
        )

    attendance_records = attendance_records.order_by('-marked_at')

    return render(
        request,
        'attendance/attendance_history.html',
        {
            'attendance_records': attendance_records,
            'start_date': start_date,
            'end_date': end_date,
        }
    )



@login_required
def attendance_summary(request):

    if request.user.is_staff:
        records = Attendance.objects.all()
    else:
        records = Attendance.objects.filter(
            booking__instructor__user=request.user
        )

    summary = records.values(
        'booking__student_id',
        'booking__student__user__username'
    ).annotate(
        total_days=Count('id'),
        present_days=Count('id', filter=Q(status='PRESENT')),
        absent_days=Count('id', filter=~Q(status='PRESENT'))
    ).order_by('booking__student__user__username')

    # Calculate attendance percentage
    for student in summary:
        student['attendance_percentage'] = (
            student['present_days'] / student['total_days']
        ) * 100 if student['total_days'] else 0

    return render(
        request,
        'attendance/attendance_summary.html',
        {'summary': summary}
    )
