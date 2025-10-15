from chunked_upload.models import BaseChunkedUpload
from django.db import models
from django.conf import settings

class MyChunkedUpload(BaseChunkedUpload):
    """
    A custom chunked upload model.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)