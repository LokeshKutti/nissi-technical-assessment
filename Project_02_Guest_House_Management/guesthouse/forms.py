"""Forms: the input fields and the validation rules."""
from django import forms
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone

from .models import Bed, ChangeRequest, CleaningTask, Issue, User

MAX_PHOTO_MB = 5


class DateInput(forms.DateInput):
    input_type = 'date'


def check_photo_size(photo):
    if photo and photo.size > MAX_PHOTO_MB * 1024 * 1024:
        raise forms.ValidationError(f'The photograph must be smaller than {MAX_PHOTO_MB} MB.')
    return photo


class UserForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput, required=False,
        help_text='Required for a new user. When editing, leave empty to keep the current one.',
    )

    class Meta:
        model = User
        fields = ['name', 'employee_id', 'department', 'email', 'mobile', 'username', 'is_active']
        labels = {'is_active': 'Active account'}
        help_texts = {'username': 'Used to log in.'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        self.fields['mobile'].required = True
        self.fields['department'].required = True

    def clean_mobile(self):
        mobile = self.cleaned_data['mobile'].replace(' ', '')
        if not mobile.lstrip('+').isdigit() or len(mobile.lstrip('+')) < 10:
            raise forms.ValidationError('Enter a valid mobile number (at least 10 digits).')
        return mobile

    def clean_password(self):
        password = self.cleaned_data['password']
        if not password and not self.instance.pk:
            raise forms.ValidationError('Enter a password for the new user.')
        if password:
            validate_password(password)
        return password

    def save(self, commit=True):
        user = super().save(commit=False)
        if self.cleaned_data['password']:
            user.set_password(self.cleaned_data['password'])  # stored encrypted (hashed)
        if commit:
            user.save()
        return user


class ScheduleForm(forms.ModelForm):
    class Meta:
        model = CleaningTask
        fields = ['assignee', 'date']
        widgets = {'date': DateInput}
        labels = {'assignee': 'Assigned person', 'date': 'Cleaning date'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['assignee'].queryset = User.objects.filter(is_active=True, is_staff=False).order_by('name')

    def clean_date(self):
        date = self.cleaned_data['date']
        if date < timezone.localdate() and date != self.initial.get('date'):
            raise forms.ValidationError('The date cannot be in the past.')
        same_week = CleaningTask.objects.filter(week_start=CleaningTask.monday_of(date))
        if same_week.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('That week already has a cleaning schedule.')
        return date


class ChangeRequestForm(forms.ModelForm):
    class Meta:
        model = ChangeRequest
        fields = ['proposed_date', 'reason']
        widgets = {'proposed_date': DateInput}
        labels = {'proposed_date': 'Earlier date I can clean'}

    def __init__(self, *args, task, **kwargs):
        super().__init__(*args, **kwargs)
        self.task = task

    def clean_proposed_date(self):
        date = self.cleaned_data['proposed_date']
        if date < timezone.localdate() or date >= self.task.date or date < self.task.week_start:
            raise forms.ValidationError(
                'Choose a day in the same week, from today and before the scheduled date.')
        return date


class CompletionForm(forms.Form):
    photo = forms.ImageField(label='Photograph as proof')
    notes = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))

    def clean_photo(self):
        return check_photo_size(self.cleaned_data['photo'])


class BedForm(forms.ModelForm):
    class Meta:
        model = Bed
        fields = ['number']


class AssignBedForm(forms.Form):
    occupant = forms.ModelChoiceField(queryset=User.objects.none(), empty_label='Choose a user')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only active users who do not have a bed yet.
        self.fields['occupant'].queryset = User.objects.filter(
            is_active=True, is_staff=False, bed__isnull=True).order_by('name')


class IssueForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ['category', 'title', 'description', 'photo', 'occurred_at']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
            'occurred_at': forms.DateTimeInput(attrs={'type': 'datetime-local'}, format='%Y-%m-%dT%H:%M'),
        }

    def clean_photo(self):
        return check_photo_size(self.cleaned_data.get('photo'))

    def clean_occurred_at(self):
        value = self.cleaned_data['occurred_at']
        if value > timezone.now() + timezone.timedelta(minutes=1):
            raise forms.ValidationError('The date / time cannot be in the future.')
        return value


class IssueUpdateForm(forms.ModelForm):
    class Meta:
        model = Issue
        fields = ['status', 'hr_response']
        widgets = {'hr_response': forms.Textarea(attrs={'rows': 4})}

    def clean(self):
        data = super().clean()
        closing = data.get('status') in (Issue.Status.RESOLVED, Issue.Status.CLOSED)
        if closing and not data.get('hr_response', '').strip():
            self.add_error('hr_response', 'Record the resolution details before resolving or closing.')
        if data.get('status') == Issue.Status.FORWARDED and not self.instance.forwarded_at:
            self.add_error('status', 'Use the "Forward to HR" button to send the email first.')
        return data
