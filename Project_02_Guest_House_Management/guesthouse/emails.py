"""Builds the email that sends an issue to HR."""
from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone


def hr_email_parts(issue):
    subject = f'[{issue.code}] {issue.category} issue: {issue.title}'
    body = '\n'.join([
        f'Issue ID: {issue.code}',
        f'Reported By: {issue.reporter.name}',
        f'Employee ID: {issue.reporter.employee_id}',
        f'Issue Category: {issue.category}',
        f'Issue Description: {issue.description}',
        f'Reported Date: {timezone.localtime(issue.created_at):%d %b %Y, %I:%M %p}',
        f'Photograph: {"Attached" if issue.photo else "Not provided"}',
    ])
    return subject, body


def send_to_hr(issue):
    subject, body = hr_email_parts(issue)
    email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [settings.HR_EMAIL])
    if issue.photo:
        email.attach_file(issue.photo.path)
    email.send()
