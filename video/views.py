from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.views import generic
from django.views.decorators.http import require_http_methods
from helpers import get_page_list, ajax_required
from .forms import CommentForm
from .models import Video, Classification


class IndexView(generic.ListView):
    """Displays a paginated list of videos.

    This view can filter videos by classification.
    """
    model = Video
    template_name = 'video/index.html'
    context_object_name = 'video_list'
    paginate_by = 12
    c = None

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds classification and pagination data to the context.

        Returns:
            The context dictionary for the template.
        """
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        page_list = get_page_list(paginator, page)
        classification_list = list(Classification.objects.filter(status=True).values())
        context['c'] = self.c
        context['classification_list'] = classification_list
        context['page_list'] = page_list
        return context

    def get_queryset(self):
        """Returns a queryset of videos, filtered by classification if provided.

        Returns:
            A queryset of videos.
        """
        self.c = self.request.GET.get("c", None)
        if self.c:
            classification = get_object_or_404(Classification, pk=self.c)
            return classification.video_set.all().order_by('-create_time')
        return Video.objects.filter(status=0).order_by('-create_time')


class SearchListView(generic.ListView):
    """Displays a paginated list of videos matching a search query."""
    model = Video
    template_name = 'video/search.html'
    context_object_name = 'video_list'
    paginate_by = 8
    q = ''

    def get_queryset(self):
        """Returns a queryset of videos filtered by the search query.

        Returns:
            A queryset of videos.
        """
        self.q = self.request.GET.get("q", "")
        return Video.objects.filter(title__contains=self.q, status=0)

    def get_context_data(self, *, object_list=None, **kwargs):
        """Adds pagination and search query data to the context.

        Returns:
            The context dictionary for the template.
        """
        context = super().get_context_data(**kwargs)
        paginator = context.get('paginator')
        page = context.get('page_obj')
        page_list = get_page_list(paginator, page)
        context['page_list'] = page_list
        context['q'] = self.q
        return context


class VideoDetailView(generic.DetailView):
    """Displays the details of a single video."""
    model = Video
    template_name = 'video/detail.html'

    def get_object(self, queryset=None):
        """Increments the view count of the video before returning it.

        Returns:
            The Video object.
        """
        obj = super().get_object()
        obj.increase_view_count()
        return obj

    def get_context_data(self, **kwargs):
        """Adds a comment form and recommended videos to the context.

        Returns:
            The context dictionary for the template.
        """
        context = super().get_context_data(**kwargs)
        form = CommentForm()
        recommend_list = Video.objects.get_recommend_list()
        context['form'] = form
        context['recommend_list'] = recommend_list
        return context


@ajax_required
@require_http_methods(["POST"])
def like(request):
    """Handles AJAX requests to like or unlike a video.

    Args:
        request: The HttpRequest object.

    Returns:
        A JsonResponse containing the new like count and the user's like status.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"code": 1, "msg": "Please log in first."})
    video_id = request.POST.get('video_id')
    video = get_object_or_404(Video, pk=video_id)
    user = request.user
    video.switch_like(user)
    return JsonResponse({"code": 0, "likes": video.count_likers(), "user_liked": video.user_liked(user)})


@ajax_required
@require_http_methods(["POST"])
def collect(request):
    """Handles AJAX requests to collect or uncollect a video.

    Args:
        request: The HttpRequest object.

    Returns:
        A JsonResponse containing the new collection count and the user's collection status.
    """
    if not request.user.is_authenticated:
        return JsonResponse({"code": 1, "msg": "Please log in first."})
    video_id = request.POST.get('video_id')
    video = get_object_or_404(Video, pk=video_id)
    user = request.user
    video.switch_collect(user)
    return JsonResponse({"code": 0, "collects": video.count_collectors(), "user_collected": video.user_collected(user)})