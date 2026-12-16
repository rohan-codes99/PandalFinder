from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Pandal, UserProfile


class PandalFinderTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username='tester',
            email='tester@example.com',
            password='Strong-Test-Password-8472!',
        )
        cls.ganpati = Pandal.objects.create(
            name='Chinchpokli Chintamani',
            name_marathi='चिंचपोकळी चिंतामणी',
            festival_category=Pandal.Category.GANPATI,
            city='Mumbai',
            area='Chinchpokli',
            address='Dattaram Lad Marg, Mumbai',
        )
        cls.durga = Pandal.objects.create(
            name='Durga Devi Utsav',
            festival_category=Pandal.Category.DURGA_DEVI,
            city='Thane',
            area='West',
            address='Thane, Maharashtra',
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)

    def test_about_page_loads(self):
        response = self.client.get(reverse('about'))
        self.assertEqual(response.status_code, 200)

    def test_login_and_signup_pages_load(self):
        self.assertEqual(self.client.get(reverse('login')).status_code, 200)
        self.assertEqual(self.client.get(reverse('signup')).status_code, 200)

    def test_pandal_list_requires_login(self):
        response = self.client.get(reverse('pandal_list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)
        self.assertIn('next=', response.url)

    def test_pandal_detail_requires_login(self):
        response = self.client.get(reverse('pandal_detail', args=[self.ganpati.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('login'), response.url)

    def test_search_finds_matching_pandal(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('pandal_list'), {'q': 'Chintamani'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['pandals']), [self.ganpati])

    def test_city_area_and_category_filters_can_be_combined(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('pandal_list'), {
            'city': 'Mumbai',
            'area': 'Chinchpokli',
            'category': Pandal.Category.GANPATI,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['pandals']), [self.ganpati])

    def test_category_filter_returns_only_that_category(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('pandal_list'), {
            'category': Pandal.Category.DURGA_DEVI,
        })
        self.assertEqual(list(response.context['pandals']), [self.durga])

    def test_pandal_detail_shows_requested_record(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('pandal_detail', args=[self.ganpati.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['pandal'], self.ganpati)
        self.assertContains(response, self.ganpati.name)

    def test_favorite_can_be_saved_and_removed(self):
        self.client.force_login(self.user)
        url = reverse('toggle_favorite', args=[self.ganpati.pk])

        save_response = self.client.post(url)
        self.assertEqual(save_response.status_code, 302)
        self.assertTrue(self.ganpati.favorites.filter(pk=self.user.pk).exists())

        remove_response = self.client.post(url)
        self.assertEqual(remove_response.status_code, 302)
        self.assertFalse(self.ganpati.favorites.filter(pk=self.user.pk).exists())

    def test_favorite_toggle_rejects_get_requests(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('toggle_favorite', args=[self.ganpati.pk]))
        self.assertEqual(response.status_code, 405)

    def test_valid_signup_creates_account_and_logs_user_in(self):
        response = self.client.post(reverse('signup'), {
            'username': 'newfestivalfan',
            'email': 'newfan@example.com',
            'password1': 'A-Different-Strong-Password-912!',
            'password2': 'A-Different-Strong-Password-912!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newfestivalfan').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_signup_rejects_duplicate_email(self):
        response = self.client.post(reverse('signup'), {
            'username': 'anotherfan',
            'email': 'TESTER@EXAMPLE.COM',
            'password1': 'A-Different-Strong-Password-912!',
            'password2': 'A-Different-Strong-Password-912!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anotherfan').exists())

    def test_valid_login_redirects_to_pandals(self):
        response = self.client.post(reverse('login'), {
            'username': 'tester',
            'password': 'Strong-Test-Password-8472!',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('pandal_list'))

    def test_invalid_login_shows_error(self):
        response = self.client.post(reverse('login'), {
            'username': 'tester',
            'password': 'incorrect-password',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'That username and password do not match.')

    def test_dashboard_creates_profile_for_logged_in_user(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())

    def test_logout_post_logs_user_out(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('logout'))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)
