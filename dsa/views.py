# leader/dsa/views.py

from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Leaderboard

class LeaderboardView(LoginRequiredMixin, TemplateView):
    template_name = 'index.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # --- THIS IS THE FIX ---
        # We now explicitly order the queryset by 'total_points' in descending order.
        all_users = Leaderboard.objects.select_related('user').order_by('-total_points')
        
        # This logic now correctly receives the sorted list
        context['top_users'] = all_users[:3]
        context['other_users'] = all_users[3:]
        
        # The ranking calculation will now be correct because the list is sorted
        user_ids = [lb.user_id for lb in all_users]
        try:
            current_user_rank = user_ids.index(self.request.user.id) + 1
        except ValueError:
            current_user_rank = "-"
            
        context['current_user_rank'] = current_user_rank
        context['total_user_count'] = all_users.count()
        
        return context