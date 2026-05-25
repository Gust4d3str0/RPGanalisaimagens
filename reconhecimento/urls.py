from django.urls import path
from .views import HealthView, ReconhecerImagemView, FeedbackImagemView

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("reconhecer/", ReconhecerImagemView.as_view(), name="reconhecer-imagem"),
    path("feedback/", FeedbackImagemView.as_view(), name="feedback-imagem"),
]
