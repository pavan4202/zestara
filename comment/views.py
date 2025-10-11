from django.shortcuts import render
from datetime import datetime

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.http import HttpResponseBadRequest, JsonResponse, HttpResponseRedirect
from django.shortcuts import *
from django.template.loader import render_to_string
#from ratelimit.decorators import ratelimit

from video.forms import CommentForm
from video.models import Video


def submit_comment(request, pk):
    """Handles the submission of a new comment on a video.

    Args:
        request: The HttpRequest object.
        pk (int): The primary key of the video being commented on.

    Returns:
        A redirect to the video detail page.
    """
    video = get_object_or_404(Video, pk=pk)
    form = CommentForm(data=request.POST)

    if form.is_valid():
        new_comment = form.save(commit=False)
        new_comment.user = request.user
        new_comment.nickname = request.user.nickname
        new_comment.avatar = request.user.avatar.url if request.user.avatar else ''
        new_comment.video = video
        new_comment.save()

    return redirect('video:detail', pk=pk)


def get_comments(request):
    """Retrieves comments for a video via an AJAX request.

    This view is designed to be called asynchronously to load comments on a
    video page.

    Args:
        request: The HttpRequest object.

    Returns:
        A JsonResponse containing the rendered HTML for the comments and the
        total comment count.
    """
    if not request.is_ajax():
        return HttpResponseBadRequest("AJAX request required.")

    page = request.GET.get('page')
    page_size = request.GET.get('page_size')
    video_id = request.GET.get('video_id')
    video = get_object_or_404(Video, pk=video_id)
    comments = video.comment_set.order_by('-timestamp').all()
    comment_count = comments.count()

    paginator = Paginator(comments, page_size)
    try:
        rows = paginator.page(page)
    except PageNotAnInteger:
        rows = paginator.page(1)
    except EmptyPage:
        rows = []

    html = ""
    if rows:
        html = render_to_string(
            "comment/comment_single.html", {"comments": rows}
        )

    return JsonResponse({
        "code": 0 if html else 1,
        "html": html,
        "comment_count": comment_count,
    })