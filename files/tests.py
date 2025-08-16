from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from .models import Document

class FileShareTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="u1", password="pass12345")
        self.client = Client()

    def test_login_required(self):
        resp = self.client.get(reverse("dashboard"))
        self.assertEqual(resp.status_code, 302)  # redirect to login

    def test_upload_and_download(self):
        self.client.login(username="u1", password="pass12345")
        data = {
            "title": "hello",
            "description": "world",
            "file": SimpleUploadedFile("hello.txt", b"hello world")
        }
        resp = self.client.post(reverse("upload"), data, follow=True)
        self.assertEqual(resp.status_code, 200)
        doc = Document.objects.get(title="hello")
        dl = self.client.get(reverse("download", args=[doc.pk]))
        self.assertEqual(dl.status_code, 200)
        self.assertEqual(b"".join(dl.streaming_content), b"hello world")

    def test_public_link(self):
        self.client.login(username="u1", password="pass12345")
        doc = Document.objects.create(owner=self.user, title="t", description="", file=SimpleUploadedFile("a.txt", b"x"))
        doc.enable_public_link(hours=1)
        resp = self.client.get(reverse("public_download", args=[doc.share_token]))
        self.assertEqual(resp.status_code, 200)
