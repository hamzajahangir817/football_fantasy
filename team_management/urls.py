from django.urls import path
from .views import TeamDetailView

urlpatterns = [
    path("my-team-management/", TeamDetailView.as_view(), name="my-team-management"),
]