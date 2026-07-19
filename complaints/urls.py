from django.urls import path
from . import views

urlpatterns = [
    path("", views.complaint_list, name="complaint_list"),
    path("submit/", views.submit_complaint, name="submit_complaint"),
    path("<uuid:pk>/", views.complaint_detail, name="complaint_detail"),
]
