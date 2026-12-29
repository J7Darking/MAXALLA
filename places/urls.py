from django.urls import path
from . import news, views

urlpatterns = [
    path("", views.index, name="places"),
    path("elonlar/", news.news, name="news"),
    path("<int:pk>/", views.detail, name="choyxona"),
    path("bron/<int:pk>/<str:status>/", views.decide, name="decide"),
]
