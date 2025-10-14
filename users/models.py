from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """Custom user model for the application.

    This model extends the default Django `AbstractUser` to include additional
    fields relevant to the application's users.

    Attributes:
        nickname (str): The user's chosen nickname.
        email (str): The user's email address.
        avatar (FileField): The user's profile picture.
        gender (str): The user's gender, chosen from `GENDER_CHOICES`.
        subscribe (bool): A flag indicating if the user is subscribed.
    """
    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
    )

    nickname = models.CharField(blank=True, null=True, max_length=20)
    email = models.EmailField(blank=True, null=True)
    avatar = models.FileField(upload_to='avatar/')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, null=True)
    subscriptions = models.ManyToManyField('self', symmetrical=False, related_name='subscribers', blank=True)

    class Meta:
        """Metadata for the User model."""
        db_table = "v_user"


class Feedback(models.Model):
    """Represents user feedback submitted through the application.

    Attributes:
        contact (str): Contact information provided by the user (e.g., email or phone number).
        content (str): The main content of the feedback message.
        timestamp (datetime): The date and time when the feedback was submitted.
    """
    contact = models.CharField(blank=True, null=True, max_length=20)
    content = models.CharField(blank=True, null=True, max_length=200)
    timestamp = models.DateTimeField(auto_now_add=True, null=True)

    class Meta:
        """Metadata for the Feedback model."""
        db_table = "v_feedback"

    def __str__(self):
        """Returns a string representation of the feedback.

        Returns:
            str: The content of the feedback.
        """
        return self.content