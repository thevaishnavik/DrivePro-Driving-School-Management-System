
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import models
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction
from accounts.forms import InstructorCreationForm
from accounts.forms import InstructorEditForm
from django.utils import timezone
from bookings.models import Booking
from courses.models import Course
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from accounts.models import Notification, UserProfile
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User
from django.views.decorators.cache import never_cache
from django.contrib import messages
from courses.models import Course
from bookings.models import Booking
from django.db.models import Sum
from bookings.models import Booking, CourseEnrollment
from courses.models import Course
from payments.models import Payment
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth
from vehicles.models import Vehicle
from attendance.models import Attendance
from datetime import datetime, time
from django.http import HttpResponse
from django.template.loader import get_template

from xhtml2pdf import pisa
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment

from decimal import Decimal



def home(request):
    courses = Course.objects.filter(is_active=True)

    total_students = UserProfile.objects.filter(role='STUDENT').count()
    total_instructors = UserProfile.objects.filter(role='INSTRUCTOR').count()

    context = {
        'courses': courses,
        'total_students': total_students,
        'total_instructors': total_instructors,
    }

    return render(request, 'home.html', context)



@login_required
def student_dashboard(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('home')

    if profile.role != 'STUDENT':
        return redirect('home')

    courses = Course.objects.filter(is_active=True)

    # Get only the logged-in student's bookings
    bookings = Booking.objects.filter(
        student=profile
    ).select_related(
        'course',
        'instructor',
        'instructor__user',
        'vehicle'
    ).order_by('-lesson_date', '-start_time')

    # Today's date
    today = timezone.localdate()

    # Upcoming lessons
    upcoming_lessons = bookings.filter(
        lesson_date__gte=today,
        status__in=['PENDING', 'CONFIRMED']
    ).order_by('lesson_date', 'start_time')

    # Completed lessons
    completed_lessons = bookings.filter(
        status='COMPLETED'
    ).order_by('-lesson_date', '-start_time')

    context = {
        'profile': profile,
        'courses': courses,
        'bookings': bookings,
        'upcoming_lessons': upcoming_lessons,
        'completed_lessons': completed_lessons,
    }

    return render(request, 'accounts/student_dashboard.html', context)



@login_required
@never_cache
def instructor_dashboard(request):

    try:
        profile = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    bookings = Booking.objects.filter(
        instructor=profile
    ).select_related(
        'student__user',
        'course',
        'vehicle'
    ).order_by('lesson_date', 'start_time')

    today = timezone.localdate()

    upcoming_bookings = bookings.filter(
        lesson_date__gte=today,
        status__in=['PENDING', 'CONFIRMED']
    ).order_by('lesson_date', 'start_time')

    completed_bookings = bookings.filter(
        status='COMPLETED'
    ).order_by('-lesson_date', '-start_time')

    students = UserProfile.objects.filter(
        role='STUDENT',
        student_bookings__in=bookings
    ).distinct().select_related('user')

    context = {
        'profile': profile,

        'total_students': students.count(),

        'total_lessons': bookings.count(),

        'completed_lessons': bookings.filter(
            status='COMPLETED'
        ).count(),

        'pending_lessons': bookings.filter(
            status='PENDING'
        ).count(),

        'upcoming_bookings': upcoming_bookings,

        'completed_bookings': completed_bookings,

        'students': students,

        'total_upcoming': upcoming_bookings.count(),
    }

    return render(
        request,
        'accounts/instructor_dashboard.html',
        context
    )




@staff_member_required
def manage_students(request):

    search_query = request.GET.get('search', '')

    students = UserProfile.objects.filter(
        role='STUDENT'
    ).select_related('user').order_by('-id')

    if search_query:
        students = students.filter(
            models.Q(user__first_name__icontains=search_query) |
            models.Q(user__last_name__icontains=search_query) |
            models.Q(user__username__icontains=search_query) |
            models.Q(user__email__icontains=search_query)
        )

    return render(
        request,
        'dashboard/manage_students.html',
        {
            'students': students,
            'search_query': search_query
        }
    )




@staff_member_required
def student_details(request, student_id):

    student = get_object_or_404(
        UserProfile,
        id=student_id,
        role='STUDENT'
    )

    return render(
        request,
        'dashboard/student_details.html',
        {'student': student}
    )


@staff_member_required
@require_POST
def delete_student(request, student_id):

    student = get_object_or_404(
        UserProfile,
        id=student_id,
        role='STUDENT'
    )

    username = student.user.username

    student.user.delete()

    messages.success(
        request,
        f"Student {username} has been deleted successfully."
    )

    return redirect('manage_students')






from django.utils import timezone
from django.db.models import Sum, Count
from django.db.models.functions import TruncMonth


@staff_member_required
def admin_dashboard(request):

    # Date Filter
    today = timezone.localdate()
    selected_period = request.GET.get('period', 'all')

    start_date = None

    if selected_period == 'today':
        start_date = today

    elif selected_period == 'month':
        start_date = today.replace(day=1)

    elif selected_period == 'year':
        start_date = today.replace(month=1, day=1)

    else:
        selected_period = 'all'

    # Student and Instructor Statistics
    total_students = UserProfile.objects.filter(
        role='STUDENT'
    ).count()

    total_instructors = UserProfile.objects.filter(
        role='INSTRUCTOR'
    ).count()

    # Course Statistics
    total_courses = Course.objects.count()

    # Booking Statistics
    total_bookings = Booking.objects.count()

    completed_bookings = Booking.objects.filter(
        status='COMPLETED'
    ).count()

    pending_bookings = Booking.objects.filter(
        status='PENDING'
    ).count()

    confirmed_bookings = Booking.objects.filter(
        status='CONFIRMED'
    ).count()

    cancelled_bookings = Booking.objects.filter(
        status='CANCELLED'
    ).count()

    # Enrollment Statistics
    total_enrollments = CourseEnrollment.objects.count()

    active_enrollments = CourseEnrollment.objects.filter(
        status='ACTIVE'
    ).count()

    # Payment Statistics
    total_payments_received = Payment.objects.filter(
        payment_status='COMPLETED'
    ).aggregate(
        total=Sum('amount')
    )['total'] or 0

    # Apply Date Filter to Chart Querysets

    booking_queryset = Booking.objects.all()

    payment_queryset = Payment.objects.filter(
        payment_status='COMPLETED'
    )

    enrollment_queryset = CourseEnrollment.objects.all()

    if start_date:
        booking_queryset = booking_queryset.filter(
            booking_date__range=(start_date, today)
        )

        payment_queryset = payment_queryset.filter(
            payment_date__range=(start_date, today)
        )

        enrollment_queryset = enrollment_queryset.filter(
            enrollment_date__range=(start_date, today)
        )

    # 1. Booking Status Chart
    booking_chart = {
        'labels': [
            'Completed',
            'Pending',
            'Confirmed',
            'Cancelled'
        ],
        'data': [
            booking_queryset.filter(status='COMPLETED').count(),
            booking_queryset.filter(status='PENDING').count(),
            booking_queryset.filter(status='CONFIRMED').count(),
            booking_queryset.filter(status='CANCELLED').count()
        ]
    }

    # 2. Monthly Payment Collection Chart
    monthly_payments = payment_queryset.annotate(
        month=TruncMonth('payment_date')
    ).values(
        'month'
    ).annotate(
        total=Sum('amount')
    ).order_by('month')

    payment_chart = {
        'labels': [
            item['month'].strftime('%b %Y')
            for item in monthly_payments
        ],
        'data': [
            float(item['total'])
            for item in monthly_payments
        ]
    }

    # 3. Course Enrollment Chart
    course_enrollments = enrollment_queryset.values(
        'course__name'
    ).annotate(
        total=Count('id')
    ).order_by('course__name')

    enrollment_chart = {
        'labels': [
            item['course__name']
            for item in course_enrollments
        ],
        'data': [
            item['total']
            for item in course_enrollments
        ]
    }

    return render(
        request,
        'dashboard/admin_dashboard.html',
        {
            'total_students': total_students,
            'total_instructors': total_instructors,
            'total_courses': total_courses,
            'total_bookings': total_bookings,
            'completed_bookings': completed_bookings,
            'pending_bookings': pending_bookings,
            'confirmed_bookings': confirmed_bookings,
            'cancelled_bookings': cancelled_bookings,
            'total_enrollments': total_enrollments,
            'active_enrollments': active_enrollments,
            'total_payments_received': total_payments_received,

            # Chart Data
            'booking_chart': booking_chart,
            'payment_chart': payment_chart,
            'enrollment_chart': enrollment_chart,

            # Date Filter
            'selected_period': selected_period,
        }
    )



@staff_member_required
def manage_instructors(request):

    search_query = request.GET.get('search', '').strip()

    instructors = UserProfile.objects.filter(
        role='INSTRUCTOR'
    ).select_related('user').order_by('-id')

    if search_query:
        instructors = instructors.filter(
            models.Q(user__first_name__icontains=search_query) |
            models.Q(user__last_name__icontains=search_query) |
            models.Q(user__username__icontains=search_query) |
            models.Q(user__email__icontains=search_query)
        )

    return render(
        request,
        'dashboard/manage_instructors.html',
        {
            'instructors': instructors,
            'search_query': search_query
        }
    )



@staff_member_required
def add_instructor(request):

    if request.method == 'POST':

        form = InstructorCreationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name']
                )

                UserProfile.objects.create(
                    user=user,
                    role='INSTRUCTOR',
                    phone=form.cleaned_data['phone'],
                    address=form.cleaned_data['address']
                )

            messages.success(
                request,
                'Instructor added successfully!'
            )

            return redirect('manage_instructors')

    else:
        form = InstructorCreationForm()

    for field in form.fields.values():
        field.widget.attrs.update({
            'class': 'form-control',
            'placeholder': field.label
        })

    return render(
        request,
        'dashboard/add_instructor.html',
        {'form': form}
    )




@staff_member_required
def edit_instructor(request, instructor_id):

    instructor = get_object_or_404(
        UserProfile,
        id=instructor_id,
        role='INSTRUCTOR'
    )

    user = instructor.user

    if request.method == 'POST':

        form = InstructorEditForm(request.POST)

        if form.is_valid():

            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']

            user.save()

            instructor.phone = form.cleaned_data['phone']
            instructor.address = form.cleaned_data['address']

            instructor.save()

            messages.success(
                request,
                'Instructor details updated successfully!'
            )

            return redirect('manage_instructors')

    else:

        form = InstructorEditForm(initial={
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email,
            'phone': instructor.phone,
            'address': instructor.address,
        })

    for field in form.fields.values():
        field.widget.attrs.update({
            'class': 'form-control'
        })

    return render(
        request,
        'dashboard/edit_instructor.html',
        {
            'form': form,
            'instructor': instructor
        }
    )




@staff_member_required
@require_POST
def delete_instructor(request, instructor_id):

    instructor = get_object_or_404(
        UserProfile,
        id=instructor_id,
        role='INSTRUCTOR'
    )

    user = instructor.user

    user.delete()

    messages.success(
        request,
        'Instructor deleted successfully!'
    )

    return redirect('manage_instructors')



@login_required
def my_profile(request):

    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('home')

    if profile.role != 'STUDENT':
        return redirect('home')

    return render(
        request,
        'accounts/my_profile.html',
        {'student': profile}
    )



@login_required
def edit_profile(request):

    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('home')

    if profile.role != 'STUDENT':
        return redirect('home')

    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name', '').strip()
        request.user.last_name = request.POST.get('last_name', '').strip()
        request.user.email = request.POST.get('email', '').strip()

        profile.phone = request.POST.get('phone', '').strip()
        profile.address = request.POST.get('address', '').strip()

        request.user.save()
        profile.save()

        messages.success(request, 'Profile updated successfully!')

        return redirect('my_profile')

    return render(
        request,
        'accounts/edit_profile.html',
        {'student': profile}
    )



@login_required
def student_booking_details(request, booking_id):

    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('home')

    if profile.role != 'STUDENT':
        return redirect('home')

    booking = get_object_or_404(
        Booking.objects.select_related(
            'course',
            'instructor',
            'instructor__user',
            'vehicle'
        ),
        id=booking_id,
        student=profile
    )

    return render(
        request,
        'accounts/student_booking_details.html',
        {'booking': booking}
    )



@login_required
def student_notifications(request):

    try:
        profile = UserProfile.objects.get(
            user=request.user,
            role='STUDENT'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    notifications = Notification.objects.filter(
        recipient=profile
    ).order_by('-created_at')

    unread_count = notifications.filter(
        is_read=False
    ).count()

    return render(
        request,
        'accounts/student_notifications.html',
        {
            'notifications': notifications,
            'unread_count': unread_count,
        }
    )


@login_required
@require_POST
def mark_notification_read(request, notification_id):

    try:
        profile = UserProfile.objects.get(
            user=request.user,
            role='STUDENT'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    notification = get_object_or_404(
        Notification,
        id=notification_id,
        recipient=profile
    )

    notification.is_read = True
    notification.save()

    return redirect('student_notifications')





@login_required
def instructor_student_details(request, student_id):

    try:
        profile = UserProfile.objects.get(
            user=request.user,
            role='INSTRUCTOR'
        )
    except UserProfile.DoesNotExist:
        return redirect('home')

    student = get_object_or_404(
        UserProfile,
        id=student_id,
        role='STUDENT'
    )

    # Check whether this student is assigned to this instructor
    assigned = Booking.objects.filter(
        student=student,
        instructor=profile
    ).exists()

    if not assigned:
        messages.error(
            request,
            "You are not allowed to view this student's details."
        )
        return redirect('instructor_dashboard')

    return render(
        request,
        'dashboard/student_details.html',
        {
            'student': student,
            'is_instructor': True
        }
    )




@staff_member_required
def edit_student(request, student_id):

    student = get_object_or_404(
        UserProfile,
        id=student_id,
        role='STUDENT'
    )

    user = student.user

    if request.method == 'POST':

        username = request.POST.get('username', '').strip()

        if not username:
            messages.error(request, "Username cannot be empty.")

        elif User.objects.exclude(id=user.id).filter(username=username).exists():
            messages.error(request, "This username already exists.")

        else:
            user.username = username
            user.first_name = request.POST.get('first_name', '').strip()
            user.last_name = request.POST.get('last_name', '').strip()
            user.email = request.POST.get('email', '').strip()

            student.phone = request.POST.get('phone', '').strip()
            student.address = request.POST.get('address', '').strip()

            user.save()
            student.save()

            messages.success(request, "Student details updated successfully!")

            return redirect('manage_students')

    return render(
        request,
        'dashboard/edit_student.html',
        {'student': student}
    )




@staff_member_required
def general_reports(request):

    total_students = UserProfile.objects.filter(
        role='STUDENT'
    ).count()

    total_instructors = UserProfile.objects.filter(
        role='INSTRUCTOR'
    ).count()

    total_courses = Course.objects.count()

    total_bookings = Booking.objects.count()

    pending_bookings = Booking.objects.filter(
        status='PENDING'
    ).count()

    confirmed_bookings = Booking.objects.filter(
        status='CONFIRMED'
    ).count()

    completed_bookings = Booking.objects.filter(
        status='COMPLETED'
    ).count()

    context = {
        'total_students': total_students,
        'total_instructors': total_instructors,
        'total_courses': total_courses,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'confirmed_bookings': confirmed_bookings,
        'completed_bookings': completed_bookings,
    }

    return render(
        request,
        'dashboard/general_reports.html',
        context
    )









@staff_member_required
def download_overall_excel(request):

    workbook = Workbook()

    def make_excel_compatible(value):

        if isinstance(value, (datetime, time)) and value.tzinfo is not None:
            return value.replace(tzinfo=None)

        return value

    # Helper function for creating formatted sheets
    def create_sheet(title, headers, rows):

        sheet = workbook.create_sheet(title=title)

        sheet.append(headers)

        for row in rows:
            sheet.append([
                make_excel_compatible(value)
                for value in row
            ])

        # Header formatting
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="123D70",
                end_color="123D70",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        # Automatic column width
        for column in sheet.columns:
            max_length = 0
            column_letter = column[0].column_letter

            for cell in column:
                if cell.value is not None:
                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            sheet.column_dimensions[column_letter].width = min(
                max_length + 3, 35
            )

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        return sheet

    # Remove default sheet and create Summary
    summary = workbook.active
    summary.title = "Summary"

    total_students = UserProfile.objects.filter(role='STUDENT').count()
    total_instructors = UserProfile.objects.filter(role='INSTRUCTOR').count()
    total_courses = Course.objects.count()
    total_vehicles = Vehicle.objects.count()
    total_bookings = Booking.objects.count()
    total_enrollments = CourseEnrollment.objects.count()

    total_payments = Payment.objects.filter(
        payment_status='COMPLETED'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    total_balance = sum(
        (enrollment.remaining_balance
         for enrollment in CourseEnrollment.objects.all()),
        Decimal('0.00')
    )

    summary.append(["DRIVEPRO - OVERALL REPORT"])
    summary.append(["Report Generated", timezone.localdate().strftime("%d-%m-%Y")])
    summary.append([])
    summary.append(["Category", "Total"])

    summary_data = [
        ["Students", total_students],
        ["Instructors", total_instructors],
        ["Courses", total_courses],
        ["Vehicles", total_vehicles],
        ["Bookings", total_bookings],
        ["Enrollments", total_enrollments],
        ["Payments Received", float(total_payments)],
        ["Pending Course Balance", float(total_balance)],
    ]

    for row in summary_data:
        summary.append(row)

    summary["A1"].font = Font(
        bold=True, size=16, color="123D70"
    )

    for cell in summary[4]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="123D70",
            end_color="123D70",
            fill_type="solid"
        )

    summary.column_dimensions["A"].width = 30
    summary.column_dimensions["B"].width = 25

    # 1. Students
    students = UserProfile.objects.filter(
        role='STUDENT'
    ).select_related('user')

    create_sheet(
        "Students",
        ["Username", "First Name", "Last Name", "Email", "Phone", "Address"],
        [
            [
                s.user.username,
                s.user.first_name,
                s.user.last_name,
                s.user.email,
                s.phone,
                s.address
            ]
            for s in students
        ]
    )

    # 2. Instructors
    instructors = UserProfile.objects.filter(
        role='INSTRUCTOR'
    ).select_related('user')

    create_sheet(
        "Instructors",
        ["Username", "First Name", "Last Name", "Email", "Phone", "Address"],
        [
            [
                i.user.username,
                i.user.first_name,
                i.user.last_name,
                i.user.email,
                i.phone,
                i.address
            ]
            for i in instructors
        ]
    )

    # 3. Courses
    courses = Course.objects.all()

    create_sheet(
        "Courses",
        ["Course Name", "Vehicle Type", "Gear Type",
         "Duration (Days)", "Total Lessons", "Fees", "Active"],
        [
            [
                c.name,
                c.get_vehicle_type_display(),
                c.get_gear_type_display(),
                c.duration_days,
                c.total_lessons,
                float(c.fees),
                "Yes" if c.is_active else "No"
            ]
            for c in courses
        ]
    )

    # 4. Vehicles
    vehicles = Vehicle.objects.select_related(
        'assigned_instructor__user'
    )

    create_sheet(
        "Vehicles",
        ["Registration Number", "Brand", "Model", "Vehicle Type",
         "Manufacture Year", "Insurance Expiry",
         "Assigned Instructor", "Status"],
        [
            [
                v.registration_number,
                v.brand,
                v.model,
                v.get_vehicle_type_display(),
                v.manufacture_year,
                v.insurance_expiry,
                v.assigned_instructor.user.username
                if v.assigned_instructor else "",
                v.get_status_display()
            ]
            for v in vehicles
        ]
    )

    # 5. Bookings
    bookings = Booking.objects.select_related(
        'student__user',
        'course',
        'instructor__user',
        'vehicle'
    ).order_by('-lesson_date')

    create_sheet(
        "Bookings",
        ["Student", "Course", "Instructor", "Vehicle",
         "Booking Date", "Lesson Date", "Start Time",
         "End Time", "Status"],
        [
            [
                b.student.user.username,
                b.course.name,
                b.instructor.user.username,
                b.vehicle.registration_number,
                b.booking_date,
                b.lesson_date,
                b.start_time,
                b.end_time,
                b.get_status_display()
            ]
            for b in bookings
        ]
    )

    # 6. Enrollments
    enrollments = CourseEnrollment.objects.select_related(
        'student__user',
        'course'
    ).order_by('-id')

    create_sheet(
        "Enrollments",
        ["Student", "Course", "Enrollment Date",
         "Total Fee", "Amount Paid", "Remaining Balance", "Status"],
        [
            [
                e.student.user.username,
                e.course.name,
                e.enrollment_date,
                float(e.total_fee),
                float(e.amount_paid),
                float(e.remaining_balance),
                e.get_status_display()
            ]
            for e in enrollments
        ]
    )

    # 7. Attendance
    attendance_records = Attendance.objects.select_related(
        'booking__student__user',
        'booking__course',
        'booking__instructor__user',
        'marked_by'
    ).order_by('-marked_at')

    create_sheet(
        "Attendance",
        ["Student", "Course", "Instructor",
         "Lesson Date", "Attendance Status", "Remarks",
         "Marked By", "Marked At"],
        [
            [
                a.booking.student.user.username,
                a.booking.course.name,
                a.booking.instructor.user.username,
                a.booking.lesson_date,
                a.get_status_display(),
                a.remarks,
                a.marked_by.username if a.marked_by else "",
                a.marked_at
            ]
            for a in attendance_records
        ]
    )

    # 8. Student Progress
    progress_rows = []

    for enrollment in enrollments:

        completed_lessons = Booking.objects.filter(
            student=enrollment.student,
            course=enrollment.course,
            status='COMPLETED'
        ).count()

        total_lessons = enrollment.course.total_lessons

        progress_percentage = (
            (completed_lessons / total_lessons) * 100
            if total_lessons else 0
        )

        attendance_records = Attendance.objects.filter(
            booking__student=enrollment.student,
            booking__course=enrollment.course
        )

        total_attendance = attendance_records.count()

        present_count = attendance_records.filter(
            status='PRESENT'
        ).count()

        attendance_percentage = (
            (present_count / total_attendance) * 100
            if total_attendance else 0
        )

        progress_rows.append([
            enrollment.student.user.username,
            enrollment.course.name,
            total_lessons,
            completed_lessons,
            round(progress_percentage, 2),
            round(attendance_percentage, 2),
            enrollment.get_status_display()
        ])

    create_sheet(
        "Student Progress",
        ["Student", "Course", "Total Lessons",
         "Completed Lessons", "Progress (%)",
         "Attendance (%)", "Course Status"],
        progress_rows
    )

    # 9. Payments
    payments = Payment.objects.select_related(
        'enrollment__student__user',
        'enrollment__course',
        'received_by'
    ).order_by('-payment_date', '-id')

    create_sheet(
        "Payments",
        ["Student", "Course", "Amount",
         "Payment Method", "Payment Status",
         "Transaction ID", "Payment Date",
         "Received By"],
        [
            [
                p.enrollment.student.user.username,
                p.enrollment.course.name,
                float(p.amount),
                p.get_payment_method_display(),
                p.get_payment_status_display(),
                p.transaction_id,
                p.payment_date,
                p.received_by.username if p.received_by else ""
            ]
            for p in payments
        ]
    )

    # Download Excel file
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = (
        'attachment; filename="DrivePro_Overall_Report.xlsx"'
    )

    workbook.save(response)

    return response


@staff_member_required
def download_overall_pdf(request):

    # Summary Statistics
    total_students = UserProfile.objects.filter(role='STUDENT').count()
    total_instructors = UserProfile.objects.filter(role='INSTRUCTOR').count()
    total_courses = Course.objects.count()
    total_vehicles = Vehicle.objects.count()
    total_bookings = Booking.objects.count()
    total_enrollments = CourseEnrollment.objects.count()

    total_payments = Payment.objects.filter(
        payment_status='COMPLETED'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

    total_balance = sum(
        (
            enrollment.remaining_balance
            for enrollment in CourseEnrollment.objects.all()
        ),
        Decimal('0.00')
    )

    # Students and Instructors
    students = UserProfile.objects.filter(
        role='STUDENT'
    ).select_related('user')

    instructors = UserProfile.objects.filter(
        role='INSTRUCTOR'
    ).select_related('user')

    # Courses and Vehicles
    courses = Course.objects.all()

    vehicles = Vehicle.objects.select_related(
        'assigned_instructor__user'
    )

    # Bookings
    bookings = Booking.objects.select_related(
        'student__user',
        'course',
        'instructor__user',
        'vehicle'
    ).order_by('-lesson_date')

    # Enrollments
    enrollments = CourseEnrollment.objects.select_related(
        'student__user',
        'course'
    ).order_by('-id')

    # Attendance
    attendance_records = Attendance.objects.select_related(
        'booking__student__user',
        'booking__course',
        'booking__instructor__user',
        'marked_by'
    ).order_by('-marked_at')

    # Student Progress
    progress_rows = []

    for enrollment in enrollments:

        completed_lessons = Booking.objects.filter(
            student=enrollment.student,
            course=enrollment.course,
            status='COMPLETED'
        ).count()

        total_lessons = enrollment.course.total_lessons

        progress_percentage = (
            (completed_lessons / total_lessons) * 100
            if total_lessons else 0
        )

        student_attendance = Attendance.objects.filter(
            booking__student=enrollment.student,
            booking__course=enrollment.course
        )

        total_attendance = student_attendance.count()

        present_count = student_attendance.filter(
            status='PRESENT'
        ).count()

        attendance_percentage = (
            (present_count / total_attendance) * 100
            if total_attendance else 0
        )

        progress_rows.append({
            'student': enrollment.student.user.username,
            'course': enrollment.course.name,
            'total_lessons': total_lessons,
            'completed_lessons': completed_lessons,
            'progress_percentage': round(progress_percentage, 2),
            'attendance_percentage': round(attendance_percentage, 2),
            'status': enrollment.get_status_display(),
        })

    # Payments
    payments = Payment.objects.select_related(
        'enrollment__student__user',
        'enrollment__course',
        'received_by'
    ).order_by('-payment_date', '-id')

    context = {
        'report_date': timezone.localdate(),

        'total_students': total_students,
        'total_instructors': total_instructors,
        'total_courses': total_courses,
        'total_vehicles': total_vehicles,
        'total_bookings': total_bookings,
        'total_enrollments': total_enrollments,
        'total_payments': total_payments,
        'total_balance': total_balance,

        'students': students,
        'instructors': instructors,
        'courses': courses,
        'vehicles': vehicles,
        'bookings': bookings,
        'enrollments': enrollments,
        'attendance_records': attendance_records,
        'progress_rows': progress_rows,
        'payments': payments,
    }

    template = get_template(
        'dashboard/overall_report_pdf.html'
    )

    html = template.render(context, request)

    response = HttpResponse(content_type='application/pdf')

    response['Content-Disposition'] = (
        'attachment; filename="DrivePro_Overall_Report.pdf"'
    )

    pdf_status = pisa.CreatePDF(
        html,
        dest=response
    )

    if pdf_status.err:
        return HttpResponse('PDF generation failed.')

    return response