import datetime
from django.db import models
from video.models import Video
from django.conf import settings


class CommentQuerySet(models.query.QuerySet):
    """A custom queryset for the Comment model."""

    def get_count(self):
        """Returns the total number of comments in the queryset."""
        return self.count()

    def get_today_count(self):
        """Returns the number of comments created today."""
        return self.filter(timestamp__date=datetime.date.today()).count()


class Comment(models.Model):
    """Represents a comment on a video.

    Attributes:
        user (User): The user who posted the comment.
        nickname (str): The nickname of the user.
        avatar (str): The URL of the user's avatar.
        video (Video): The video that was commented on.
        content (str): The content of the comment.
        timestamp (datetime): The time the comment was posted.
    """
    list_display = ("content", "timestamp",)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    nickname = models.CharField(max_length=30, blank=True, null=True)
    avatar = models.CharField(max_length=100, blank=True, null=True)
    video = models.ForeignKey(Video, on_delete=models.CASCADE)
    content = models.CharField(max_length=100)
    timestamp = models.DateTimeField(auto_now_add=True)
    objects = CommentQuerySet.as_manager()

    class Meta:
        """Metadata for the Comment model."""
        db_table = "v_comment"