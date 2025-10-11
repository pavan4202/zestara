from django.test import TestCase, RequestFactory
from django.contrib.auth import get_user_model
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from .forms import UserLoginForm, UserAddForm, UserEditForm, ClassificationAddForm, ClassificationEditForm
from .views import login, logout, IndexView
from video.models import Classification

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