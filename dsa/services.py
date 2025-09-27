# leader/dsa/services.py

from django.utils import timezone
from datetime import date, timedelta
from .models import Leaderboard

def calculate_points_for_post(user, post, is_new_post=True):
    """
    Calculates points for a post's content.
    Does NOT include daily/streak bonuses.
    """
    points = 0
    if post.difficulty == 'EASY': points += 2
    elif post.difficulty == 'MEDIUM': points += 5
    elif post.difficulty == 'HARD': points += 10
        
    best = {'O(1)': 10, 'O(log n)': 9}
    mid = {'O(n)': 5, 'O(n log n)': 6, 'O(n^2)': 7}
    worst = {'O(n^3)': 3, 'O(2^n)': 2, 'O(n!)': 1}
    
    points += best.get(post.time_complexity, 0)
    points += mid.get(post.time_complexity, 0)
    points += worst.get(post.time_complexity, 0)

    # If it's a new post, we add the one-time daily activity and streak bonuses
    if is_new_post:
        leaderboard, _ = Leaderboard.objects.get_or_create(user=user)
        today = date.today()
        if leaderboard.last_post_date != today:
            points += 2 # Daily activity bonus
            
            if leaderboard.last_post_date == today - timedelta(days=1):
                leaderboard.consecutive_post_days += 1
            else:
                leaderboard.consecutive_post_days = 1
                
            leaderboard.last_post_date = today
            
            streak_bonuses = {7: 5, 15: 10, 30: 20, 60: 30, 90: 50}
            points += streak_bonuses.get(leaderboard.consecutive_post_days, 0)
            leaderboard.save()

    # Save the calculated points to the post itself
    post.points_earned = points
    post.save()

    # Update the user's total points
    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)
    leaderboard.daily_points += points
    leaderboard.weekly_points += points
    leaderboard.monthly_points += points
    leaderboard.total_points += points
    leaderboard.save()


def handle_post_update(user, post):
    """
    Handles point changes when a post is updated.
    """
    old_points = post.points_earned
    
    # Recalculate points for the post's content only (no new activity/streak points)
    # The calculate_points_for_post function will save the new points to the post.
    calculate_points_for_post(user, post, is_new_post=False)
    
    # Get the new points value from the updated post
    new_points = post.points_earned
    point_difference = new_points - old_points
    
    # Update leaderboard totals with the difference
    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)
    leaderboard.daily_points += point_difference
    leaderboard.weekly_points += point_difference
    leaderboard.monthly_points += point_difference
    leaderboard.total_points += point_difference
    leaderboard.save()


def handle_post_delete(user, post):
    """
    Handles point changes when a post is deleted.
    """
    points_to_subtract = post.points_earned
    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)
    
    leaderboard.daily_points -= points_to_subtract
    leaderboard.weekly_points -= points_to_subtract
    leaderboard.monthly_points -= points_to_subtract
    leaderboard.total_points -= points_to_subtract
    leaderboard.save()


def get_user_ranks_and_leaderboard(user):
    # This function remains correct and does not need changes.
    # ... (rest of the function) ...
    now = timezone.now()
    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)

    if leaderboard.daily_updated_at.date() < now.date():
        leaderboard.daily_points = 0
        leaderboard.daily_updated_at = now
        leaderboard.save()

    start_of_week = now.date() - timedelta(days=now.weekday())
    if leaderboard.weekly_updated_at.date() < start_of_week:
        leaderboard.weekly_points = 0
        leaderboard.weekly_updated_at = now
        leaderboard.save()
        
    if leaderboard.monthly_updated_at.month < now.month or leaderboard.monthly_updated_at.year < now.year:
        leaderboard.monthly_points = 0
        leaderboard.monthly_updated_at = now
        leaderboard.save()

    daily_leaderboard = list(Leaderboard.objects.order_by('-daily_points', '-total_points').values_list('user_id', flat=True))
    weekly_leaderboard = list(Leaderboard.objects.order_by('-weekly_points', '-total_points').values_list('user_id', flat=True))
    monthly_leaderboard = list(Leaderboard.objects.order_by('-monthly_points', '-total_points').values_list('user_id', flat=True))
    
    try: daily_rank = daily_leaderboard.index(user.id) + 1
    except ValueError: daily_rank = '-'
    try: weekly_rank = weekly_leaderboard.index(user.id) + 1
    except ValueError: weekly_rank = '-'
    try: monthly_rank = monthly_leaderboard.index(user.id) + 1
    except ValueError: monthly_rank = '-'
    
    full_leaderboard_data = Leaderboard.objects.select_related('user').order_by('-total_points')
    return {
        'daily_rank': daily_rank,
        'weekly_rank': weekly_rank,
        'monthly_rank': monthly_rank,
        'leaderboard_data': full_leaderboard_data
    }