import os

from django.db import models
from django.conf import settings
from django.dispatch import receiver
from users.models import User


class VideoQuerySet(models.query.QuerySet):
    """A custom queryset for the Video model."""

    def get_count(self):
        """Returns the total number of videos in the queryset."""
        return self.count()

    def get_published_count(self):
        """Returns the number of published videos."""
        return self.filter(status='0').count()

    def get_not_published_count(self):
        """Returns the number of unpublished videos."""
        return self.filter(status='1').count()

    def get_published_list(self):
        """Returns a list of published videos, ordered by creation time."""
        return self.filter(status='0').order_by('-create_time')

    def get_search_list(self, q):
        """Returns a list of videos matching a search query.

        Args:
            q (str): The search query.

        Returns:
            A queryset of videos matching the search query.
        """
        if q:
            return self.filter(status='0', title__contains=q).order_by('-create_time')
        return self.filter(status='0').order_by('-create_time')

    def get_recommend_list(self):
        """Returns a list of recommended videos, based on view count."""
        return self.filter(status='0').order_by('-view_count')[:4]


class Classification(models.Model):
    """Represents a category for videos.

    Attributes:
        title (str): The name of the classification.
        status (bool): Whether the classification is active.
    """
    list_display = ("title",)
    title = models.CharField(max_length=100, blank=True, null=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        """Returns the string representation of the classification."""
        return self.title

    class Meta:
        """Metadata for the Classification model."""
        db_table = "v_classification"


class Video(models.Model):
    """Represents a video in the application.

    Attributes:
        title (str): The title of the video.
        desc (str): A short description of the video.
        classification (Classification): The category of the video.
        file (FileField): The video file.
        cover (ImageField): The cover image for the video.
        status (str): The publication status of the video.
        view_count (int): The number of times the video has been viewed.
        liked (ManyToManyField): A relation to users who have liked the video.
        collected (ManyToManyField): A relation to users who have collected the video.
        create_time (datetime): The time the video was created.
    """
    STATUS_CHOICES = (
        ('0', 'Published'),
        ('1', 'Unpublished'),
    )
    title = models.CharField(max_length=100, blank=True, null=True)
    desc = models.CharField(max_length=255, blank=True, null=True)
    classification = models.ForeignKey(Classification, on_delete=models.CASCADE, null=True)
    file = models.FileField(max_length=255)
    cover = models.ImageField(upload_to='cover/', blank=True, null=True)
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, blank=True, null=True)
    view_count = models.IntegerField(default=0, blank=True)
    liked = models.ManyToManyField(settings.AUTH_USER_MODEL,
                                   blank=True, related_name="liked_videos")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    collected = models.ManyToManyField(settings.AUTH_USER_MODEL,
                                       blank=True, related_name="collected_videos")
    create_time = models.DateTimeField(auto_now_add=True, blank=True, max_length=20)

    objects = VideoQuerySet.as_manager()

    class Meta:
        """Metadata for the Video model."""
        db_table = "v_video"

    def increase_view_count(self):
        """Increments the view count of the video."""
        self.view_count += 1
        self.save(update_fields=['view_count'])

    def switch_like(self, user):
        """Toggles a user's 'like' status for the video.

        Args:
            user (User): The user to toggle the like for.
        """
        if user in self.liked.all():
            self.liked.remove(user)
        else:
            self.liked.add(user)

    def count_likers(self):
        """Returns the number of users who have liked the video."""
        return self.liked.count()

    def user_liked(self, user):
        """Checks if a user has liked the video.

        Args:
            user (User): The user to check.

        Returns:
            bool: True if the user has liked the video, False otherwise.
        """
        return user in self.liked.all()

    def switch_collect(self, user):
        """Toggles a user's 'collect' status for the video.

        Args:
            user (User): The user to toggle the collection for.
        """
        if user in self.collected.all():
            self.collected.remove(user)
        else:
            self.collected.add(user)

    def count_collectors(self):
        """Returns the number of users who have collected the video."""
        return self.collected.count()

    def user_collected(self, user):
        """Checks if a user has collected the video.

        Args:
            user (User): The user to check.

        Returns:
            bool: True if the user has collected the video, False otherwise.
        """
        return user in self.collected.all()


@receiver(models.signals.post_delete, sender=Video)
def auto_delete_file_on_delete(sender, instance, **kwargs):
    """Deletes the associated file when a Video instance is deleted.

    Args:
        sender: The model class.
        instance: The instance of the model that's being deleted.
        **kwargs: Additional keyword arguments.
    """
    if instance.file and os.path.isfile(instance.file.path):
        os.remove(instance.file.path)