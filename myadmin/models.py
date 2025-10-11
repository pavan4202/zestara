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