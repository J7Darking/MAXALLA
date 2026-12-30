from . import appeals
from django.urls import path
from . import news, views

urlpatterns = [
    path("murojaat/", appeals.appeals, name="appeals"),
    path("murojaat/fayl/<int:appeal_id>/", appeals.appeal_file, name="appeal_file"),
    path("", views.index, name="places"),
    path("elonlar/", news.news, name="news"),
    path("elonlar/fayl/<int:pk>/", news.announcement_file, name="announcement_file"),
    path("<int:pk>/", views.detail, name="choyxona"),
    path("bron/<int:pk>/<str:status>/", views.decide, name="decide"),
]
