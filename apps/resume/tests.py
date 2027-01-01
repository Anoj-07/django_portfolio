import datetime
from importlib import import_module

from django.apps import apps
from django.contrib.auth.models import Permission, User
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.chatbot.answers import answer_question

from .models import Education, Experience

JOB = {
    'role': 'Backend developer', 'company': 'Acme', 'employment_type': 'full_time',
    'start_date': '2024-01-15', 'end_date': '', 'description': '• Built APIs\n- Wrote tests\n', 'is_published': 'on',
}
COURSE = {
    'degree': 'BSc Computing', 'institution': 'Far Western University', 'start_date': '2019-08-01',
    'end_date': '2023-07-01', 'grade': 'GPA 3.6', 'is_published': 'on',
}


class StaffTests(TestCase):
    def setUp(self):
        self.client.force_login(User.objects.create_superuser('boss'))

    def test_create_edit_and_delete_on_the_website(self):
        for kind, model, data, field in (
            ('experience', Experience, JOB, 'role'), ('education', Education, COURSE, 'degree'),
        ):
            with self.subTest(kind=kind):
                response = self.client.post(reverse('resume:add', args=[kind]), data, follow=True)
                self.assertEqual(response.redirect_chain[0][0], f'/experience/#{kind}')
                self.assertContains(response, data[field])
                entry = model.objects.get()

                edit = reverse('resume:edit', args=[kind, entry.pk])
                self.assertContains(self.client.get(edit), f'value="{data["start_date"]}"')
                self.client.post(edit, {**data, field: 'Changed'})
                entry.refresh_from_db()
                self.assertEqual(getattr(entry, field), 'Changed')

                delete = reverse('resume:delete', args=[kind, entry.pk])
                self.assertContains(self.client.get(delete), 'be undone')
                self.assertTrue(model.objects.exists())  # opening the page deletes nothing
                self.client.post(delete)
                self.assertFalse(model.objects.exists())

    def test_create_edit_and_delete_in_the_admin(self):
        for name, model, data, field in (
            ('resume_experience', Experience, JOB, 'role'), ('resume_education', Education, COURSE, 'degree'),
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(f'admin:{name}_add')).status_code, 200)
                self.client.post(reverse(f'admin:{name}_add'), data)
                entry = model.objects.get()
                self.assertContains(self.client.get(reverse(f'admin:{name}_changelist')), data[field])
                self.client.post(reverse(f'admin:{name}_change', args=[entry.pk]), {**data, field: 'Changed'})
                entry.refresh_from_db()
                self.assertEqual(getattr(entry, field), 'Changed')
                self.client.post(reverse(f'admin:{name}_delete', args=[entry.pk]), {'post': 'yes'})
                self.assertFalse(model.objects.exists())

    def test_end_before_start_is_rejected(self):
        response = self.client.post(reverse('resume:add', args=['experience']), {**JOB, 'end_date': '2020-01-01'})
        self.assertContains(response, 'must be after the start date')
        self.assertFalse(Experience.objects.exists())

    def test_unknown_kind_is_not_found(self):
        self.assertEqual(self.client.get('/resume/users/add/').status_code, 404)

    def test_admin_sidebar_uses_the_project_settings(self):
        response = self.client.get(reverse('admin:index'))
        self.assertContains(response, reverse('admin:resume_experience_changelist'))
        self.assertContains(response, 'Portfolio Admin')


class VisitorTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        day = datetime.date
        cls.old = Experience.objects.create(
            role='Intern', company='OldCo', start_date=day(2020, 1, 1), end_date=day(2021, 1, 1))
        cls.current = Experience.objects.create(
            role='Lead', company='NewCo', start_date=day(2022, 1, 1), description='• One\n\n- Two')
        cls.hidden = Experience.objects.create(
            role='Secret job', company='HiddenCo', start_date=day(2023, 1, 1), is_published=False)

    def test_visitors_see_published_entries_newest_first_and_no_controls(self):
        for address in ('/', '/experience/'):
            with self.subTest(address=address):
                page = self.client.get(address).content.decode()
                self.assertLess(page.index('NewCo'), page.index('OldCo'))
                self.assertIn('present', page)
                for private in ('Secret job', '/resume/', 'id="education"'):
                    self.assertNotIn(private, page)

    def test_page_lists_experience_then_education(self):
        Education.objects.create(degree='BSc', institution='Uni', start_date=datetime.date(2019, 1, 1))
        page = self.client.get('/experience/').content.decode()
        self.assertLess(page.index('id="experience"'), page.index('id="education"'))

    def test_empty_page_says_so(self):
        Experience.objects.all().delete()
        self.assertContains(self.client.get('/experience/'), 'Nothing here yet')

    def test_only_permitted_staff_can_change_anything(self):
        urls = [
            reverse('resume:add', args=['experience']),
            reverse('resume:edit', args=['experience', self.old.pk]),
            reverse('resume:delete', args=['experience', self.old.pk]),
        ]
        for url in urls:
            for response in (self.client.get(url), self.client.post(url, JOB)):
                # Not a redirect to the login page: that would reveal the private ADMIN_URL.
                self.assertEqual(response.status_code, 404)
                self.assertNotContains(response, reverse('admin:index'), status_code=404)
        ordinary = User.objects.create_user('ordinary')
        ordinary.user_permissions.set(Permission.objects.filter(content_type__app_label='resume'))
        for user in (ordinary, User.objects.create_user('helper', is_staff=True)):
            self.client.force_login(user)
            for url in urls:
                self.assertEqual(self.client.post(url, JOB).status_code, 403)
        self.assertEqual(Experience.objects.count(), 3)

    def test_bullets_are_cleaned(self):
        self.assertEqual(self.current.points, ['One', 'Two'])

    @override_settings(GROQ_API_KEY='')
    def test_chatbot_knows_published_entries_only(self):
        self.assertIn('NewCo', answer_question('Where do you work now?').text)
        self.assertIn('OldCo', answer_question('Tell me about the job at OldCo').text)
        self.assertNotIn('HiddenCo', answer_question('Tell me about HiddenCo').text)


class FirstContentTests(TestCase):
    """The one-time copy of content to the live site (migration 0002)."""
    copy = staticmethod(import_module('apps.resume.migrations.0002_first_content').add_content)

    def counts(self):
        return [apps.get_model(name).objects.count() for name in (
            'resume.Experience', 'resume.Education', 'projects.Project', 'blog.BlogPost')]

    def test_fills_an_empty_site_once(self):
        User.objects.create_user('owner')
        self.copy(apps, None)
        first = self.counts()
        self.assertNotIn(0, first)
        self.copy(apps, None)
        self.assertEqual(self.counts(), first)

    def test_keeps_what_is_already_there(self):
        User.objects.create_user('owner')
        Experience.objects.create(role='Mine', company='Here', start_date=datetime.date(2024, 1, 1))
        self.copy(apps, None)
        self.assertEqual(Experience.objects.get().role, 'Mine')

    def test_does_nothing_without_a_user(self):
        self.copy(apps, None)
        self.assertEqual(self.counts(), [0, 0, 0, 0])
