"""Bed availability and management."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ..decorators import admin_required
from ..forms import AssignBedForm, BedForm
from ..models import Bed
from .general import bed_summary


@login_required
def bed_list(request):
    status = request.GET.get('status', '')
    beds = Bed.objects.select_related('occupant')
    if status == 'Available':
        beds = beds.filter(occupant__isnull=True)
    elif status == 'Occupied':
        beds = beds.filter(occupant__isnull=False)
    return render(request, 'guesthouse/bed_list.html', {
        'beds': beds, 'summary': bed_summary(), 'status': status,
        'assign_form': AssignBedForm() if request.user.is_staff else None})


@admin_required
def bed_add(request):
    form = BedForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bed added.')
        return redirect('bed_list')
    return render(request, 'guesthouse/form_page.html', {'form': form, 'title': 'Add bed', 'back': 'bed_list'})


@admin_required
@require_POST
def bed_assign(request, pk):
    bed = get_object_or_404(Bed, pk=pk, occupant__isnull=True)
    form = AssignBedForm(request.POST)
    if form.is_valid():
        bed.occupant = form.cleaned_data['occupant']
        bed.save()
        messages.success(request, f'Bed {bed.number} assigned to {bed.occupant.name}.')
    else:
        messages.error(request, 'Choose a user who does not already have a bed.')
    return redirect('bed_list')


@admin_required
@require_POST
def bed_vacate(request, pk):
    bed = get_object_or_404(Bed, pk=pk)
    bed.occupant = None
    bed.save()
    messages.success(request, f'Bed {bed.number} is now available.')
    return redirect('bed_list')
