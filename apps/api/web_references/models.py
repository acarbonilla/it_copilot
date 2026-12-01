import uuid

from django.conf import settings
from django.db import models


class WebReference(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    title = models.CharField(max_length=200)
    url = models.CharField(max_length=2048)
    notes = models.TextField(blank=True)
    revision = models.PositiveBigIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at", "-id")
        indexes = [models.Index(fields=("owner", "-created_at", "-id"), name="web_ref_owner_order")]
        constraints = [models.CheckConstraint(condition=models.Q(revision__gte=1), name="web_ref_revision_positive")]
