"""The database tables. One class = one table."""
from datetime import timedelta

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Q
from django.utils import timezone


class User(AbstractUser):
    """A login account. is_staff=True means admin; is_active=False means deactivated."""
    name = models.CharField(max_length=100)
    employee_id = models.CharField('Employee ID', max_length=20, unique=True)
    department = models.CharField(max_length=50, blank=True)
    mobile = models.CharField('Mobile number', max_length=15, blank=True)

    REQUIRED_FIELDS = ['name', 'employee_id']

    def __str__(self):
        return f'{self.name} ({self.employee_id})'


class CleaningTask(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'Scheduled'
        IN_PROGRESS = 'In Progress'
        PENDING = 'Pending Verification'
        COMPLETED = 'Completed'

    assignee = models.ForeignKey(User, on_delete=models.PROTECT, related_name='cleaning_tasks')
    date = models.DateField()
    # The Monday of that week. unique=True allows only one task per week.
    week_start = models.DateField(unique=True, editable=False)
    status = models.CharField(max_length=30, choices=Status, default=Status.SCHEDULED)
    photo = models.ImageField(upload_to='cleaning/', blank=True)
    notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['date']

    @staticmethod
    def monday_of(date):
        return date - timedelta(days=date.weekday())

    def save(self, *args, **kwargs):
        self.week_start = self.monday_of(self.date)
        super().save(*args, **kwargs)

    @property
    def is_open(self):
        """True while the cleaning still has to be done."""
        return self.status in (self.Status.SCHEDULED, self.Status.IN_PROGRESS)


class ChangeRequest(models.Model):
    """The assigned person asks to clean on an earlier day."""
    class Status(models.TextChoices):
        PENDING = 'Pending'
        APPROVED = 'Approved'
        REJECTED = 'Rejected'

    task = models.ForeignKey(CleaningTask, on_delete=models.CASCADE, related_name='change_requests')
    proposed_date = models.DateField()
    reason = models.CharField(max_length=200)
    status = models.CharField(max_length=10, choices=Status, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


class MachineSession(models.Model):
    """One use of the washing machine. ended_at is empty while it is in use."""
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='machine_sessions')
    machine = models.PositiveSmallIntegerField(default=1, editable=False)
    started_at = models.DateTimeField(default=timezone.now)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        constraints = [
            # The DATABASE refuses a second unfinished session, even if two
            # people press "Start Using" at exactly the same moment.
            models.UniqueConstraint(
                fields=['machine'], condition=Q(ended_at__isnull=True),
                name='one_active_session_per_machine',
            ),
        ]

    @classmethod
    def current(cls):
        return cls.objects.filter(ended_at__isnull=True).select_related('user').first()


class Bed(models.Model):
    number = models.CharField('Bed number', max_length=10, unique=True)
    # OneToOne: a person can occupy only one bed. Empty means the bed is available.
    occupant = models.OneToOneField(User, null=True, blank=True, on_delete=models.SET_NULL, related_name='bed')

    class Meta:
        ordering = ['number']

    @property
    def status(self):
        return 'Occupied' if self.occupant else 'Available'


class Issue(models.Model):
    class Category(models.TextChoices):
        ELECTRICAL = 'Electrical'
        PLUMBING = 'Plumbing'
        CLEANING = 'Cleaning'
        WASHING = 'Washing Machine'
        FURNITURE = 'Furniture'
        OTHER = 'Other'

    class Status(models.TextChoices):
        SUBMITTED = 'Submitted'
        REVIEW = 'Under Review'
        FORWARDED = 'Forwarded to HR'
        IN_PROGRESS = 'In Progress'
        RESOLVED = 'Resolved'
        CLOSED = 'Closed'

    reporter = models.ForeignKey(User, on_delete=models.PROTECT, related_name='issues')
    category = models.CharField(max_length=20, choices=Category)
    title = models.CharField(max_length=100)
    description = models.TextField()
    photo = models.ImageField('Photograph', upload_to='issues/', blank=True)
    occurred_at = models.DateTimeField('Date / time', default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=Status, default=Status.SUBMITTED)
    hr_response = models.TextField('HR response / resolution details', blank=True)
    forwarded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    @property
    def code(self):
        return f'ISS-{self.pk:04d}'
