import logging
import smtplib
import datetime

from chunked_upload.views import ChunkedUploadView, ChunkedUploadCompleteView
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.http import JsonResponse
from django.shortcuts import *
from django.template.loader import render_to_string
from django.views import generic
from django.views.decorators.http import require_http_methods
from django.views.generic import TemplateView

from comment.models import Comment
from helpers import get_page_list, AdminUserRequiredMixin, ajax_required, SuperUserRequiredMixin, send_html_email
from users.models import User, Feedback
from video.models import Video, Classification
from .forms import (
    UserLoginForm, VideoPublishForm, VideoEditForm, UserAddForm, UserEditForm,
    ClassificationAddForm, ClassificationEditForm, SettingForm
)
from .models import MyChunkedUpload

logger = logging.getLogger('my_logger')


def login(request):
    """Handles admin login.

    Args:
        request: The HttpRequest object.

    Returns:
        A redirect to the admin index on successful login, or renders the
        login page with the form.
    """
    if request.method == 'POST':
        form = UserLoginForm(request=request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None and user.is_staff:
                auth_login(request, user)
                return redirect('myadmin:index')
            form.add_error(None, 'Please enter a valid administrator account.')
    else:
        form = UserLoginForm()
    return render(request, 'myadmin/login.html', {'form': form})


def logout(request):
    """Logs the admin user out.

    Args:
        request: The HttpRequest object.

    Returns:
        A redirect to the admin login page.
    """
    auth_logout(request)
    return redirect('myadmin:login')


class IndexView(AdminUserRequiredMixin, generic.View):
    """Displays an overview of website statistics."""

    def get(self, request):
        """Handles GET requests and renders the admin index page.

        Args:
            request: The HttpRequest object.

        Returns:
            A rendered admin index page with statistics.
        """
        video_count = Video.objects.get_count()
        video_has_published_count = Video.objects.get_published_count()
        video_not_published_count = Video.objects.get_not_published_count()
        user_count = User.objects.count()
        user_today_count = User.objects.filter(date_joined__gte=datetime.date.today()).count()
        comment_count = Comment.objects.get_count()
        comment_today_count = Comment.objects.get_today_count()
        data = {
            "video_count": video_count,
            "video_has_published_count": video_has_published_count,
            "video_not_published_count": video_not_published_count,
            "user_count": user_count,
            "user_today_count": user_today_count,
            "comment_count": comment_count,
            "comment_today_count": comment_today_count,
        }
        return render(self.request, 'myadmin/index.html', data)


class AddVideoView(SuperUserRequiredMixin, TemplateView):
    """A view for the page to add a new video."""
    template_name = 'myadmin/video_add.html'


class MyChunkedUploadView(ChunkedUploadView):
    """Handles chunked file uploads."""
    model = MyChunkedUpload
    field_name = 'the_file'


class MyChunkedUploadCompleteView(ChunkedUploadCompleteView):
    """Handles the completion of a chunked file upload."""
    model = MyChunkedUpload

    def on_completion(self, uploaded_file, request):
        """Actions to take when a file is completely uploaded."""
        pass

    def get_response_data(self, chunked_upload, request):
        """Creates a new video object from the uploaded file.

        Args:
            chunked_upload: The ChunkedUpload object.
            request: The HttpRequest object.

        Returns:
            A dictionary with the new video's ID.
        """
        video = Video.objects.create(file=chunked_upload.file)
        return {'code': 0, 'video_id': video.id, 'msg': 'success'}


class VideoPublishView(SuperUserRequiredMixin, generic.UpdateView):
    """A view for publishing a video."""
    model = Video
    form_class = VideoPublishForm
    template_name = 'myadmin/video_publish.html'

    def get_context_data(self, **kwargs):
        """Adds a list of classifications to the context."""
        context = super().get_context_data(**kwargs)
        context['clf_list'] = list(Classification.objects.all().values())
        return context

    def get_success_url(self):
        """Redirects to a success page after publishing."""
        return reverse('myadmin:video_publish_success')


class VideoPublishSuccessView(generic.TemplateView):
    """Displays a success message after publishing a video."""
    template_name = 'myadmin/video_publish_success.html'


class VideoEditView(SuperUserRequiredMixin, generic.UpdateView):
    """A view for editing an existing video."""
    model = Video
    form_class = VideoEditForm
    template_name = 'myadmin/video_edit.html'

    def get_context_data(self, **kwargs):
        """Adds a list of classifications to the context."""
        context = super().get_context_data(**kwargs)
        context['clf_list'] = list(Classification.objects.all().values())
        return context

    def get_success_url(self):
        """Redirects to the same edit page with a success message."""
        messages.success(self.request, "Saved successfully")
        return reverse('myadmin:video_edit', kwargs={'pk': self.kwargs['pk']})


@ajax_required
@require_http_methods(["POST"])
def video_delete(request):
    """Handles AJAX requests to delete a video."""
    if not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "No delete permission"})
    video_id = request.POST.get('video_id')
    instance = get_object_or_404(Video, id=video_id)
    instance.delete()
    return JsonResponse({"code": 0, "msg": "success"})


class VideoListView(AdminUserRequiredMixin, generic.ListView):
    """Displays a list of videos."""
    model = Video
    template_name = 'myadmin/video_list.html'
    context_object_name = 'video_list'
    paginate_by = 10
    q = ''

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        context['page_list'] = get_page_list(paginator, page)
        context['q'] = self.q
        return context

    def get_queryset(self):
        """Returns a queryset of videos filtered by a search query."""
        self.q = self.request.GET.get("q", "")
        return Video.objects.get_search_list(self.q)


class ClassificationListView(AdminUserRequiredMixin, generic.ListView):
    """Displays a list of classifications."""
    model = Classification
    template_name = 'myadmin/classification_list.html'
    context_object_name = 'classification_list'
    paginate_by = 10
    q = ''

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        context['page_list'] = get_page_list(paginator, page)
        context['q'] = self.q
        return context

    def get_queryset(self):
        """Returns a queryset of classifications filtered by a search query."""
        self.q = self.request.GET.get("q", "")
        return Classification.objects.filter(title__contains=self.q)


class ClassificationAddView(SuperUserRequiredMixin, generic.View):
    """A view for adding a new classification."""

    def get(self, request):
        """Handles GET requests and displays the form."""
        form = ClassificationAddForm()
        return render(self.request, 'myadmin/classification_add.html', {'form': form})

    def post(self, request):
        """Handles POST requests and saves the new classification."""
        form = ClassificationAddForm(data=request.POST)
        if form.is_valid():
            form.save()
            return render(self.request, 'myadmin/classification_add_success.html')
        return render(self.request, 'myadmin/classification_add.html', {'form': form})


@ajax_required
@require_http_methods(["POST"])
def classification_delete(request):
    """Handles AJAX requests to delete a classification."""
    if not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "No delete permission"})
    classification_id = request.POST.get('classification_id')
    instance = get_object_or_404(Classification, id=classification_id)
    instance.delete()
    return JsonResponse({"code": 0, "msg": "success"})


class ClassificationEditView(SuperUserRequiredMixin, generic.UpdateView):
    """A view for editing an existing classification."""
    model = Classification
    form_class = ClassificationEditForm
    template_name = 'myadmin/classification_edit.html'

    def get_success_url(self):
        """Redirects to the same edit page with a success message."""
        messages.success(self.request, "Saved successfully")
        return reverse('myadmin:classification_edit', kwargs={'pk': self.kwargs['pk']})


class CommentListView(AdminUserRequiredMixin, generic.ListView):
    """Displays a list of comments."""
    model = Comment
    template_name = 'myadmin/comment_list.html'
    context_object_name = 'comment_list'
    paginate_by = 10
    q = ''

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        context['page_list'] = get_page_list(paginator, page)
        context['q'] = self.q
        return context

    def get_queryset(self):
        """Returns a queryset of comments filtered by a search query."""
        self.q = self.request.GET.get("q", "")
        return Comment.objects.filter(content__contains=self.q).order_by('-timestamp')


@ajax_required
@require_http_methods(["POST"])
def comment_delete(request):
    """Handles AJAX requests to delete a comment."""
    if not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "No delete permission"})
    comment_id = request.POST.get('comment_id')
    instance = get_object_or_404(Comment, id=comment_id)
    instance.delete()
    return JsonResponse({"code": 0, "msg": "success"})


class UserListView(AdminUserRequiredMixin, generic.ListView):
    """Displays a list of users."""
    model = User
    template_name = 'myadmin/user_list.html'
    context_object_name = 'user_list'
    paginate_by = 10
    q = ''

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        context['page_list'] = get_page_list(paginator, page)
        context['q'] = self.q
        return context

    def get_queryset(self):
        """Returns a queryset of users filtered by a search query."""
        self.q = self.request.GET.get("q", "")
        return User.objects.filter(username__contains=self.q).order_by('-date_joined')


class UserAddView(SuperUserRequiredMixin, generic.View):
    """A view for adding a new user."""

    def get(self, request):
        """Handles GET requests and displays the form."""
        form = UserAddForm()
        return render(self.request, 'myadmin/user_add.html', {'form': form})

    def post(self, request):
        """Handles POST requests and saves the new user."""
        form = UserAddForm(data=request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            password = form.cleaned_data.get('password')
            user.set_password(password)
            user.save()
            return render(self.request, 'myadmin/user_add_success.html')
        return render(self.request, 'myadmin/user_add.html', {'form': form})


class UserEditView(SuperUserRequiredMixin, generic.UpdateView):
    """A view for editing an existing user."""
    model = User
    form_class = UserEditForm
    template_name = 'myadmin/user_edit.html'

    def get_success_url(self):
        """Redirects to the same edit page with a success message."""
        messages.success(self.request, "Saved successfully")
        return reverse('myadmin:user_edit', kwargs={'pk': self.kwargs['pk']})


@ajax_required
@require_http_methods(["POST"])
def user_delete(request):
    """Handles AJAX requests to delete a user."""
    if not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "No delete permission"})
    user_id = request.POST.get('user_id')
    instance = get_object_or_404(User, id=user_id)
    if instance.is_superuser:
        return JsonResponse({"code": 1, "msg": "Cannot delete an administrator."})
    if instance.is_staff and not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "You do not have permission to delete staff users."})
    instance.delete()
    return JsonResponse({"code": 0, "msg": "success"})


class SubscribeView(SuperUserRequiredMixin, generic.View):
    """A view for sending subscription emails."""

    def get(self, request):
        """Displays a list of published videos to choose from."""
        video_list = Video.objects.get_published_list()
        return render(request, "myadmin/subscribe.html", {'video_list': video_list})

    def post(self, request):
        """Sends an email to all subscribed users."""
        if not request.user.is_superuser:
            return JsonResponse({"code": 1, "msg": "No permission"})
        video_id = request.POST.get('video_id')
        video = get_object_or_404(Video, id=video_id)
        subject = video.title
        context = {'video': video, 'site_url': settings.SITE_URL}
        html_message = render_to_string('myadmin/mail_template.html', context)
        email_list = list(User.objects.filter(subscribe=True).values_list('email', flat=True))

        if not email_list:
            return JsonResponse({"code": 1, "msg": "Mailing list is empty."})

        # Send emails in chunks to avoid overwhelming the server
        for i in range(0, len(email_list), 2):
            to_list = email_list[i:i + 2]
            try:
                send_html_email(subject, html_message, to_list)
            except smtplib.SMTPException as e:
                logger.error(f"Failed to send email: {e}")
                return JsonResponse({"code": 1, "msg": "Failed to send emails."})
        return JsonResponse({"code": 0, "msg": "success"})


class FeedbackListView(AdminUserRequiredMixin, generic.ListView):
    """Displays a list of user feedback."""
    model = Feedback
    template_name = 'myadmin/feedback_list.html'
    context_object_name = 'feedback_list'
    paginate_by = 10
    q = ''

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context."""
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        context['page_list'] = get_page_list(paginator, page)
        context['q'] = self.q
        return context

    def get_queryset(self):
        """Returns a queryset of feedback filtered by a search query."""
        self.q = self.request.GET.get("q", "")
        return Feedback.objects.filter(content__contains=self.q).order_by('-timestamp')


@ajax_required
@require_http_methods(["POST"])
def feedback_delete(request):
    """Handles AJAX requests to delete feedback."""
    if not request.user.is_superuser:
        return JsonResponse({"code": 1, "msg": "No delete permission"})
    feedback_id = request.POST.get('feedback_id')
    instance = get_object_or_404(Feedback, id=feedback_id)
    instance.delete()
    return JsonResponse({"code": 0, "msg": "success"})


class SettingView(SuperUserRequiredMixin, generic.View):
    """A view for managing site settings."""

    def get(self, request):
        """Handles GET requests and displays the settings form."""
        form = SettingForm()
        return render(self.request, 'myadmin/setting.html', {'form': form})

    def post(self, request):
        """Handles POST requests and saves the settings."""
        form = SettingForm(data=request.POST)
        if form.is_valid():
            form.save()
            messages.success(self.request, "Settings saved successfully")
            return redirect('myadmin:setting')
        return render(self.request, 'myadmin/setting.html', {'form': form})