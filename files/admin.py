from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "owner", "size", "created_at", "share_token", "link_expires_at")
    search_fields = ("title", "owner__username")
    list_filter = ("created_at",)
