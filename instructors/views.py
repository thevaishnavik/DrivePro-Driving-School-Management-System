
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from accounts.models import UserProfile
from bookings.models import Booking
from django.shortcuts import get_object_or_404
from attendance.models import Attendance


@login_required
def instructor_dashboard(request):

    try:
        instructor = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        messages.error(request, "Instructor profile not found.")
        return render(request, 'instructor/instructor_dashboard.html')

    bookings = Booking.objects.filter(
        instructor=instructor
    ).select_related(
        'student__user',
        'course',
        'vehicle'
    ).order_by('lesson_date', 'start_time')

    total_bookings = bookings.count()

    completed_lessons = bookings.filter(
        status='COMPLETED'
    ).count()

    pending_lessons = bookings.filter(
        status='PENDING'
    ).count()

    confirmed_lessons = bookings.filter(
        status='CONFIRMED'
    ).count()

    context = {
        'instructor': instructor,
        'bookings': bookings,
        'total_bookings': total_bookings,
        'completed_lessons': completed_lessons,
        'pending_lessons': pending_lessons,
        'confirmed_lessons': confirmed_lessons,
    }

    return render(
        request,
        'instructor/instructor_dashboard.html',
        context
    )







@login_required
def my_students(request):

    try:
        instructor = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    assigned_bookings = Booking.objects.filter(
        instructor=instructor
    )

    students = UserProfile.objects.filter(
        student_bookings__in=assigned_bookings
    ).select_related(
        'user'
    ).distinct().order_by('user__first_name')

    return render(
        request,
        'instructor/my_students.html',
        {
            'students': students,
        }
    )



@login_required
def instructor_attendance(request):

    try:
        instructor = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    bookings = Booking.objects.filter(
        instructor=instructor
    ).select_related(
        'student__user',
        'course'
    ).order_by('-lesson_date', '-start_time')

    if request.method == 'POST':

        booking_id = request.POST.get('booking_id')
        status = request.POST.get('status')
        remarks = request.POST.get('remarks', '')

        booking = get_object_or_404(
            Booking,
            id=booking_id,
            instructor=instructor
        )

        if status not in ['PRESENT', 'ABSENT']:
            messages.error(request, 'Invalid attendance status.')
        else:
            Attendance.objects.update_or_create(
                booking=booking,
                defaults={
                    'status': status,
                    'remarks': remarks,
                    'marked_by': request.user
                }
            )

            messages.success(
                request,
                'Attendance marked successfully!'
            )

        return redirect('instructor_attendance')

    return render(
        request,
        'instructor/instructor_attendance.html',
        {'bookings': bookings}
    )





@login_required
def my_lessons(request):

    try:
        instructor = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    bookings = Booking.objects.filter(
        instructor=instructor
    ).select_related(
        'student__user',
        'course',
        'vehicle'
    ).order_by('-lesson_date', '-start_time')

    if request.method == 'POST':

        booking_id = request.POST.get('booking_id')

        booking = get_object_or_404(
            Booking,
            id=booking_id,
            instructor=instructor
        )

        if booking.status == 'CONFIRMED':
            booking.status = 'COMPLETED'
            booking.save(update_fields=['status'])

            messages.success(
                request,
                'Driving lesson marked as completed!'
            )
        else:
            messages.error(
                request,
                'Only confirmed lessons can be marked completed.'
            )

        return redirect('my_lessons')

    return render(
        request,
        'instructor/my_lessons.html',
        {'bookings': bookings}
    )
