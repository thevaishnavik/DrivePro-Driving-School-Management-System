
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.http import require_POST
from .models import Vehicle
from .forms import VehicleForm


@staff_member_required
def manage_vehicles(request):

    vehicles = Vehicle.objects.all().order_by('-id')

    return render(
        request,
        'dashboard/manage_vehicles.html',
        {'vehicles': vehicles}
    )


@staff_member_required
def add_vehicle(request):

    if request.method == 'POST':

        form = VehicleForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Vehicle added successfully!'
            )

            return redirect('manage_vehicles')

    else:
        form = VehicleForm()

    return render(
        request,
        'dashboard/add_vehicle.html',
        {'form': form}
    )




@staff_member_required
def edit_vehicle(request, vehicle_id):

    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':

        form = VehicleForm(request.POST, instance=vehicle)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Vehicle details updated successfully!'
            )

            return redirect('manage_vehicles')

    else:
        form = VehicleForm(instance=vehicle)

    return render(
        request,
        'dashboard/edit_vehicle.html',
        {
            'form': form,
            'vehicle': vehicle
        }
    )


from django.db.models.deletion import ProtectedError
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect

@staff_member_required
def delete_vehicle(request, vehicle_id):

    vehicle = get_object_or_404(Vehicle, id=vehicle_id)

    if request.method == 'POST':
        try:
            vehicle.delete()

            messages.success(
                request,
                'Vehicle deleted successfully!'
            )

        except ProtectedError:
            messages.error(
                request,
                'Cannot delete this vehicle because it is associated with existing bookings.'
            )

    return redirect('manage_vehicles')