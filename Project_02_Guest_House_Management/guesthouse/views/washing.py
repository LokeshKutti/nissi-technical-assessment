"""Washing machine: start, release and history."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..decorators import user_required
from ..models import MachineSession


@login_required
def washing(request):
    return render(request, 'guesthouse/washing.html', {
        'session': MachineSession.current(),
        'history': MachineSession.objects.select_related('user')[:15],
    })


@user_required
@require_POST
def washing_start(request):
    try:
        with transaction.atomic():
            MachineSession.objects.create(user=request.user)
    except IntegrityError:
        # The database constraint blocked a second active session.
        messages.error(request, 'Sorry, someone else is already using the machine.')
    else:
        messages.success(request, 'The machine is now yours. Release it when you finish.')
    return redirect('washing')


@user_required
@require_POST
def washing_release(request):
    # The filter includes user=request.user, so nobody can release another person's session.
    released = MachineSession.objects.filter(user=request.user, ended_at__isnull=True).update(
        ended_at=timezone.now())
    if released:
        messages.success(request, 'Machine released. Thank you.')
    else:
        messages.error(request, 'You are not using the machine.')
    return redirect('washing')
