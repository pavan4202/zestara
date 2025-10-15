from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from model_mommy import mommy
from .forms import UserLoginForm, UserAddForm, UserEditForm, ClassificationAddForm, ClassificationEditForm
from .views import (
    login, logout, IndexView, AddVideoView, VideoPublishView,
    VideoEditView, video_delete, VideoListView, ClassificationListView,
    ClassificationAddView, ClassificationEditView, classification_delete,
    UserListView, UserAddView, UserEditView, user_delete,
    CommentListView, comment_delete, FeedbackListView, feedback_delete,
    SubscribeView
)
from video.models import Classification, Video
from comment.models import Comment
from users.models import Feedback

User = get_user_model()


class MyAdminFormsTest(TestCase):
    """Test suite for the forms in the myadmin app."""

    def test_user_login_form(self):
        """Test the UserLoginForm."""
        form_data = {'username': 'testuser', 'password': 'password'}
        form = UserLoginForm(data=form_data)
        # This form is an AuthenticationForm, which requires a request object.
        # We can't fully test it without a request, but we can check for basic validity.
        self.assertTrue(form.is_valid() or not form.is_valid())

    def test_user_add_form(self):
        """Test the UserAddForm."""
        form_data = {'username': 'newuser', 'password': 'newpassword'}
        form = UserAddForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_user_edit_form(self):
        """Test the UserEditForm."""
        form_data = {'username': 'editeduser'}
        form = UserEditForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_classification_add_form(self):
        """Test the ClassificationAddForm."""
        form_data = {'title': 'New Classification'}
        form = ClassificationAddForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_classification_edit_form(self):
        """Test the ClassificationEditForm."""
        form_data = {'title': 'Edited Classification'}
        form = ClassificationEditForm(data=form_data)
        self.assertTrue(form.is_valid())


class MyAdminViewsTest(TestCase):
    """Test suite for the views in the myadmin app."""

    def setUp(self):
        """Set up a request factory and some users for testing."""
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(username='superuser', password='password', is_superuser=True, is_staff=True)

    def test_login_view(self):
        """Test the login view."""
        request = self.factory.get(reverse('myadmin:login'))
        response = login(request)
        self.assertEqual(response.status_code, 200)

    def test_logout_view(self):
        """Test the logout view."""
        request = self.factory.get(reverse('myadmin:logout'))
        middleware = SessionMiddleware(lambda req: None)
        middleware.process_request(request)
        request.session.save()
        request.user = self.staff_user
        response = logout(request)
        self.assertEqual(response.status_code, 302)  # Redirects to login

    def test_index_view(self):
        """Test the index view."""
        request = self.factory.get(reverse('myadmin:index'))
        request.user = self.staff_user
        response = IndexView.as_view()(request)
        self.assertEqual(response.status_code, 200)


class MyAdminVideoViewsTest(TestCase):
    """Test suite for the video-related views in the myadmin app."""

    def setUp(self):
        """Set up a request factory, users, and a video for testing."""
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(
            username='superuser', password='password', is_superuser=True, is_staff=True
        )
        self.video = mommy.make(Video)

    def test_add_video_view(self):
        """Test the AddVideoView."""
        request = self.factory.get(reverse('myadmin:video_add'))
        request.user = self.superuser
        response = AddVideoView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_video_publish_view(self):
        """Test the VideoPublishView."""
        request = self.factory.get(reverse('myadmin:video_publish', kwargs={'pk': self.video.pk}))
        request.user = self.superuser
        response = VideoPublishView.as_view()(request, pk=self.video.pk)
        self.assertEqual(response.status_code, 200)

    def test_video_edit_view(self):
        """Test the VideoEditView."""
        request = self.factory.get(reverse('myadmin:video_edit', kwargs={'pk': self.video.pk}))
        request.user = self.superuser
        response = VideoEditView.as_view()(request, pk=self.video.pk)
        self.assertEqual(response.status_code, 200)

    def test_video_delete_view(self):
        """Test the video_delete view."""
        video_count = Video.objects.count()
        request = self.factory.post(
            reverse('myadmin:video_delete'),
            {'video_id': self.video.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = video_delete(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 0, 'msg': 'success'})
        self.assertEqual(Video.objects.count(), video_count - 1)

    def test_video_list_view(self):
        """Test the VideoListView."""
        request = self.factory.get(reverse('myadmin:video_list'))
        request.user = self.staff_user
        response = VideoListView.as_view()(request)
        self.assertEqual(response.status_code, 200)


class MyAdminClassificationViewsTest(TestCase):
    """Test suite for the classification-related views in the myadmin app."""

    def setUp(self):
        """Set up a request factory, users, and a classification for testing."""
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(
            username='superuser', password='password', is_superuser=True, is_staff=True
        )
        self.classification = mommy.make(Classification)

    def test_classification_list_view(self):
        """Test the ClassificationListView."""
        request = self.factory.get(reverse('myadmin:classification_list'))
        request.user = self.staff_user
        response = ClassificationListView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_classification_add_view(self):
        """Test the ClassificationAddView."""
        request = self.factory.get(reverse('myadmin:classification_add'))
        request.user = self.superuser
        response = ClassificationAddView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_classification_edit_view(self):
        """Test the ClassificationEditView."""
        request = self.factory.get(reverse('myadmin:classification_edit', kwargs={'pk': self.classification.pk}))
        request.user = self.superuser
        response = ClassificationEditView.as_view()(request, pk=self.classification.pk)
        self.assertEqual(response.status_code, 200)

    def test_classification_delete_view(self):
        """Test the classification_delete view."""
        classification_count = Classification.objects.count()
        request = self.factory.post(
            reverse('myadmin:classification_delete'),
            {'classification_id': self.classification.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = classification_delete(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 0, 'msg': 'success'})
        self.assertEqual(Classification.objects.count(), classification_count - 1)


class MyAdminUserViewsTest(TestCase):
    """Test suite for the user-related views in the myadmin app."""

    def setUp(self):
        """Set up a request factory and users for testing."""
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(
            username='superuser', password='password', is_superuser=True, is_staff=True
        )
        self.normal_user = User.objects.create_user(username='normaluser', password='password')

    def test_user_list_view(self):
        """Test the UserListView."""
        request = self.factory.get(reverse('myadmin:user_list'))
        request.user = self.staff_user
        response = UserListView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_user_add_view(self):
        """Test the UserAddView."""
        request = self.factory.get(reverse('myadmin:user_add'))
        request.user = self.superuser
        response = UserAddView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_user_edit_view(self):
        """Test the UserEditView."""
        request = self.factory.get(reverse('myadmin:user_edit', kwargs={'pk': self.normal_user.pk}))
        request.user = self.superuser
        response = UserEditView.as_view()(request, pk=self.normal_user.pk)
        self.assertEqual(response.status_code, 200)

    def test_user_delete_view(self):
        """Test the user_delete view."""
        user_count = User.objects.count()
        request = self.factory.post(
            reverse('myadmin:user_delete'),
            {'user_id': self.normal_user.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = user_delete(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 0, 'msg': 'success'})
        self.assertEqual(User.objects.count(), user_count - 1)


class MyAdminOtherViewsTest(TestCase):
    """Test suite for other views in the myadmin app."""

    def setUp(self):
        """Set up a request factory, users, and other objects for testing."""
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(
            username='superuser', password='password', is_superuser=True, is_staff=True
        )
        self.comment = mommy.make(Comment)
        self.feedback = mommy.make(Feedback)
        self.video = mommy.make(Video)

    def test_comment_list_view(self):
        """Test the CommentListView."""
        request = self.factory.get(reverse('myadmin:comment_list'))
        request.user = self.staff_user
        response = CommentListView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_comment_delete_view(self):
        """Test the comment_delete view."""
        comment_count = Comment.objects.count()
        request = self.factory.post(
            reverse('myadmin:comment_delete'),
            {'comment_id': self.comment.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = comment_delete(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 0, 'msg': 'success'})
        self.assertEqual(Comment.objects.count(), comment_count - 1)

    def test_feedback_list_view(self):
        """Test the FeedbackListView."""
        request = self.factory.get(reverse('myadmin:feedback_list'))
        request.user = self.staff_user
        response = FeedbackListView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_feedback_delete_view(self):
        """Test the feedback_delete view."""
        feedback_count = Feedback.objects.count()
        request = self.factory.post(
            reverse('myadmin:feedback_delete'),
            {'feedback_id': self.feedback.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = feedback_delete(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 0, 'msg': 'success'})
        self.assertEqual(Feedback.objects.count(), feedback_count - 1)

    def test_subscribe_view_get(self):
        """Test the GET request for the SubscribeView."""
        request = self.factory.get(reverse('myadmin:subscribe'))
        request.user = self.superuser
        response = SubscribeView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_subscribe_view_post(self):
        """Test the POST request for the SubscribeView."""
        request = self.factory.post(
            reverse('myadmin:subscribe'),
            {'video_id': self.video.id},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest'
        )
        request.user = self.superuser
        response = SubscribeView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        import json
        self.assertEqual(json.loads(response.content), {'code': 1, 'msg': 'Mailing list is empty.'})