from chunked_upload.models import ChunkedUpload
from django.db import models


class MyChunkedUpload(ChunkedUpload):
    """
    A custom chunked upload model.

    This model inherits from the base `ChunkedUpload` model and is used to
    customize the behavior of chunked uploads.
    """
    pass


# Override the default ChunkedUpload to make the `user` field nullable. This
# is necessary to allow anonymous users to upload files.
MyChunkedUpload._meta.get_field('user').null = True


class Setting(models.Model):
    """Represents site-wide settings.

    Attributes:
        site_name (str): The name of the site.
        site_description (str): A short description of the site.
    """
    site_name = models.CharField(max_length=50, default='Zestara')
    site_description = models.CharField(max_length=200, default='India\'s First Live Streaming Service focused on gaming')

    def __str__(self):
        """Returns the string representation of the setting."""
        return self.site_name

    class Meta:
        """Metadata for the Setting model."""
        db_table = "v_setting"