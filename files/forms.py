from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import Document

MAX_UPLOAD_MB = 20

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "description", "file"]

    def clean_file(self):
        f = self.cleaned_data["file"]
        if f.size > MAX_UPLOAD_MB * 1024 * 1024:
            raise ValidationError(f"File too large (>{MAX_UPLOAD_MB} MB).")
        return f

class ShareUsersForm(forms.Form):
    users = forms.CharField(
        help_text="Comma-separated usernames or emails to share with (existing users).",
        widget=forms.TextInput(attrs={"placeholder": "alice,bob@example.com"})
    )

    def get_users(self):
        raw = self.cleaned_data["users"]
        parts = [p.strip() for p in raw.split(",") if p.strip()]
        found = []
        for p in parts:
            try:
                u = User.objects.get(username=p)
            except User.DoesNotExist:
                try:
                    u = User.objects.get(email=p)
                except User.DoesNotExist:
                    u = None
            if u:
                found.append(u)
        return found

class PublicLinkForm(forms.Form):
    enable = forms.BooleanField(required=False)
    expiry_hours = forms.IntegerField(required=False, min_value=1, max_value=24*365, help_text="Leave blank for no expiry.")
