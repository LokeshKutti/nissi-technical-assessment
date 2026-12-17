"""python manage.py test  ->  checks the important rules."""
from datetime import timedelta
from io import BytesIO, StringIO
from shutil import rmtree
from tempfile import mkdtemp

from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from .models import Bed, ChangeRequest, CleaningTask, Issue, MachineSession, User

TEMP_MEDIA = mkdtemp()


def picture():
    buffer = BytesIO()
    Image.new('RGB', (10, 10), 'green').save(buffer, 'PNG')
    return SimpleUploadedFile('proof.png', buffer.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=TEMP_MEDIA,
                   EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
class GuestHouseTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        self.admin = User.objects.get(username='admin')
        self.arun = User.objects.get(username='arun')
        self.priya = User.objects.get(username='priya')

    def post(self, user, name, *args, data=None):
        self.client.force_login(user)
        return self.client.post(reverse(name, args=args), data or {}, follow=True)

    def test_every_page_opens_for_the_right_role(self):
        task = CleaningTask.objects.first()
        issue = Issue.objects.filter(reporter=self.arun).first()
        shared = [('cleaning_list',), ('cleaning_detail', task.pk), ('washing',), ('bed_list',),
                  ('issue_list',), ('issue_detail', issue.pk), ('location',)]
        pages = {
            self.arun: shared + [('user_dashboard',), ('issue_create',)],
            self.admin: shared + [('admin_dashboard',), ('user_list',), ('user_add',),
                                  ('user_detail', self.arun.pk), ('user_edit', self.arun.pk),
                                  ('schedule_add',), ('bed_add',)],
        }
        for user, names in pages.items():
            self.client.force_login(user)
            for name, *args in names:
                response = self.client.get(reverse(name, args=args))
                self.assertEqual(response.status_code, 200, f'{user.username}: {name}')

    def test_user_cannot_open_admin_pages_or_others_issues(self):
        self.client.force_login(self.arun)
        self.assertEqual(self.client.get(reverse('user_list')).status_code, 403)
        other = Issue.objects.filter(reporter=self.priya).first()
        self.assertEqual(self.client.get(reverse('issue_detail', args=[other.pk])).status_code, 404)

    def test_only_one_person_can_use_the_machine(self):
        self.post(self.arun, 'washing_start')
        response = self.post(self.priya, 'washing_start')
        self.assertContains(response, 'already using')
        self.assertEqual(MachineSession.current().user, self.arun)
        with self.assertRaises(IntegrityError), transaction.atomic():
            MachineSession.objects.create(user=self.priya)

    def test_only_the_current_user_can_release(self):
        self.post(self.arun, 'washing_start')
        self.post(self.priya, 'washing_release')
        self.assertIsNotNone(MachineSession.current())
        self.post(self.arun, 'washing_release')
        self.assertIsNone(MachineSession.current())

    def test_photo_submission_and_approval(self):
        task = CleaningTask.objects.get(assignee=self.arun)
        self.post(self.arun, 'cleaning_submit', task.pk, data={})
        task.refresh_from_db()
        self.assertEqual(task.status, 'Scheduled')  # a photograph is required
        self.post(self.arun, 'cleaning_submit', task.pk, data={'photo': picture()})
        task.refresh_from_db()
        self.assertEqual(task.status, 'Pending Verification')
        self.post(self.admin, 'cleaning_verify', task.pk, 'approve')
        task.refresh_from_db()
        self.assertEqual(task.status, 'Completed')

    def test_change_request_moves_the_date_earlier(self):
        monday = CleaningTask.monday_of(timezone.localdate()) + timedelta(days=21)
        task = CleaningTask.objects.create(assignee=self.arun, date=monday + timedelta(days=5))
        self.post(self.arun, 'change_request_create', task.pk,
                  data={'proposed_date': monday + timedelta(days=6), 'reason': 'Later'})
        self.assertFalse(ChangeRequest.objects.exists())  # later dates are refused
        self.post(self.arun, 'change_request_create', task.pk,
                  data={'proposed_date': monday + timedelta(days=3), 'reason': 'Travelling'})
        change = ChangeRequest.objects.get()
        self.post(self.admin, 'change_request_decide', change.pk, 'approve')
        task.refresh_from_db()
        self.assertEqual(task.date, monday + timedelta(days=3))

    def test_one_schedule_per_week(self):
        task = CleaningTask.objects.get(assignee=self.priya)
        response = self.post(self.admin, 'schedule_add', data={'assignee': self.arun.pk, 'date': task.date})
        self.assertContains(response, 'already has a cleaning schedule')

    def test_bed_assignment_and_deactivation(self):
        self.post(self.admin, 'user_toggle', self.arun.pk)
        self.assertFalse(Bed.objects.filter(occupant=self.arun).exists())
        empty = Bed.objects.filter(occupant__isnull=True).first()
        self.post(self.admin, 'bed_assign', empty.pk, data={'occupant': self.priya.pk})
        empty.refresh_from_db()
        self.assertIsNone(empty.occupant)  # Priya already has a bed

    def test_issue_flow_and_hr_email(self):
        self.post(self.arun, 'issue_create', data={
            'category': 'Furniture', 'title': 'Broken chair', 'description': 'One leg is loose.',
            'occurred_at': timezone.localtime().strftime('%Y-%m-%dT%H:%M'), 'photo': picture()})
        issue = Issue.objects.get(title='Broken chair')
        self.post(self.admin, 'issue_forward', issue.pk)
        for text in [issue.code, 'Arun Kumar', 'EMP001', 'Furniture', 'One leg is loose.', 'Reported Date']:
            self.assertIn(text, mail.outbox[0].body)
        self.assertEqual(len(mail.outbox[0].attachments), 1)
        self.post(self.admin, 'issue_detail', issue.pk, data={'status': 'Resolved', 'hr_response': ''})
        issue.refresh_from_db()
        self.assertEqual(issue.status, 'Forwarded to HR')  # resolution details are required
        self.post(self.admin, 'issue_detail', issue.pk, data={'status': 'Resolved', 'hr_response': 'Fixed'})
        issue.refresh_from_db()
        self.assertEqual(issue.status, 'Resolved')

    def test_add_user_rejects_duplicate_employee_id(self):
        response = self.post(self.admin, 'user_add', data={
            'name': 'New', 'employee_id': 'EMP001', 'department': 'HR', 'email': 'n@example.com',
            'mobile': '9000000009', 'username': 'newuser', 'password': 'Str0ng!Pass9', 'is_active': 'on'})
        self.assertContains(response, 'already exists')

    def make_request(self):
        """A task three weeks ahead with a waiting request to clean earlier."""
        monday = CleaningTask.monday_of(timezone.localdate()) + timedelta(days=21)
        task = CleaningTask.objects.create(assignee=self.arun, date=monday + timedelta(days=5))
        self.post(self.arun, 'change_request_create', task.pk,
                  data={'proposed_date': monday + timedelta(days=3), 'reason': 'Travelling'})
        return monday, task, ChangeRequest.objects.get()

    def test_rescheduling_cancels_the_old_change_request(self):
        monday, task, change = self.make_request()
        self.post(self.admin, 'schedule_edit', task.pk,
                  data={'assignee': self.arun.pk, 'date': monday + timedelta(days=12)})
        CleaningTask.objects.create(assignee=self.priya, date=monday + timedelta(days=5))
        response = self.post(self.admin, 'change_request_decide', change.pk, 'approve')
        self.assertLess(response.status_code, 500)
        task.refresh_from_db()
        self.assertEqual(task.date, monday + timedelta(days=12))

    def test_reassigning_cancels_the_old_change_request(self):
        monday, task, change = self.make_request()
        self.post(self.admin, 'schedule_edit', task.pk,
                  data={'assignee': self.priya.pk, 'date': task.date})
        change.refresh_from_db()
        self.assertEqual(change.status, 'Rejected')

    def test_forwarded_status_needs_a_real_email(self):
        issue = Issue.objects.filter(reporter=self.arun).first()
        self.post(self.admin, 'issue_detail', issue.pk, data={'status': 'Forwarded to HR', 'hr_response': ''})
        issue.refresh_from_db()
        self.assertEqual(issue.status, 'Submitted')

    def test_dashboard_issue_cards_filter_the_list(self):
        self.client.force_login(self.admin)
        for group, count in [('pending', 1), ('finished', 1)]:
            response = self.client.get(reverse('issue_list'), {'status': group})
            self.assertEqual(len(response.context['issues']), count, group)

    def test_sent_back_cleaning_is_not_shown_as_submitted(self):
        task = CleaningTask.objects.get(assignee=self.arun)
        self.post(self.arun, 'cleaning_submit', task.pk, data={'photo': picture()})
        self.post(self.admin, 'cleaning_verify', task.pk, 'reject')
        task.refresh_from_db()
        self.assertIsNone(task.submitted_at)
