from django.test import TestCase
from django.contrib.auth import get_user_model
from video.models import Video, Classification
from .models import Comment

User = get_user_model()


class CommentModelTest(TestCase):
    """Test suite for the Comment model."""

    def setUp(self):
        """Set up a new user, classification, video, and comment for testing."""
        self.user = User.objects.create_user(username='testuser', password='password')
        self.classification = Classification.objects.create(title='Test Classification')
        self.video = Video.objects.create(
            title='Test Video',
            classification=self.classification,
            file='test.mp4'
        )
        self.comment = Comment.objects.create(
            user=self.user,
            video=self.video,
            content='This is a test comment.'
        )

    def test_comment_creation(self):
        """Test that a comment can be created with the correct attributes."""
        self.assertEqual(Comment.objects.count(), 1)
        self.assertEqual(self.comment.content, 'This is a test comment.')


class CommentQuerySetTest(TestCase):
    """Test suite for the CommentQuerySet."""

    def setUp(self):
        """Set up a new user, classification, and video for testing."""
        self.user = User.objects.create_user(username='testuser', password='password')
        self.classification = Classification.objects.create(title='Test Classification')
        self.video = Video.objects.create(
            title='Test Video',
            classification=self.classification,
            file='test.mp4'
        )
        Comment.objects.create(user=self.user, video=self.video, content='Comment 1')
        Comment.objects.create(user=self.user, video=self.video, content='Comment 2')

    def test_get_count(self):
        """Test that the total number of comments can be counted correctly."""
        self.assertEqual(Comment.objects.get_count(), 2)

    def test_get_today_count(self):
        """Test that the number of comments created today can be counted correctly."""
        self.assertEqual(Comment.objects.get_today_count(), 2)