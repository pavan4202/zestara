from django.test import TestCase, RequestFactory
from django.core.paginator import Paginator
from django.contrib.auth import get_user_model
from django.http import HttpResponse, HttpResponseBadRequest
from django.views import View
from helpers import get_page_list, ajax_required, AuthorRequiredMixin, AdminUserRequiredMixin, SuperUserRequiredMixin
from unittest.mock import Mock

User = get_user_model()

class GetPageListTest(TestCase):

    def test_get_page_list_less_than_10_pages(self):
        paginator = Paginator(range(100), 10)
        page = paginator.page(1)
        page_list = get_page_list(paginator, page)
        self.assertEqual(page_list, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    def test_get_page_list_more_than_10_pages_start(self):
        paginator = Paginator(range(200), 10)
        page = paginator.page(3)
        page_list = get_page_list(paginator, page)
        self.assertEqual(page_list, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    def test_get_page_list_more_than_10_pages_middle(self):
        paginator = Paginator(range(200), 10)
        page = paginator.page(10)
        page_list = get_page_list(paginator, page)
        self.assertEqual(page_list, [5, 6, 7, 8, 9, 10, 11, 12, 13, 14])

    def test_get_page_list_more_than_10_pages_end(self):
        paginator = Paginator(range(200), 10)
        page = paginator.page(18)
        page_list = get_page_list(paginator, page)
        self.assertEqual(page_list, [11, 12, 13, 14, 15, 16, 17, 18, 19, 20])

class AjaxRequiredTest(TestCase):

    def setUp(self):
        self.factory = RequestFactory()

    def test_ajax_required_decorator(self):
        @ajax_required
        def my_view(request):
            return HttpResponse("OK")

        # Test with non-AJAX request
        request = self.factory.get('/')
        response = my_view(request)
        self.assertIsInstance(response, HttpResponseBadRequest)

        # Test with AJAX request
        request = self.factory.get('/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        response = my_view(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"OK")

class MixinTests(TestCase):

    def setUp(self):
        self.factory = RequestFactory()
        self.staff_user = User.objects.create_user(username='staff', password='password', is_staff=True)
        self.superuser = User.objects.create_user(username='superuser', password='password', is_superuser=True)
        self.normal_user = User.objects.create_user(username='normal', password='password')

    def test_author_required_mixin(self):
        class MyView(AuthorRequiredMixin, View):
            def get_object(self):
                return self.request.user
    def get(self, request, *args, **kwargs):
        return HttpResponse("OK")

        request = self.factory.get('/')
        request.user = self.normal_user
        response = MyView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_admin_user_required_mixin(self):
        class MyView(AdminUserRequiredMixin, View):
            def get(self, request, *args, **kwargs):
                return HttpResponse("OK")

        # Test with non-staff user
        request = self.factory.get('/')
        request.user = self.normal_user
        response = MyView.as_view()(request)
        self.assertEqual(response.status_code, 302) # Redirects to login

        # Test with staff user
        request = self.factory.get('/')
        request.user = self.staff_user
        response = MyView.as_view()(request)
        self.assertEqual(response.status_code, 200)

    def test_super_user_required_mixin(self):
        class MyView(SuperUserRequiredMixin, View):
            def get(self, request, *args, **kwargs):
                return HttpResponse("OK")

        # Test with non-superuser
        request = self.factory.get('/')
        request.user = self.staff_user
        response = MyView.as_view()(request)
        self.assertEqual(response.content, '无权限'.encode('utf-8'))

        # Test with superuser
        request = self.factory.get('/')
        request.user = self.superuser
        response = MyView.as_view()(request)
        self.assertEqual(response.status_code, 200)