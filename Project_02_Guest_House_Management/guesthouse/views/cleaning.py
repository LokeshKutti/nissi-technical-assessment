"""Weekly kitchen cleaning: schedule, change requests, photo proof, approval."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required

from ..decorators import admin_required, user_required
from ..forms import ChangeRequestForm, CompletionForm, ScheduleForm
from ..models import ChangeRequest, CleaningTask


@login_required
def cleaning_list(request):
    tasks = CleaningTask.objects.select_related('assignee').order_by('-date')
    pending = ChangeRequest.objects.filter(status=ChangeRequest.Status.PENDING).select_related('task__assignee')
    return render(request, 'guesthouse/cleaning_list.html', {
        'tasks': tasks, 'pending_requests': pending if request.user.is_staff else []})


@login_required
def cleaning_detail(request, pk):
    task = get_object_or_404(CleaningTask.objects.select_related('assignee'), pk=pk)
    mine = task.assignee == request.user
    return render(request, 'guesthouse/cleaning_detail.html', {
        'task': task,
        'mine': mine,
        # The photo and notes are for the admin and the person who did the work.
        'can_see_proof': mine or request.user.is_staff,
        'completion_form': CompletionForm(),
        'change_form': ChangeRequestForm(task=task),
        'requests': task.change_requests.all(),
    })


def own_open_task(request, pk):
    """Only the assigned person can act, and only while the task is not finished."""
    return get_object_or_404(
        CleaningTask, pk=pk, assignee=request.user,
        status__in=[CleaningTask.Status.SCHEDULED, CleaningTask.Status.IN_PROGRESS])


@user_required
@require_POST
def cleaning_start(request, pk):
    task = own_open_task(request, pk)
    task.status = CleaningTask.Status.IN_PROGRESS
    task.save()
    messages.success(request, 'Cleaning marked as in progress.')
    return redirect('cleaning_detail', pk=pk)


@user_required
@require_POST
def cleaning_submit(request, pk):
    task = own_open_task(request, pk)
    form = CompletionForm(request.POST, request.FILES)
    if form.is_valid():
        task.photo = form.cleaned_data['photo']
        task.notes = form.cleaned_data['notes']
        task.submitted_at = timezone.now()
        task.status = CleaningTask.Status.PENDING
        task.save()
        task.change_requests.filter(status=ChangeRequest.Status.PENDING).update(
            status=ChangeRequest.Status.REJECTED)
        messages.success(request, 'Submitted. Waiting for admin verification.')
    else:
        for errors in form.errors.values():
            messages.error(request, errors[0])
    return redirect('cleaning_detail', pk=pk)


@user_required
@require_POST
def change_request_create(request, pk):
    task = own_open_task(request, pk)
    form = ChangeRequestForm(request.POST, task=task)
    if task.change_requests.filter(status=ChangeRequest.Status.PENDING).exists():
        messages.error(request, 'You already have a request waiting for a reply.')
    elif form.is_valid():
        change = form.save(commit=False)
        change.task = task
        change.save()
        messages.success(request, 'Change request sent to the admin.')
    else:
        for errors in form.errors.values():
            messages.error(request, errors[0])
    return redirect('cleaning_detail', pk=pk)


@admin_required
@require_POST
def change_request_decide(request, pk, decision):
    change = get_object_or_404(ChangeRequest, pk=pk, status=ChangeRequest.Status.PENDING)
    if decision == 'approve' and change.proposed_date < timezone.localdate():
        change.status = ChangeRequest.Status.REJECTED
        messages.error(request, 'The proposed day has already passed, so the request was rejected.')
    elif decision == 'approve':
        change.status = ChangeRequest.Status.APPROVED
        change.task.date = change.proposed_date
        change.task.save()
        messages.success(request, 'Request approved and the date was changed.')
    else:
        change.status = ChangeRequest.Status.REJECTED
        messages.success(request, 'Request rejected.')
    change.save()
    return redirect('cleaning_list')


@admin_required
def schedule_form(request, pk=None):
    """Create a schedule (no pk), or change the person / date."""
    task = None
    if pk:
        task = get_object_or_404(
            CleaningTask, pk=pk,
            status__in=[CleaningTask.Status.SCHEDULED, CleaningTask.Status.IN_PROGRESS])
    old_assignee = task.assignee_id if task else None
    old_date = task.date if task else None
    form = ScheduleForm(request.POST or None, instance=task)
    if request.method == 'POST' and form.is_valid():
        saved = form.save(commit=False)
        if old_assignee and saved.assignee_id != old_assignee:
            saved.status = CleaningTask.Status.SCHEDULED  # the new person has not started
        saved.save()
        if old_date and (saved.date != old_date or saved.assignee_id != old_assignee):
            saved.change_requests.filter(status=ChangeRequest.Status.PENDING).update(
                status=ChangeRequest.Status.REJECTED)
        messages.success(request, 'Cleaning schedule saved.')
        return redirect('cleaning_list')
    return render(request, 'guesthouse/form_page.html', {
        'form': form, 'title': 'Reschedule cleaning' if pk else 'New weekly schedule', 'back': 'cleaning_list'})


@admin_required
@require_POST
def cleaning_verify(request, pk, decision):
    task = get_object_or_404(CleaningTask, pk=pk, status=CleaningTask.Status.PENDING)
    if decision == 'approve':
        task.status = CleaningTask.Status.COMPLETED
        task.verified_at = timezone.now()
        messages.success(request, 'Cleaning verified as completed.')
    else:
        task.status = CleaningTask.Status.IN_PROGRESS
        task.submitted_at = None
        messages.success(request, 'Sent back. The person must submit a new photograph.')
    task.save()
    return redirect('cleaning_detail', pk=pk)
