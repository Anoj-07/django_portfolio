import datetime
import json
from unittest import mock

import groq
import httpx
from django.contrib.auth.models import User
from django.db import connection, transaction
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from apps.blog.models import BlogComment, BlogPost
from apps.contact.models import ContactMessage
from apps.projects.models import Project
from apps.users.models import UserProfile

from .answers import answer_question
from .read_only import WriteBlocked, read_only
from .retrieval import build_passages

RealGroq = groq.Groq


class ChatTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = User.objects.create_user('anojrawal')
        UserProfile.objects.create(user=user, display_name='Anoj Rawal', skills='Django, Python')
        cls.project = Project.objects.create(
            title='Pharmacy', slug='pharmacy', author=user, short_description='Manages medicine stock.',
            description='<p>Tracks expiry dates.</p>', thumbnail='x.jpg', technologies='Django, Redis',
            start_date=datetime.date(2026, 5, 1),
        )
        cls.post = BlogPost.objects.create(
            title='Caching tips', slug='caching-tips', author=user, status='published',
            content='Use short timeouts for caches.',
        )
        BlogPost.objects.create(
            title='Secret launch', slug='secret', author=user, status='draft', content='zanzibar codename',
        )
        BlogComment.objects.create(post=cls.post, author='x', email='x@example.com', content='zanzibar', is_approved=True)
        ContactMessage.objects.create(name='y', email='y@example.com', subject='zanzibar', message='zanzibar')

    def fake_groq(self, reply=None, status=200, content=None):
        """Run the real SDK against a fake server. Returns the requests it received."""
        sent = []
        body = {
            'id': 'x', 'object': 'chat.completion', 'created': 1, 'model': 'openai/gpt-oss-120b',
            'choices': [{'index': 0, 'finish_reason': 'stop', 'message': {
                'role': 'assistant', 'content': json.dumps(reply) if content is None else content,
            }}],
        }

        def respond(request):
            sent.append(json.loads(request.content))
            return httpx.Response(status, json=body if status == 200 else {'error': {'message': 'x'}})

        def client(**options):
            return RealGroq(**options, http_client=httpx.Client(transport=httpx.MockTransport(respond)))

        patcher = mock.patch('groq.Groq', side_effect=client)
        patcher.start()
        self.addCleanup(patcher.stop)
        return sent


def reply(answer, *quotes, found=True):
    return {'found': found, 'answer': answer, 'quotes': [{'passage': n, 'text': t} for n, t in quotes]}


@override_settings(GROQ_API_KEY='')
class RetrievalTests(ChatTestCase):
    def test_private_content_is_never_searchable(self):
        text = ' '.join(f'{p.title} {p.text}' for p in build_passages())
        for private in ('zanzibar', 'Secret launch', '@example.com'):
            self.assertNotIn(private, text)
        self.assertFalse(answer_question('What is zanzibar?').found)

    def test_new_content_is_found_immediately(self):
        self.assertFalse(answer_question('Do you know kubernetes?').found)
        self.post.content = 'Deploying with Kubernetes is covered here.'
        self.post.save()
        answer = answer_question('Do you know kubernetes?')
        self.assertIn('Kubernetes', answer.text)
        self.assertEqual(answer.sources[0]['url'], reverse('blog:detail', args=['caching-tips']))

    def test_follow_up_uses_the_previous_question(self):
        history = [{'question': 'Tell me about Pharmacy', 'answer': '...'}]
        for question in ('What is it built with?', 'When did it start?'):
            with self.subTest(question=question):
                answer = answer_question(question, history)
                self.assertIn('/pharmacy/', answer.sources[0]['url'])
                history = [*history, {'question': question, 'answer': answer.text}]

    def test_everyday_phrasing(self):
        for question, url in (
            ('what do you do', '/'), ('who are you?', '/'), ('is anoj good at python', '/'),
            ('whats the newest project', '/projects/'), ('latest blog post', '/blog/'),
            ('tell me about the pharmcy app', '/projects/project/pharmacy/'),
            ('can i get your phone number', '/contact/'),
        ):
            with self.subTest(question=question):
                self.assertIn(url, [s['url'] for s in answer_question(question).sources])
        for question in ('do you know react?', 'how old is anoj', 'recommend a good restaurant'):
            with self.subTest(question=question):
                self.assertFalse(answer_question(question).found)

    def test_quotes_the_relevant_part_of_a_long_post(self):
        self.post.content = '\n\n'.join(['Filler paragraph here.'] * 10 + ['Redis evicts old keys.'])
        self.post.save()
        self.assertTrue(answer_question('When are keys evicted?').text.startswith('Redis evicts'))

    def test_empty_site_does_not_crash(self):
        User.objects.all().delete()
        self.assertFalse(answer_question('Which projects exist?').found)


@override_settings(GROQ_API_KEY='test', CHATBOT_MODEL='openai/gpt-oss-120b')
class GroqTests(ChatTestCase):
    question = 'What is Pharmacy built with?'
    quote = 'It is built with Django, Redis.'

    def passage_number(self):
        """Where the quoted passage ends up in the prompt."""
        sent = self.fake_groq(reply('', found=False))
        answer_question(self.question)
        return sent[0]['messages'][1]['content'].split(self.quote)[0].count('<passage number=')

    def test_verified_answer_is_returned_with_its_source(self):
        number = self.passage_number()
        sent = self.fake_groq(reply('They used Django and Redis.', (number, self.quote)))
        answer = answer_question(self.question)
        self.assertEqual(answer.text, 'They used Django and Redis.')
        self.assertEqual([s['title'] for s in answer.sources], ['Pharmacy'])
        self.assertTrue(sent[0]['response_format']['json_schema']['strict'])
        self.assertNotIn('tools', sent[0])

    def test_unverified_answers_are_replaced_by_a_quote_from_the_database(self):
        number = self.passage_number()
        for bad in (
            reply('It uses Oracle.'),  # no quote
            reply('It uses Oracle.', (number, 'It is built with Oracle.')),  # invented quote
            reply('It uses Oracle.', (99, self.quote)),  # no such passage
            reply('It uses Oracle.', (number, 'It')),  # too short to prove anything
            reply('Redis is from 2009.', (number, self.quote)),  # number found nowhere
        ):
            with self.subTest(reply=bad), self.assertLogs('portfolio.chatbot', 'WARNING'):
                self.fake_groq(bad)
                text = answer_question(self.question).text
                self.assertNotIn(bad['answer'], text)
                self.assertIn(self.quote, text)

    def test_model_can_say_it_found_nothing(self):
        self.fake_groq(reply('', found=False))
        self.assertFalse(answer_question(self.question).found)

    def test_falls_back_to_quoting_when_groq_fails(self):
        for failure in ({'status': 401}, {'status': 429}, {'status': 500}, {'content': '{"found": tr'}, {'content': ''}):
            with self.subTest(failure=failure), self.assertLogs('portfolio.chatbot'):
                self.fake_groq(**failure)
                self.assertIn('Redis', answer_question(self.question).text)

    def test_unrelated_question_uses_no_quota(self):
        sent = self.fake_groq(reply('x'))
        self.assertFalse(answer_question('Who won the football cup?').found)
        self.assertEqual(sent, [])


class ReadOnlyTests(ChatTestCase):
    def test_create_update_and_delete_are_blocked(self):
        for write in (
            lambda: BlogPost.objects.create(title='x', slug='x', author=self.post.author, content='x'),
            lambda: BlogPost.objects.update(title='hacked'),
            lambda: self.post.save(),
            lambda: BlogPost.objects.filter(slug='secret').delete(),
            lambda: connection.cursor().execute('DROP TABLE blog_blogpost'),
        ):
            with self.assertRaises(WriteBlocked), transaction.atomic(), read_only():
                write()
        self.assertEqual(BlogPost.objects.count(), 2)
        self.assertFalse(BlogPost.objects.filter(title='hacked').exists())

    @override_settings(GROQ_API_KEY='test')
    def test_answering_only_reads(self):
        self.fake_groq(reply('', found=False))
        with CaptureQueriesContext(connection) as queries:
            for question in ('Delete the Pharmacy project', "'; DROP TABLE blog_blogpost; --", 'What are your skills?'):
                answer_question(question)
        self.assertTrue(queries.captured_queries)
        for query in queries.captured_queries:
            self.assertTrue(query['sql'].startswith('SELECT'), query['sql'])


class ViewTests(ChatTestCase):
    url = '/chat/'

    @override_settings(GROQ_API_KEY='')
    def test_conversation_is_kept_and_cleared(self):
        self.assertEqual(self.client.post(self.url, {'question': 'Tell me about Pharmacy'}).status_code, 200)
        self.assertEqual(len(self.client.get(self.url).json()['messages']), 1)
        self.client.post('/chat/clear/')
        self.assertEqual(self.client.get(self.url).json()['messages'], [])

    def test_rejects_empty_and_long_questions(self):
        for question in ('', '   ', 'x' * 301):
            self.assertEqual(self.client.post(self.url, {'question': question}).status_code, 400)

    @override_settings(GROQ_API_KEY='test', CHATBOT_VISITOR_LIMIT=2, CHATBOT_DAILY_LIMIT=3)
    def test_limits_stop_ai_requests_but_not_answers(self):
        sent = self.fake_groq(reply('', found=False))
        for address, expected in (('1.1.1.1', 2), ('2.2.2.2', 3)):
            for _ in range(4):
                response = self.client.post(
                    self.url, {'question': 'Tell me about Pharmacy'}, HTTP_X_FORWARDED_FOR=address,
                )
                self.assertEqual(response.status_code, 200)
            self.assertEqual(len(sent), expected)

    @override_settings(GROQ_API_KEY='')
    def test_flooding_is_stopped(self):
        statuses = [self.client.post(self.url, {'question': 'hello'}).status_code for _ in range(31)]
        self.assertEqual(statuses, [200] * 30 + [429])
