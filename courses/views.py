
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from .models import Course
from .forms import CourseForm


@staff_member_required
def manage_courses(request):

    courses = Course.objects.all().order_by('-id')

    return render(
        request,
        'dashboard/manage_courses.html',
        {'courses': courses}
    )


@staff_member_required
def add_course(request):

    if request.method == 'POST':

        form = CourseForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Course added successfully!'
            )

            return redirect('manage_courses')

    else:
        form = CourseForm()

    return render(
        request,
        'dashboard/add_course.html',
        {'form': form}
    )



@staff_member_required
def edit_course(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    if request.method == 'POST':

        form = CourseForm(request.POST, instance=course)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Course updated successfully!'
            )

            return redirect('manage_courses')

    else:
        form = CourseForm(instance=course)

    return render(
        request,
        'dashboard/edit_course.html',
        {
            'form': form,
            'course': course
        }
    )



@staff_member_required
@require_POST
def delete_course(request, course_id):

    course = get_object_or_404(Course, id=course_id)

    course.delete()

    messages.success(
        request,
        'Course deleted successfully!'
    )

    return redirect('manage_courses')