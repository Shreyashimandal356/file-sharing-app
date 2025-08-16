from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.http import FileResponse, Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.conf import settings
from django.core.files.storage import default_storage
from django.utils.encoding import smart_str
import mimetypes
import os

from .forms import DocumentForm, ShareUsersForm, PublicLinkForm
from .models import Document

def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome! Your account was created.")
            return redirect("dashboard")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

@login_required
def dashboard(request):
    my_docs = Document.objects.filter(owner=request.user)
    shared_docs = Document.objects.filter(shared_with=request.user)
    return render(request, "files/dashboard.html", {"my_docs": my_docs, "shared_docs": shared_docs})

@login_required
def upload(request):
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            doc: Document = form.save(commit=False)
            doc.owner = request.user
            doc.size = doc.file.size
            doc.content_type = doc.file.content_type or mimetypes.guess_type(doc.file.name)[0] or ""
            doc.save()
            messages.success(request, "File uploaded.")
            return redirect("detail", pk=doc.pk)
    else:
        form = DocumentForm()
    return render(request, "files/upload.html", {"form": form})

def _can_access(user, doc: Document):
    if not user.is_authenticated:
        return False
    return user == doc.owner or doc.shared_with.filter(pk=user.pk).exists()

@login_required
def detail(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if not _can_access(request.user, doc):
        return HttpResponseForbidden("You don't have access to this document.")
    return render(request, "files/detail.html", {"doc": doc})

@login_required
def download(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if not _can_access(request.user, doc):
        return HttpResponseForbidden("You don't have access to this document.")
    if not doc.file:
        raise Http404("File not found")
    return _serve_protected(doc)

def _serve_protected(doc: Document):
    # Serve file through Django, not via direct MEDIA URL
    path = doc.file.name
    if not default_storage.exists(path):
        raise Http404("File not found.")
    f = default_storage.open(path, "rb")
    content_type = doc.content_type or mimetypes.guess_type(doc.file.name)[0] or "application/octet-stream"
    response = FileResponse(f, as_attachment=True, filename=os.path.basename(doc.file.name), content_type=content_type)
    response["Content-Length"] = str(doc.size or 0)
    return response

def _public_token_ok(doc: Document):
    if not doc.public_link_active():
        return False
    return True

def public_download(request, token: str):
    doc = get_object_or_404(Document, share_token=token)
    if not doc.public_link_active():
        raise Http404("Link invalid or expired.")
    return _serve_protected(doc)

@login_required
def share_users(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    if request.method == "POST":
        form = ShareUsersForm(request.POST)
        if form.is_valid():
            users = form.get_users()
            for u in users:
                doc.shared_with.add(u)
            messages.success(request, f"Shared with {len(users)} user(s).")
            return redirect("detail", pk=doc.pk)
    else:
        form = ShareUsersForm()
    return render(request, "files/share.html", {"doc": doc, "form": form})

@login_required
def share_link(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    default_expiry = getattr(settings, "DEFAULT_LINK_EXPIRY_HOURS", None)
    if request.method == "POST":
        form = PublicLinkForm(request.POST)
        if form.is_valid():
            enable = form.cleaned_data["enable"]
            expiry_hours = form.cleaned_data.get("expiry_hours") or default_expiry
            if enable:
                doc.enable_public_link(hours=expiry_hours)
                messages.success(request, "Public link enabled.")
            else:
                doc.disable_public_link()
                messages.success(request, "Public link disabled.")
            return redirect("detail", pk=doc.pk)
    else:
        form = PublicLinkForm(initial={"enable": doc.public_link_active()})
    return render(request, "files/share.html", {"doc": doc, "form": form, "link_mode": True})

@login_required
def delete_doc(request, pk):
    doc = get_object_or_404(Document, pk=pk, owner=request.user)
    if request.method == "POST":
        doc.file.delete(save=False)
        doc.delete()
        messages.success(request, "Document deleted.")
        return redirect("dashboard")
    return render(request, "files/detail.html", {"doc": doc, "confirm_delete": True})
