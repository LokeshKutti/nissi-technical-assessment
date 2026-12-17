"""Admin: add, view, edit, activate and deactivate users."""
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..decorators import admin_required
from ..forms import UserForm
from ..models import Bed, MachineSession, User


@admin_required
def user_list(request):
    search = request.GET.get('q', '').strip()
    users = User.objects.filter(is_staff=False).order_by('name')
    if search:
        users = users.filter(Q(name__icontains=search) | Q(employee_id__icontains=search))
    return render(request, 'guesthouse/user_list.html', {'users': users, 'search': search})


@admin_required
def user_detail(request, pk):
    person = get_object_or_404(User, pk=pk, is_staff=False)
    return render(request, 'guesthouse/user_detail.html', {
        'person': person, 'bed': Bed.objects.filter(occupant=person).first()})


def release_resources(user):
    """A deactivated user gives up their bed and the washing machine."""
    Bed.objects.filter(occupant=user).update(occupant=None)
    MachineSession.objects.filter(user=user, ended_at__isnull=True).update(ended_at=timezone.now())


@admin_required
def user_form(request, pk=None):
    """One view for both adding (no pk) and editing."""
    person = get_object_or_404(User, pk=pk, is_staff=False) if pk else None
    form = UserForm(request.POST or None, instance=person, initial={} if pk else {'is_active': True})
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        if not user.is_active:
            release_resources(user)
        messages.success(request, f'{user.name} was saved.')
        return redirect('user_list')
    return render(request, 'guesthouse/form_page.html', {
        'form': form, 'title': 'Edit user' if pk else 'Add user', 'back': 'user_list'})


@admin_required
@require_POST
def user_toggle(request, pk):
    person = get_object_or_404(User, pk=pk, is_staff=False)
    person.is_active = not person.is_active
    person.save(update_fields=['is_active'])
    if not person.is_active:
        release_resources(person)
    messages.success(request, f'{person.name} was {"activated" if person.is_active else "deactivated"}.')
    return redirect('user_list')
