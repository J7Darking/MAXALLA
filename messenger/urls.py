from django.urls import path
from . import views

urlpatterns = [
    path("", views.chat_list, name="chat_list"),
    path("chat/<int:user_id>/", views.chat, name="chat"),
    path("fayl/<int:message_id>/", views.chat_file, name="chat_file"),
]
