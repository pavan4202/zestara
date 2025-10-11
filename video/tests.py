from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Video, Classification, VideoQuerySet

User = get_user_model()

class VideoModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='password')
        self.classification = Classification.objects.create(title='Test Classification')
        self.video = Video.objects.create(
            title='Test Video',
            classification=self.classification,
            file='test.mp4'
        )

    def test_video_creation(self):
        self.assertEqual(Video.objects.count(), 1)
        self.assertEqual(self.video.title, 'Test Video')

    def test_increase_view_count(self):
        self.video.increase_view_count()
        self.assertEqual(self.video.view_count, 1)

    def test_switch_like(self):
        self.video.switch_like(self.user)
        self.assertIn(self.user, self.video.liked.all())
        self.video.switch_like(self.user)
        self.assertNotIn(self.user, self.video.liked.all())

    def test_count_likers(self):
        self.assertEqual(self.video.count_likers(), 0)
        self.video.liked.add(self.user)
        self.assertEqual(self.video.count_likers(), 1)

    def test_user_liked(self):
        self.assertEqual(self.video.user_liked(self.user), 1)
        self.video.liked.add(self.user)
        self.assertEqual(self.video.user_liked(self.user), 0)

    def test_switch_collect(self):
        self.video.switch_collect(self.user)
        self.assertIn(self.user, self.video.collected.all())
        self.video.switch_collect(self.user)
        self.assertNotIn(self.user, self.video.collected.all())

    def test_count_collecters(self):
        self.assertEqual(self.video.count_collecters(), 0)
        self.video.collected.add(self.user)
        self.assertEqual(self.video.count_collecters(), 1)

    def test_user_collected(self):
        self.assertEqual(self.video.user_collected(self.user), 1)
        self.video.collected.add(self.user)
        self.assertEqual(self.video.user_collected(self.user), 0)

class ClassificationModelTest(TestCase):

    def test_classification_creation(self):
        Classification.objects.create(title='New Classification')
        self.assertEqual(Classification.objects.count(), 1)

class VideoQuerySetTest(TestCase):

    def setUp(self):
        Video.objects.create(title='Published Video', status='0', view_count=10)
        Video.objects.create(title='Unpublished Video', status='1', view_count=5)
        Video.objects.create(title='Another Published Video', status='0', view_count=20)

    def test_get_published_count(self):
        self.assertEqual(Video.objects.get_published_count(), 2)

    def test_get_not_published_count(self):
        self.assertEqual(Video.objects.get_not_published_count(), 1)

    def test_get_published_list(self):
        self.assertEqual(Video.objects.get_published_list().count(), 2)

    def test_get_search_list(self):
        self.assertEqual(Video.objects.get_search_list('Published').count(), 2)

    def test_get_recommend_list(self):
        self.assertEqual(Video.objects.get_recommend_list().count(), 2)
        self.assertEqual(Video.objects.get_recommend_list().first().title, 'Another Published Video')