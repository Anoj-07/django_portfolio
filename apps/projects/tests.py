from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from apps.blog.models import BlogPost

from .models import Project


class WithoutPhotosTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_superuser('boss')
        self.client.force_login(self.user)

    def test_project_can_be_added_in_the_admin_without_a_picture(self):
        url = reverse('admin:projects_project_add')
        self.assertNotContains(self.client.get(url), 'type="file"')
        self.client.post(url, {
            'title': 'Shop', 'slug': 'shop', 'author': self.user.pk, 'short_description': 's', 'description': 'd',
            'technologies': 'Django', 'status': 'completed', 'start_date': '2026-01-01',
        })
        self.assertEqual(Project.objects.get().title, 'Shop')

    def test_no_page_shows_a_photo(self):
        Project.objects.create(
            title='Shop', slug='shop', author=self.user, short_description='s', description='d',
            thumbnail='projects/a.jpg', featured_image='projects/b.jpg', start_date='2026-01-01',
        ).images.create(image='projects/c.jpg')
        BlogPost.objects.create(
            title='Post', slug='post', author=self.user, content='c', status='published', featured_image='blog/d.jpg',
        )
        for url in ('/', '/projects/', '/blog/', '/projects/project/shop/', '/blog/post/post/'):
            with self.subTest(url=url):
                self.assertNotContains(self.client.get(url), '<img')
