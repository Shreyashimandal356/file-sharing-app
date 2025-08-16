from django.contrib import admin
from django.urls import path, include
from files import views as file_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),  # login/logout/password reset
    path("accounts/signup/", file_views.signup, name="signup"),
    path("", include("files.urls")),
]
