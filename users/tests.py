from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from .models import Feedback
from .views import (
    login, signup, logout, change_password, ProfileView, SubscribeView,
    CollectListView, LikeListView, FeedbackView
)

User = get_user_model()


class UserModelTest(TestCase):
    """Test suite for the User model."""

    def setUp(self):
        """Set up a new user for testing."""
        self.user = User.objects.create_user(
            username='testuser',
            password='password123',
            nickname='test',
            email='test@example.com',
            gender='M',
            subscribe=True
        )

    def test_user_creation(self):
        """Test that a user can be created with the correct attributes."""
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.user.username, 'testuser')
        self.assertTrue(self.user.check_password('password123'))
        self.assertEqual(self.user.nickname, 'test')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.gender, 'M')
        self.assertTrue(self.user.subscribe)

    def test_user_str(self):
        """Test the string representation of the User model."""
        self.assertEqual(str(self.user), 'testuser')


class FeedbackModelTest(TestCase):
    """Test suite for the Feedback model."""

    def setUp(self):
        """Set up a new feedback instance for testing."""
        self.feedback = Feedback.objects.create(
            contact='test@example.com',
            content='This is a test feedback.'
        )

    def test_feedback_creation(self):
        """Test that a feedback instance can be created with the correct attributes."""
        self.assertEqual(Feedback.objects.count(), 1)
        self.assertEqual(self.feedback.contact, 'test@example.com')
        self.assertEqual(self.feedback.content, 'This is a test feedback.')
        self.assertIsNotNone(self.feedback.timestamp)

    def test_feedback_str(self):
        """Test the string representation of the Feedback model."""
        self.assertEqual(str(self.feedback), 'This is a test feedback.')


class UserViewsTest(TestCase):
    """Test suite for the views in the users app."""

    def setUp(self):
        """Set up a request factory and a user for testing."""
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username='testuser', password='password')

    def test_login_view(self):
        """Test the login view."""
        request = self.factory.get(reverse('users:login'))
        response = login(request)
        self.assertEqual(response.status_code, 200)

    def test_signup_view(self):
        """Test the signup view."""
        request = self.factory.get(reverse('users:signup'))
        response = signup(request)
        self.assertEqual(response.status_code, 200)

    def test_logout_view(self):
        """Test the logout view."""
        request = self.factory.get(reverse('users:logout'))
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()
        request.user = self.user
        response = logout(request)
        self.assertEqual(response.status_code, 302)  # Redirects to home


class UserProfileViewsTest(TestCase):
    """Test suite for the profile-related views in the users app."""

    def setUp(self):
        """Set up a request factory and a user for testing."""
        self.factory = RequestFactory()
        self.user = User.objects.create_user(username='testuser', password='password')

    def test_change_password_view(self):
        """Test the change_password view."""
        request = self.factory.get(reverse('users:change_password'))
        request.user = self.user
        response = change_password(request)
        self.assertEqual(response.status_code, 200)

    def test_profile_view(self):
        """Test the ProfileView."""
        request = self.factory.get(reverse('users:profile', kwargs={'pk': self.user.pk}))
        request.user = self.user
        response = ProfileView.as_view()(request, pk=self.user.pk)
        self.assertEqual(response.status_code, 200)

    def test_subscribe_view(self):
        """Test the SubscribeView."""
        request = self.factory.get(reverse('users:subscribe', kwargs={'pk': self.user.pk}))
        request.user = self.user
        response = SubscribeView.as_view()(request, pk=self.user.pk)
        self.assertEqual(response.status_code, 200)

    def test_collect_list_view(self):
        """Test the CollectListView."""
        request = self.factory.get(reverse('users:collect_videos', kwargs={'pk': self.user.pk}))
        request.user = self.user
        response = CollectListView.as_view()(request, pk=self.user.pk)
        self.assertEqual(response.status_code, 200)

    def test_like_list_view(self):
        """Test the LikeListView."""
        request = self.factory.get(reverse('users:like_videos', kwargs={'pk': self.user.pk}))
        request.user = self.user
        response = LikeListView.as_view()(request, pk=self.user.pk)
        self.assertEqual(response.status_code, 200)

    def test_feedback_view(self):
        """Test the FeedbackView."""
        request = self.factory.get(reverse('users:feedback'))
        request.user = self.user
        response = FeedbackView.as_view()(request)
        self.assertEqual(response.status_code, 200)