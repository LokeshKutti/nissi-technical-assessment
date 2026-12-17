"""Raising issues (user) and handling them (admin)."""
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from ..decorators import admin_required, user_required
from ..emails import hr_email_parts, send_to_hr
from ..forms import IssueForm, IssueUpdateForm
from ..models import Issue


def visible_issues(user):
    """Admins see every issue; users see only their own."""
    issues = Issue.objects.select_related('reporter')
    return issues if user.is_staff else issues.filter(reporter=user)


@login_required
def issue_list(request):
    status = request.GET.get('status', '')
    category = request.GET.get('category', '')
    issues = visible_issues(request.user)
    finished = [Issue.Status.RESOLVED, Issue.Status.CLOSED]
    if status == 'pending':
        issues = issues.exclude(status__in=finished)
    elif status == 'finished':
        issues = issues.filter(status__in=finished)
    elif status:
        issues = issues.filter(status=status)
    if category:
        issues = issues.filter(category=category)
    return render(request, 'guesthouse/issue_list.html', {
        'issues': issues, 'status': status, 'category': category,
        'statuses': Issue.Status.values, 'categories': Issue.Category.values})


@user_required
def issue_create(request):
    form = IssueForm(request.POST or None, request.FILES or None,
                     initial={'occurred_at': timezone.localtime()})
    if request.method == 'POST' and form.is_valid():
        issue = form.save(commit=False)
        issue.reporter = request.user
        issue.save()
        messages.success(request, f'Issue {issue.code} submitted.')
        return redirect('issue_detail', pk=issue.pk)
    return render(request, 'guesthouse/form_page.html', {
        'form': form, 'title': 'Raise an issue', 'back': 'issue_list'})


@login_required
def issue_detail(request, pk):
    issue = get_object_or_404(visible_issues(request.user), pk=pk)
    context = {'issue': issue}
    if request.user.is_staff:
        context['form'] = IssueUpdateForm(request.POST or None, instance=issue)
        if request.method == 'POST':
            if context['form'].is_valid():
                context['form'].save()
                messages.success(request, 'Issue updated.')
                return redirect('issue_detail', pk=pk)
            # Show the saved values in the header, not the rejected ones.
            context['issue'] = Issue.objects.get(pk=pk)
        context['email_subject'], context['email_body'] = hr_email_parts(context['issue'])
    return render(request, 'guesthouse/issue_detail.html', context)


@admin_required
@require_POST
def issue_forward(request, pk):
    issue = get_object_or_404(Issue, pk=pk)
    if issue.status in (Issue.Status.RESOLVED, Issue.Status.CLOSED):
        messages.error(request, 'This issue is already finished.')
        return redirect('issue_detail', pk=pk)
    try:
        send_to_hr(issue)
    except OSError:
        messages.error(request, 'The email could not be sent. Please try again.')
    else:
        issue.forwarded_at = timezone.now()
        if issue.status in (Issue.Status.SUBMITTED, Issue.Status.REVIEW):
            issue.status = Issue.Status.FORWARDED
        issue.save()
        messages.success(request, 'Forwarded to HR (simulated: the email is printed in the server terminal).')
    return redirect('issue_detail', pk=pk)
