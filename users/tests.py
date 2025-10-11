from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Feedback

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