"""Home page, dashboards and location."""
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.utils import timezone

from ..decorators import admin_required, user_required
from ..models import Bed, CleaningTask, Issue, MachineSession, User


@login_required
def home(request):
    """After login, send each role to its own dashboard."""
    return redirect('admin_dashboard' if request.user.is_staff else 'user_dashboard')


def bed_summary():
    total = Bed.objects.count()
    occupied = Bed.objects.filter(occupant__isnull=False).count()
    return {'total': total, 'occupied': occupied, 'available': total - occupied}


@user_required
def user_dashboard(request):
    upcoming = CleaningTask.objects.filter(
        week_start__gte=CleaningTask.monday_of(timezone.localdate())
    ).select_related('assignee')[:3]
    return render(request, 'guesthouse/user_dashboard.html', {
        'upcoming': upcoming,
        'session': MachineSession.current(),
        'beds': bed_summary(),
        'issues': request.user.issues.all()[:5],
    })


@admin_required
def admin_dashboard(request):
    closed = [Issue.Status.RESOLVED, Issue.Status.CLOSED]
    return render(request, 'guesthouse/admin_dashboard.html', {
        'total_users': User.objects.filter(is_staff=False).count(),
        'beds': bed_summary(),
        'session': MachineSession.current(),
        'pending_cleaning': CleaningTask.objects.exclude(status=CleaningTask.Status.COMPLETED).count(),
        'total_issues': Issue.objects.count(),
        'pending_issues': Issue.objects.exclude(status__in=closed).count(),
        'resolved_issues': Issue.objects.filter(status__in=closed).count(),
        'recent_issues': Issue.objects.select_related('reporter')[:5],
    })


@login_required
def location(request):
    return render(request, 'guesthouse/location.html')
