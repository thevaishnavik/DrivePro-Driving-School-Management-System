"""
URL configuration for driving_school project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from dashboard import views as dashboard_views, views
from accounts import views as account_views
from courses import views as course_views
from vehicles import views as vehicle_views
from bookings import views as booking_views
from attendance import views as attendance_views
from payments import views as payment_views
from instructors import views as instructor_views


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', dashboard_views.home, name='home'),
    path('register/', account_views.register, name='register'),
    path('login/', account_views.user_login, name='login'),
    path('logout/', account_views.user_logout, name='logout'),
    path('student-dashboard/',dashboard_views.student_dashboard,name='student_dashboard'),
    path('manage-students/',dashboard_views.manage_students,name='manage_students'),
    path('student-details/<int:student_id>/',dashboard_views.student_details,name='student_details'),
    path('delete-student/<int:student_id>/',dashboard_views.delete_student,name='delete_student'),
    path('edit-student/<int:student_id>/', views.edit_student, name='edit_student'),


    path('admin-dashboard/',dashboard_views.admin_dashboard,name='admin_dashboard'),


    path('manage-instructors/',dashboard_views.manage_instructors,name='manage_instructors'),
    path('add-instructor/',dashboard_views.add_instructor,name='add_instructor'),
    path('instructor-dashboard/',dashboard_views.instructor_dashboard,name='instructor_dashboard'),
    path('edit-instructor/<int:instructor_id>/',dashboard_views.edit_instructor,name='edit_instructor'),
    path('delete-instructor/<int:instructor_id>/',dashboard_views.delete_instructor,name='delete_instructor'),


    path('manage-courses/', course_views.manage_courses, name='manage_courses'),
    path('add-course/', course_views.add_course, name='add_course'),
    path('edit-course/<int:course_id>/', course_views.edit_course, name='edit_course'),
    path('delete-course/<int:course_id>/', course_views.delete_course, name='delete_course'),
    path('course-balance/', payment_views.course_balance, name='course_balance'),

    path('manage-vehicles/', vehicle_views.manage_vehicles, name='manage_vehicles'),
    path('add-vehicle/', vehicle_views.add_vehicle, name='add_vehicle'),
    path('edit-vehicle/<int:vehicle_id>/', vehicle_views.edit_vehicle, name='edit_vehicle'),
    path('delete-vehicle/<int:vehicle_id>/', vehicle_views.delete_vehicle, name='delete_vehicle'),


    path('manage-bookings/', booking_views.manage_bookings, name='manage_bookings'),
    path('add-booking/', booking_views.add_booking, name='add_booking'),
    path('edit-booking/<int:booking_id>/', booking_views.edit_booking, name='edit_booking'),
    path('delete-booking/<int:booking_id>/', booking_views.delete_booking, name='delete_booking'),
    path('student-progress/',booking_views.student_progress,name='student_progress'),
    path('student-booking/<int:booking_id>/', views.student_booking_details, name='student_booking_details'),
    path('student-notifications/', views.student_notifications, name='student_notifications'),
    path('mark-notification-read/<int:notification_id>/', views.mark_notification_read, name='mark_notification_read'),


    path('manage-attendance/', attendance_views.manage_attendance, name='manage_attendance'),
    path('mark-attendance/<int:booking_id>/', attendance_views.mark_attendance, name='mark_attendance'),
    path('attendance-history/',attendance_views.attendance_history,name='attendance_history'),
    path('attendance-summary/',attendance_views.attendance_summary,name='attendance_summary'),
    path('manage-payments/', payment_views.manage_payments, name='manage_payments'),
    path('add-payment/', payment_views.add_payment, name='add_payment'),
    path('edit-payment/<int:payment_id>/', payment_views.edit_payment, name='edit_payment'),
    path('delete-payment/<int:payment_id>/', payment_views.delete_payment, name='delete_payment'),
    path('payment-history/<int:enrollment_id>/',payment_views.payment_history,name='payment_history'),
    path('payment-receipt/<int:payment_id>/',payment_views.payment_receipt,name='payment_receipt'),
    path('download-receipt/<int:payment_id>/',payment_views.download_receipt,name='download_receipt'),
    path('payment-reports/',payment_views.payment_reports,name='payment_reports'),


    path('instructor/student-details/<int:student_id>/',views.instructor_student_details,name='instructor_student_details'),
    path('instructor-dashboard/',instructor_views.instructor_dashboard,name='instructor_dashboard'),
    path('my-students/',instructor_views.my_students,name='my_students'),
    path('instructor-attendance/',instructor_views.instructor_attendance,name='instructor_attendance'),
    path('my-lessons/',instructor_views.my_lessons,name='my_lessons'),
    path('manage-enrollments/',booking_views.manage_enrollments,name='manage_enrollments'),
    path('add-enrollment/',booking_views.add_enrollment,name='add_enrollment'),
    path('edit-enrollment/<int:enrollment_id>/',booking_views.edit_enrollment,name='edit_enrollment'),
    path('delete-enrollment/<int:enrollment_id>/',booking_views.delete_enrollment,name='delete_enrollment'),
    path('my-profile/', views.my_profile, name='my_profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('my-learning-progress/',booking_views.my_learning_progress,name='my_learning_progress'),
    path('general-reports/', views.general_reports, name='general_reports'),
    path('download-overall-excel/',views.download_overall_excel,name='download_overall_excel'),
    path('download-overall-pdf/',views.download_overall_pdf,name='download_overall_pdf'),
]
