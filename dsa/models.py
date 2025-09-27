# leader/dsa/models.py

from django.db import models
from django.conf import settings
from django.utils import timezone

class Leaderboard(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, primary_key=True)
    
    # Points tracking
    daily_points = models.IntegerField(default=0)
    weekly_points = models.IntegerField(default=0)
    monthly_points = models.IntegerField(default=0)
    total_points = models.IntegerField(default=0)
    
    # Streak and activity tracking
    last_post_date = models.DateField(null=True, blank=True)
    consecutive_post_days = models.IntegerField(default=0)
    
    # Timestamps for resetting points
    daily_updated_at = models.DateTimeField(default=timezone.now)
    weekly_updated_at = models.DateTimeField(default=timezone.now)
    monthly_updated_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.email} - {self.total_points} points"

    class Meta:
        ordering = ['-total_points']