import datetime
import os
import subprocess
import sys

from django.conf import settings
from django.contrib.auth.models import User
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from apps.blog.models import BlogComment, BlogPost
from apps.contact.models import ContactMessage
from apps.projects.models import Project

from .models import RequestCount
from .templatetags.clean_html import clean_html


class HeaderTests(TestCase):
    def test_public_pages_have_a_strict_policy(self):
        response = self.client.get('/')
        policy = response['Content-Security-Policy']
        self.assertNotIn('unsafe', policy)
        self.assertIn("frame-ancestors 'none'", policy)
        nonce = policy.split("'nonce-")[1].split("'")[0]
        self.assertContains(response, f'<script nonce="{nonce}">')
        self.assertIn('camera=()', response['Permissions-Policy'])
        self.assertEqual(response['X-Content-Type-Options'], 'nosniff')

    def test_error_pages(self):
        self.assertContains(self.client.get('/missing/'), 'Page not found', status_code=404)
        self.client.raise_request_exception = False
        with self.settings(ROOT_URLCONF='apps.security.tests_broken_urls'):
            response = self.client.get('/')
        self.assertContains(response, 'Something went wrong', status_code=500)
        self.assertNotContains(response, 'secret detail', status_code=500)


class AccessTests(TestCase):
    def test_messages_and_user_pages_are_not_public(self):
        self.client.force_login(User.objects.create_user('visitor'))
        for path in ('/contact/messages/', '/user/contributors/', '/user/profile/visitor/'):
            self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)

    def test_posting_without_a_csrf_token_is_refused(self):
        client = self.client_class(enforce_csrf_checks=True)
        for path in ('/contact/', '/chat/', '/chat/clear/', reverse('admin:login')):
            self.assertEqual(client.post(path, {}).status_code, 403)


class LoginTests(TestCase):
    def test_password_guessing_is_stopped(self):
        User.objects.create_superuser('boss', password='correct horse battery')
        url = reverse('admin:login')

        def login(password, address='1.1.1.1'):
            return self.client.post(url, {'username': 'boss', 'password': password}, HTTP_X_FORWARDED_FOR=address)

        with self.assertLogs('portfolio.security', 'WARNING') as logs:
            statuses = [login('wrong').status_code for _ in range(11)]
        self.assertEqual(statuses, [200] * 10 + [429])
        self.assertNotIn('wrong', str(logs.output))
        self.assertEqual(login('correct horse battery').status_code, 429)
        # Someone else is not locked out.
        self.assertEqual(login('correct horse battery', '2.2.2.2').status_code, 302)
        self.assertNotIn('1.1.1.1', str(list(RequestCount.objects.values())))


class FormTests(TestCase):
    def test_contact_form_is_limited(self):
        data = {'name': 'a', 'email': 'a@example.com', 'subject': 's', 'message': 'm'}
        for _ in range(7):
            response = self.client.post('/contact/', data)
        self.assertContains(response, 'sent several messages')
        self.assertEqual(ContactMessage.objects.count(), 5)

    def test_comments_are_limited_and_escaped(self):
        post = BlogPost.objects.create(
            title='t', slug='t', author=User.objects.create_user('a'), content='c', status='published',
        )
        data = {'author': '<b>x</b>', 'email': 'a@example.com', 'content': '<script>alert(1)</script>'}
        for _ in range(7):
            response = self.client.post('/blog/post/t/', data)
        self.assertContains(response, 'posted several comments')
        self.assertEqual(BlogComment.objects.count(), 5)
        BlogComment.objects.update(is_approved=True)
        self.assertNotContains(self.client.get('/blog/post/t/'), '<script>alert(1)')
        self.assertContains(self.client.post('/blog/post/t/', {**data, 'content': 'x' * 2001}), 'at most 2000')

    def test_project_html_is_cleaned(self):
        Project.objects.create(
            title='t', slug='t', author=User.objects.create_user('a'), short_description='s', thumbnail='x.jpg',
            technologies='', start_date=datetime.date(2026, 1, 1),
            description='<h2>Kept</h2><img src=x onerror=alert(1)><script>alert(2)</script>',
        )
        response = self.client.get('/projects/project/t/')
        self.assertContains(response, '<h2>Kept</h2>')
        self.assertNotContains(response, 'onerror')
        self.assertNotContains(response, 'alert(2)')
        self.assertNotIn('javascript:', clean_html('<a href="javascript:alert(1)">x</a>'))


class SettingsTests(SimpleTestCase):
    def test_settings_can_be_printed_before_django_is_ready(self):
        """Vercel does this during the build, and stops the deploy if it fails."""
        result = subprocess.run(
            [sys.executable, '-c',
             'import json; from django.conf import settings as s; '
             'print(len(json.dumps({k: getattr(s, k) for k in dir(s) if k.isupper()}, default=str)))'],
            cwd=settings.BASE_DIR, capture_output=True, text=True,
            env={**os.environ, 'DJANGO_SETTINGS_MODULE': 'portfolio_api.settings', 'VERCEL': '1',
                 'DJANGO_SECRET_KEY': 'k' * 60, 'DATABASE_URL': 'postgresql://localhost/x'},
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def load(self, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ('DJANGO_ENV', 'DJANGO_SETTINGS_MODULE', 'VERCEL')}
        return subprocess.run(
            [sys.executable, '-c', 'from portfolio_api import settings as s; print("DEBUG", s.DEBUG)'],
            cwd=settings.BASE_DIR, capture_output=True, text=True,
            env={**clean, 'DATABASE_URL': 'postgresql://localhost/x', **env},
        )

    def test_vercel_never_runs_in_debug_mode(self):
        result = self.load(VERCEL='1', DJANGO_SECRET_KEY='k' * 60)
        self.assertIn('DEBUG False', result.stdout, result.stderr)

    def test_production_refuses_the_public_secret_key(self):
        result = self.load(VERCEL='1', DJANGO_SECRET_KEY='django-insecure-x')
        self.assertIn('ImproperlyConfigured', result.stderr)
