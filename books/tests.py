import base64, json, tempfile
from types import SimpleNamespace
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from .models import Book, Thread, Comment

User = get_user_model()

@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ThreadTests(TestCase):
    def setUp(self):
        self.a = User.objects.create_user('a', password='pw')
        self.b = User.objects.create_user('b', password='pw')
        self.book = Book.objects.create(user=self.a, title='데미안', author='헤세', description='d', rating=4.5)
        self.t = Thread.objects.create(book=self.book, user=self.a, title='t', content='c', reading_date='2026-11-05')

    def test_create_requires_login(self):
        r = self.client.get(f'/books/{self.book.pk}/threads/create/')
        self.assertEqual(r.status_code, 302); self.assertIn('/accounts/login/', r.url)

    def test_create_with_cover(self):
        self.client.login(username='a', password='pw')
        with patch('books.utils.get_openai_client') as get_client, \
                patch('books.utils.generate_image', return_value=(b'img', 'png')) as gen_image:
            client = get_client.return_value
            client.chat.completions.create.return_value = SimpleNamespace(choices=[SimpleNamespace(
                message=SimpleNamespace(content=json.dumps({'keywords': list('abcdef')})))])
            r = self.client.post(f'/books/{self.book.pk}/threads/create/', {'title': 'n', 'content': 'x', 'reading_date': '2026-11-01'})
        t = Thread.objects.latest('pk')
        self.assertRedirects(r, f'/books/threads/{t.pk}/', fetch_redirect_response=False)
        self.assertTrue(t.cover_image.name.startswith('thread_covers/'))
        self.assertEqual(t.mood_keywords, list('abcde'))
        self.assertIn('a, b, c, d, e', gen_image.call_args.args[0])
        self.assertEqual(client.chat.completions.create.call_args.kwargs['model'], 'gpt-5-nano')

    def test_create_survives_ai_failure(self):
        self.client.login(username='a', password='pw')
        with patch('books.views.generate_cover', side_effect=RuntimeError('no key')):
            r = self.client.post(f'/books/{self.book.pk}/threads/create/', {'title': 'n', 'content': 'x', 'reading_date': '2026-11-01'})
        self.assertEqual(r.status_code, 302); self.assertEqual(Thread.objects.count(), 2)

    def test_create_invalid(self):
        self.client.login(username='a', password='pw')
        r = self.client.post(f'/books/{self.book.pk}/threads/create/', {'title': ''})
        self.assertEqual(r.status_code, 200); self.assertEqual(Thread.objects.count(), 1)

    def test_detail_renders(self):
        Comment.objects.create(thread=self.t, user=self.b, content='hi')
        r = self.client.get(f'/books/threads/{self.t.pk}/')
        self.assertContains(r, 'hi'); self.assertNotContains(r, '수정</a>')
        self.client.login(username='a', password='pw')
        self.assertContains(self.client.get(f'/books/threads/{self.t.pk}/'), '수정</a>')

    def test_update_only_author(self):
        self.client.login(username='b', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/update/', {'title': 'hack', 'content': 'x', 'reading_date': '2026-11-01'})
        self.t.refresh_from_db(); self.assertEqual(self.t.title, 't')
        self.client.login(username='a', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/update/', {'title': 'new', 'content': 'x', 'reading_date': '2026-11-01'})
        self.t.refresh_from_db(); self.assertEqual(self.t.title, 'new')

    def test_delete(self):
        self.assertEqual(self.client.get(f'/books/threads/{self.t.pk}/delete/').status_code, 302)  # 비로그인 -> login
        self.client.login(username='b', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/delete/'); self.assertTrue(Thread.objects.exists())
        self.client.login(username='a', password='pw')
        self.assertEqual(self.client.get(f'/books/threads/{self.t.pk}/delete/').status_code, 405)
        r = self.client.post(f'/books/threads/{self.t.pk}/delete/')
        self.assertRedirects(r, reverse('books:detail', args=[self.book.pk]), fetch_redirect_response=False)
        self.assertFalse(Thread.objects.exists())

    def test_like_toggle(self):
        self.client.login(username='b', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/like/'); self.assertEqual(self.t.like_users.count(), 1)
        self.client.post(f'/books/threads/{self.t.pk}/like/'); self.assertEqual(self.t.like_users.count(), 0)

    def test_comments(self):
        self.client.login(username='b', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/comments/', {'content': 'hi'})
        c = Comment.objects.get()
        self.client.login(username='a', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/comments/{c.pk}/delete/'); self.assertTrue(Comment.objects.exists())
        self.client.login(username='b', password='pw')
        self.client.post(f'/books/threads/{self.t.pk}/comments/{c.pk}/delete/'); self.assertFalse(Comment.objects.exists())

    def test_profile_shelf_links_thread(self):
        r = self.client.get(reverse('accounts:profile', args=['a']))
        self.assertContains(r, f'href="{self.t.get_absolute_url()}"')

    def test_book_detail_lists_thread(self):
        r = self.client.get(reverse('books:detail', args=[self.book.pk]))
        self.assertContains(r, f'href="{self.t.get_absolute_url()}"')

    def test_index_shows_latest_cover(self):
        self.t.cover_image = 'thread_covers/t.png'
        self.t.save()
        r = self.client.get(reverse('books:index'))
        self.assertContains(r, '/media/thread_covers/t.png')
        self.assertContains(r, '행성 1개')


    def test_book_detail_shows_latest_cover(self):
        url = reverse('books:detail', args=[self.book.pk])
        self.assertContains(self.client.get(url), '첫 쓰레드를 쓰면 표지가 생겨요')
        self.t.cover_image = 'thread_covers/t.png'
        self.t.save()
        self.assertContains(self.client.get(url), '/media/thread_covers/t.png')

class GenerateImageTests(TestCase):
    def test_parses_inline_image(self):
        from io import BytesIO
        from .utils import generate_image
        body = {'candidates': [{'content': {'parts': [
            {'text': 'here'},
            {'inlineData': {'mimeType': 'image/jpeg', 'data': base64.b64encode(b'jpg').decode()}},
        ]}}]}
        with patch('books.utils.urllib.request.urlopen', return_value=BytesIO(json.dumps(body).encode())) as op:
            self.assertEqual(generate_image('p'), (b'jpg', 'jpeg'))
        req = op.call_args.args[0]
        self.assertIn('gemini-3.1-flash-lite-image:generateContent', req.full_url)
        self.assertNotIn('key=', req.full_url)


class WikipediaTests(TestCase):
    def test_retries_once_on_429(self):
        import urllib.error
        from io import BytesIO
        from .utils import _get_json, WIKI_HEADERS
        busy = urllib.error.HTTPError('u', 429, 'Too Many Requests', {'Retry-After': '0'}, None)
        with patch('books.utils.urllib.request.urlopen', side_effect=[busy, BytesIO(b'{"ok": 1}')]) as op, \
                patch('books.utils.time.sleep') as sleep:
            self.assertEqual(_get_json('https://ko.wikipedia.org/w/api.php'), {'ok': 1})
        self.assertEqual(op.call_count, 2)
        sleep.assert_called_once()
        self.assertIn('https://', WIKI_HEADERS['User-Agent'])

    def test_gives_up_after_retry(self):
        import urllib.error
        from .utils import _get_json
        busy = urllib.error.HTTPError('u', 429, 'Too Many Requests', {}, None)
        with patch('books.utils.urllib.request.urlopen', side_effect=[busy, busy]), patch('books.utils.time.sleep'):
            with self.assertRaises(urllib.error.HTTPError):
                _get_json('https://ko.wikipedia.org/w/api.php')

    def test_works_failure_logs_one_line(self):
        import urllib.error
        from .utils import search_wikipedia
        search = {'query': {'search': [{'title': '앙투안 드 생텍쥐페리'}]}}
        busy = urllib.error.HTTPError('u', 429, 'Too Many Requests', {}, None)
        with patch('books.utils._get_json', side_effect=[search, {'extract': 's'}, busy]), \
                self.assertLogs('books.utils', level='WARNING') as logs:
            result = search_wikipedia('생텍쥐페리')
        self.assertEqual(result['works'], [])
        self.assertEqual(result['summary'], 's')
        self.assertIsNone(logs.records[0].exc_info)
