

# Create your views here.
from django.views.decorators.cache import never_cache
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.db import transaction
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import StudentRegistrationForm
from .models import UserProfile


def register(request):

    if request.method == 'POST':

        form = StudentRegistrationForm(request.POST)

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
                    role='STUDENT',
                    phone=form.cleaned_data['phone'],
                    address=form.cleaned_data['address']
                )

            messages.success(
                request,
                "Registration successful! Please log in."
            )

            return redirect('login')

    else:
        form = StudentRegistrationForm()

    # Add Bootstrap styling to form fields
    for field in form.fields.values():
        field.widget.attrs.update({
            'class': 'form-control',
            'placeholder': field.label
        })

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )







@never_cache
def user_login(request):
    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            if user.is_superuser or user.is_staff:
                return redirect('admin_dashboard')

            try:
                profile = UserProfile.objects.get(user=user)

                if profile.role == 'STUDENT':
                    return redirect('student_dashboard')

                elif profile.role == 'INSTRUCTOR':
                    return redirect('instructor_dashboard')

            except UserProfile.DoesNotExist:
                logout(request)
                return render(request, 'accounts/login.html', {
                    'error': 'Your account profile was not found.'
                })

        return render(request, 'accounts/login.html', {
            'error': 'Invalid username or password.'
        })

    return render(request, 'accounts/login.html')


def user_logout(request):
    logout(request)
    return redirect('home')
