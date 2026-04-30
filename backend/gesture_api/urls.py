from django.urls import path
from . import views

urlpatterns = [
    path("log/",  views.log_gesture,   name="gesture-log"),
    path("list/", views.list_gestures, name="gesture-list"),
]