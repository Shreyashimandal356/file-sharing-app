from django.conf import settings
from django.db import models
from django.utils import timezone
import uuid
import os

def upload_to(instance, filename):
    # Keep original filename, store by user/date
    return f"uploads/{instance.owner_id}/{timezone.now():%Y/%m/%d}/{filename}"

class Document(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="documents")
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to=upload_to, max_length=512)
    size = models.BigIntegerField(default=0)
    content_type = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # User-to-user sharing
    shared_with = models.ManyToManyField(settings.AUTH_USER_MODEL, blank=True, related_name="shared_documents")

    # Public link sharing
    share_token = models.CharField(max_length=40, blank=True, unique=True, null=True)
    link_expires_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or os.path.basename(self.file.name)

    def enable_public_link(self, hours=None):
        if not self.share_token:
            self.share_token = uuid.uuid4().hex
        if hours:
            self.link_expires_at = timezone.now() + timezone.timedelta(hours=hours)
        self.save(update_fields=["share_token", "link_expires_at"])

    def disable_public_link(self):
        self.share_token = None
        self.link_expires_at = None
        self.save(update_fields=["share_token", "link_expires_at"])

    def public_link_active(self):
        if not self.share_token:
            return False
        if self.link_expires_at and timezone.now() > self.link_expires_at:
            return False
        return True
