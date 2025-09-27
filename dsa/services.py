# leader/dsa/services.py

from django.utils import timezone
from datetime import date, timedelta
from .models import Leaderboard

def calculate_points_for_post(user, post):

    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)
    
    points_earned = 0
    
    # --- 1. Base points for posting ---
    points_earned += 1
    
    # --- 2. Difficulty Level Points ---
    if post.difficulty == 'EASY':
        points_earned += 2
    elif post.difficulty == 'MEDIUM':
        points_earned += 5
    elif post.difficulty == 'HARD':
        points_earned += 10
        
    # --- 3. Time Complexity Points ---
    best_complexities = ['O(1)', 'O(log n)']
    mid_complexities = ['O(n)', 'O(n log n)', 'O(n^2)']
    worst_complexities = ['O(n^3)', 'O(2^n)', 'O(n!)']
    
    if post.time_complexity in best_complexities:
        points_earned += (10 if post.time_complexity == 'O(1)' else 9)
    elif post.time_complexity in mid_complexities:
        mapping = {'O(n)': 5, 'O(n log n)': 6, 'O(n^2)': 7}
        points_earned += mapping.get(post.time_complexity, 0)
    elif post.time_complexity in worst_complexities:
        mapping = {'O(n^3)': 3, 'O(2^n)': 2, 'O(n!)': 1}
        points_earned += mapping.get(post.time_complexity, 0)

    # --- 4. Streak Bonus Points ---
    today = date.today()
    if leaderboard.last_post_date:
        if leaderboard.last_post_date == today - timedelta(days=1):
            leaderboard.consecutive_post_days += 1
        elif leaderboard.last_post_date < today - timedelta(days=1):
            leaderboard.consecutive_post_days = 1 # Streak is broken, reset to 1
    else:
        leaderboard.consecutive_post_days = 1 # First post ever
        
    leaderboard.last_post_date = today
    
    streak_bonuses = {7: 5, 15: 10, 30: 20, 60: 30, 90: 50}
    if leaderboard.consecutive_post_days in streak_bonuses:
        points_earned += streak_bonuses[leaderboard.consecutive_post_days]

    # --- 5. CRITICAL UPDATE: Save the final score to the Post model ---
    post.points_earned = points_earned
    post.save() # This saves the points value on the post object itself

    # --- 6. Update Leaderboard Totals ---
    leaderboard.daily_points += points_earned
    leaderboard.weekly_points += points_earned
    leaderboard.monthly_points += points_earned
    leaderboard.total_points += points_earned
    
    # Update timestamps
    leaderboard.daily_updated_at = timezone.now()
    leaderboard.weekly_updated_at = timezone.now()
    leaderboard.monthly_updated_at = timezone.now()
    
    leaderboard.save() # This saves the updated leaderboard totals


def get_user_ranks_and_leaderboard(user):
    """
    Checks if points need resetting, resets them if necessary,
    and returns the user's ranks and the overall leaderboard data.
    """
    now = timezone.now()
    leaderboard, _ = Leaderboard.objects.get_or_create(user=user)

    # Reset daily points if the last update was before today
    if leaderboard.daily_updated_at.date() < now.date():
        Leaderboard.objects.filter(pk=leaderboard.pk).update(daily_points=0)

    # Reset weekly points if the last update was before the start of this week
    start_of_week = now.date() - timedelta(days=now.weekday())
    if leaderboard.weekly_updated_at.date() < start_of_week:
        Leaderboard.objects.filter(pk=leaderboard.pk).update(weekly_points=0)
        
    # Reset monthly points if the last update was in a previous month
    if leaderboard.monthly_updated_at.month < now.month or leaderboard.monthly_updated_at.year < now.year:
        Leaderboard.objects.filter(pk=leaderboard.pk).update(monthly_points=0)

    # Fetch all leaderboards after potential resets, ordered by different criteria
    daily_leaderboard = list(Leaderboard.objects.order_by('-daily_points', '-total_points').values_list('user_id', flat=True))
    weekly_leaderboard = list(Leaderboard.objects.order_by('-weekly_points', '-total_points').values_list('user_id', flat=True))
    monthly_leaderboard = list(Leaderboard.objects.order_by('-monthly_points', '-total_points').values_list('user_id', flat=True))
    
    # Calculate ranks (index + 1)
    try: daily_rank = daily_leaderboard.index(user.id) + 1
    except ValueError: daily_rank = '-'

    try: weekly_rank = weekly_leaderboard.index(user.id) + 1
    except ValueError: weekly_rank = '-'
        
    try: monthly_rank = monthly_leaderboard.index(user.id) + 1
    except ValueError: monthly_rank = '-'

    # Fetch the full leaderboard data for display
    full_leaderboard_data = Leaderboard.objects.select_related('user').order_by('-total_points')

    return {
        'daily_rank': daily_rank,
        'weekly_rank': weekly_rank,
        'monthly_rank': monthly_rank,
        'leaderboard_data': full_leaderboard_data
    }