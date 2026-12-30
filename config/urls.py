from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path, reverse_lazy

from messenger.accounts import register
from django.conf import settings
from django.conf.urls.static import static
FORM = "messenger/form.html"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("login/", auth.LoginView.as_view(template_name="messenger/login.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("register/", register, name="register"),
    path("reset/", auth.PasswordResetView.as_view(
        template_name=FORM, email_template_name="messenger/reset_email.txt",
        success_url=reverse_lazy("password_reset_done"),
        extra_context={"title": "Parolni tiklash", "button": "Havola yuborish"}), name="password_reset"),
    path("reset/sent/", auth.PasswordResetDoneView.as_view(
        template_name=FORM,
        extra_context={"title": "Email ro'yxatda bo'lsa, havola yuborildi"}), name="password_reset_done"),
    path("reset/<uidb64>/<token>/", auth.PasswordResetConfirmView.as_view(
        template_name=FORM, success_url=reverse_lazy("login"),
        extra_context={"title": "Yangi parol", "button": "Saqlash"}), name="password_reset_confirm"),
    path("choyxona/", include("places.urls")),
    path("", include("messenger.urls")),
    path("byudjet/", include("transparency.urls")),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)