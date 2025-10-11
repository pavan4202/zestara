from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Feedback

User = get_user_model()

class UserModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='password123',
            nickname='test',
            email='test@example.com',
            gender='M',
            subscribe=True
        )

    def test_user_creation(self):
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.user.username, 'testuser')
        self.assertTrue(self.user.check_password('password123'))
        self.assertEqual(self.user.nickname, 'test')
        self.assertEqual(self.user.email, 'test@example.com')
        self.assertEqual(self.user.gender, 'M')
        self.assertTrue(self.user.subscribe)

    def test_user_str(self):
        self.assertEqual(str(self.user), 'testuser')

class FeedbackModelTest(TestCase):

    def setUp(self):
        self.feedback = Feedback.objects.create(
            contact='test@example.com',
            content='This is a test feedback.'
        )

    def test_feedback_creation(self):
        self.assertEqual(Feedback.objects.count(), 1)
        self.assertEqual(self.feedback.contact, 'test@example.com')
        self.assertEqual(self.feedback.content, 'This is a test feedback.')
        self.assertIsNotNone(self.feedback.timestamp)

    def test_feedback_str(self):
        self.assertEqual(str(self.feedback), 'This is a test feedback.')