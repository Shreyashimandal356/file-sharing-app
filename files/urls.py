from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("upload/", views.upload, name="upload"),
    path("doc/<int:pk>/", views.detail, name="detail"),
    path("doc/<int:pk>/download/", views.download, name="download"),
    path("doc/<int:pk>/share/", views.share_users, name="share_users"),
    path("doc/<int:pk>/link/", views.share_link, name="share_link"),
    path("doc/<int:pk>/delete/", views.delete_doc, name="delete_doc"),
    path("s/<str:token>/", views.public_download, name="public_download"),
]
