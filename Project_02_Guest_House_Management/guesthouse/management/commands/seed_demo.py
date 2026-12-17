"""python manage.py seed_demo  ->  fills an empty database with sample data."""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from guesthouse.models import Bed, CleaningTask, Issue, MachineSession, User

# DEMO ONLY. These logins are listed in the README. Never use them for real accounts.
ADMIN_PASSWORD = 'Admin@12345'
USER_PASSWORD = 'User@12345'

PEOPLE = [
    ('arun', 'Arun Kumar', 'EMP001', 'Engineering', '9000000001'),
    ('priya', 'Priya Sharma', 'EMP002', 'HR', '9000000002'),
    ('irfan', 'Mohammed Irfan', 'EMP003', 'Accounts', '9000000003'),
    ('divya', 'Divya Ramesh', 'EMP004', 'Engineering', '9000000004'),
]


class Command(BaseCommand):
    help = 'Create demo users and sample data.'

    def handle(self, *args, **options):
        if User.objects.exists():
            self.stdout.write('Data already exists. Nothing was changed.')
            return

        User.objects.create_user(
            username='admin', password=ADMIN_PASSWORD, name='Admin', employee_id='ADM001',
            email='admin@example.com', is_staff=True)
        users = [
            User.objects.create_user(
                username=username, password=USER_PASSWORD, name=name, employee_id=emp,
                department=dept, mobile=mobile, email=f'{username}@example.com')
            for username, name, emp, dept, mobile in PEOPLE
        ]

        for index in range(1, 7):
            Bed.objects.create(number=f'B{index:02d}', occupant=users[index - 1] if index <= len(users) else None)

        today = timezone.localdate()
        saturday = CleaningTask.monday_of(today) + timedelta(days=5)
        if saturday < today:
            saturday = today
        CleaningTask.objects.create(assignee=users[0], date=saturday)
        CleaningTask.objects.create(assignee=users[1], date=CleaningTask.monday_of(today) + timedelta(days=12))
        CleaningTask.objects.create(
            assignee=users[2], date=CleaningTask.monday_of(today) - timedelta(days=2),
            status=CleaningTask.Status.COMPLETED)

        now = timezone.now()
        MachineSession.objects.create(user=users[1], started_at=now - timedelta(days=1, hours=2),
                                      ended_at=now - timedelta(days=1, hours=1))

        Issue.objects.create(reporter=users[0], category=Issue.Category.PLUMBING,
                             title='Bathroom tap leaking', description='The tap keeps dripping.')
        Issue.objects.create(reporter=users[1], category=Issue.Category.ELECTRICAL,
                             title='Fan not working', description='The ceiling fan in room 2 does not start.',
                             status=Issue.Status.RESOLVED, hr_response='Electrician replaced the capacitor.')

        self.stdout.write(self.style.SUCCESS('Demo data created. Logins are in README.md.'))
