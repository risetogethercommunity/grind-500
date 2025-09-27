# leader/dsa/urls.py

from django.urls import path
from .views import LeaderboardView

app_name = 'dsa'

urlpatterns = [
    path('', LeaderboardView.as_view(), name='leaderboard'),
]