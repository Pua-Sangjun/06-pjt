from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from books.models import Category

User = get_user_model()

SIGNUP_DATA = {
    'username': 'reader',
    'email': 'reader@example.com',
    'last_name': '김',
    'first_name': '독서',
    'gender': 'F',
    'age': 25,
    'weekly_reading_time': 5,
    'annual_reading_count': 30,
    'password1': 'moodshelf!2026',
    'password2': 'moodshelf!2026',
}


class AccountsViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('jinyoung', password='pw-strong-123')
        self.other = User.objects.create_user('hyunji', password='pw-strong-123')

    def test_signup_logs_in(self):
        res = self.client.post(reverse('accounts:signup'), SIGNUP_DATA)
        self.assertRedirects(res, reverse('books:index'), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session['_auth_user_id']),
                         User.objects.get(username='reader').pk)

    def test_signup_requires_profile_fields(self):
        data = {**SIGNUP_DATA, 'age': ''}
        res = self.client.post(reverse('accounts:signup'), data)
        self.assertEqual(res.status_code, 200)
        self.assertFalse(User.objects.filter(username='reader').exists())

    def test_login_and_logout_post_only(self):
        res = self.client.post(reverse('accounts:login'),
                               {'username': 'jinyoung', 'password': 'pw-strong-123'})
        self.assertRedirects(res, reverse('books:index'), fetch_redirect_response=False)
        self.assertEqual(self.client.get(reverse('accounts:logout')).status_code, 405)
        self.client.post(reverse('accounts:logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_failure_shows_error(self):
        res = self.client.post(reverse('accounts:login'),
                               {'username': 'jinyoung', 'password': 'wrong'})
        self.assertContains(res, '올바르지 않아요')

    def test_profile_owner_vs_other(self):
        self.client.force_login(self.user)
        mine = self.client.get(reverse('accounts:profile', args=['jinyoung']))
        self.assertContains(mine, '회원정보 수정')
        theirs = self.client.get(reverse('accounts:profile', args=['hyunji']))
        self.assertContains(theirs, '팔로우')
        self.assertNotContains(theirs, '회원정보 수정')

    def test_follow_toggle(self):
        self.client.force_login(self.user)
        url = reverse('accounts:follow', args=[self.other.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertIn(self.user, self.other.followers.all())
        self.client.post(url)
        self.assertNotIn(self.user, self.other.followers.all())

    def test_cannot_follow_self(self):
        self.client.force_login(self.user)
        self.client.post(reverse('accounts:follow', args=[self.user.pk]))
        self.assertEqual(self.user.followings.count(), 0)

    def test_update(self):
        self.client.force_login(self.user)
        data = {k: v for k, v in SIGNUP_DATA.items()
                if k not in ('username', 'password1', 'password2')}
        res = self.client.post(reverse('accounts:update'), data)
        self.assertRedirects(res, reverse('books:index'), fetch_redirect_response=False)
        self.user.refresh_from_db()
        self.assertEqual(self.user.annual_reading_count, 30)

    def test_delete_post_only(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('accounts:delete')).status_code, 405)
        self.client.post(reverse('accounts:delete'))
        self.assertFalse(User.objects.filter(username='jinyoung').exists())

    def test_change_password_keeps_session(self):
        self.client.force_login(self.user)
        res = self.client.post(reverse('accounts:change_password'), {
            'old_password': 'pw-strong-123',
            'new_password1': 'new-pw-strong-456',
            'new_password2': 'new-pw-strong-456',
        })
        self.assertRedirects(res, reverse('books:index'), fetch_redirect_response=False)
        res = self.client.get(reverse('accounts:update'))
        self.assertEqual(res.status_code, 200)  # 로그아웃되지 않음

    def test_login_required_pages_redirect(self):
        res = self.client.get(reverse('accounts:update'))
        self.assertEqual(res.status_code, 302)
        self.assertIn(reverse('accounts:login'), res['Location'])

    def test_pages_render(self):
        for name in ('accounts:login', 'accounts:signup'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)
        self.client.force_login(self.user)
        for name in ('accounts:update', 'accounts:change_password'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)


class PreferredCategoryTests(TestCase):
    """F628: 회원과 카테고리 M:N (가입/수정 시 다중 선택, 프로필에 출력)"""

    def setUp(self):
        self.novel = Category.objects.get(name='소설/시/희곡')
        self.science = Category.objects.get(name='과학')

    def test_signup_with_categories(self):
        data = {**SIGNUP_DATA, 'categories': [self.novel.pk, self.science.pk]}
        self.client.post(reverse('accounts:signup'), data)
        user = User.objects.get(username='reader')
        self.assertEqual(set(user.categories.all()), {self.novel, self.science})

    def test_categories_optional(self):
        self.client.post(reverse('accounts:signup'), SIGNUP_DATA)
        self.assertEqual(User.objects.get(username='reader').categories.count(), 0)

    def test_update_categories_and_profile(self):
        user = User.objects.create_user('jinyoung', password='pw-strong-123')
        user.categories.add(self.novel)
        self.client.force_login(user)
        form_page = self.client.get(reverse('accounts:update')).content.decode()
        self.assertIn('type="checkbox"', form_page)
        data = {k: v for k, v in SIGNUP_DATA.items() if k not in ('username', 'password1', 'password2')}
        self.client.post(reverse('accounts:update'), {**data, 'categories': [self.science.pk]})
        self.assertEqual(list(user.categories.all()), [self.science])
        profile = self.client.get(reverse('accounts:profile', args=['jinyoung'])).content.decode()
        self.assertIn('과학', profile)
        self.assertNotIn('소설/시/희곡', profile)
