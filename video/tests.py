from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Video, Classification

User = get_user_model()


class VideoModelTest(TestCase):
    """Test suite for the Video model."""

    def setUp(self):
        """Set up a new user, classification, and video for testing."""
        self.user = User.objects.create_user(username='testuser', password='password')
        self.classification = Classification.objects.create(title='Test Classification')
        self.video = Video.objects.create(
            title='Test Video',
            classification=self.classification,
            file='test.mp4'
        )

    def test_video_creation(self):
        """Test that a video can be created with the correct attributes."""
        self.assertEqual(Video.objects.count(), 1)
        self.assertEqual(self.video.title, 'Test Video')

    def test_increase_view_count(self):
        """Test that the view count of a video can be increased."""
        self.video.increase_view_count()
        self.assertEqual(self.video.view_count, 1)

    def test_switch_like(self):
        """Test that a user can like and unlike a video."""
        self.video.switch_like(self.user)
        self.assertIn(self.user, self.video.liked.all())
        self.video.switch_like(self.user)
        self.assertNotIn(self.user, self.video.liked.all())

    def test_count_likers(self):
        """Test that the number of likers can be counted correctly."""
        self.assertEqual(self.video.count_likers(), 0)
        self.video.liked.add(self.user)
        self.assertEqual(self.video.count_likers(), 1)

    def test_user_liked(self):
        """Test that the user's liked status can be checked correctly."""
        self.assertFalse(self.video.user_liked(self.user))
        self.video.liked.add(self.user)
        self.assertTrue(self.video.user_liked(self.user))

    def test_switch_collect(self):
        """Test that a user can collect and uncollect a video."""
        self.video.switch_collect(self.user)
        self.assertIn(self.user, self.video.collected.all())
        self.video.switch_collect(self.user)
        self.assertNotIn(self.user, self.video.collected.all())

    def test_count_collectors(self):
        """Test that the number of collectors can be counted correctly."""
        self.assertEqual(self.video.count_collectors(), 0)
        self.video.collected.add(self.user)
        self.assertEqual(self.video.count_collectors(), 1)

    def test_user_collected(self):
        """Test that the user's collected status can be checked correctly."""
        self.assertFalse(self.video.user_collected(self.user))
        self.video.collected.add(self.user)
        self.assertTrue(self.video.user_collected(self.user))


class ClassificationModelTest(TestCase):
    """Test suite for the Classification model."""

    def test_classification_creation(self):
        """Test that a classification can be created with the correct attributes."""
        Classification.objects.create(title='New Classification')
        self.assertEqual(Classification.objects.count(), 1)


class VideoQuerySetTest(TestCase):
    """Test suite for the VideoQuerySet."""

    def setUp(self):
        """Set up some videos for testing the queryset methods."""
        Video.objects.create(title='Published Video', status='0', view_count=10)
        Video.objects.create(title='Unpublished Video', status='1', view_count=5)
        Video.objects.create(title='Another Published Video', status='0', view_count=20)

    def test_get_published_count(self):
        """Test that the number of published videos can be counted correctly."""
        self.assertEqual(Video.objects.get_published_count(), 2)

    def test_get_not_published_count(self):
        """Test that the number of unpublished videos can be counted correctly."""
        self.assertEqual(Video.objects.get_not_published_count(), 1)

    def test_get_published_list(self):
        """Test that a list of published videos can be retrieved correctly."""
        self.assertEqual(Video.objects.get_published_list().count(), 2)

    def test_get_search_list(self):
        """Test that a list of videos can be searched correctly."""
        self.assertEqual(Video.objects.get_search_list('Published').count(), 2)

    def test_get_recommend_list(self):
        """Test that a list of recommended videos can be retrieved correctly."""
        self.assertEqual(Video.objects.get_recommend_list().count(), 2)
        self.assertEqual(Video.objects.get_recommend_list().first().title, 'Another Published Video')