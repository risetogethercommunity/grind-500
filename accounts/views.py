# leader/accounts/views.py

from django.shortcuts import render, redirect # Added redirect
from django.urls import reverse_lazy
from django.utils import timezone             # Added timezone
from django.contrib import messages           # Added messages
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView # Added DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin    # Added UserPassesTestMixin
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordChangeView,
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView
)
from .forms import CustomUserCreationForm, CustomUserChangeForm, EmailAuthenticationForm, PostForm
from .models import CustomUser, Post
from dsa.services import calculate_points_for_post, get_user_ranks_and_leaderboard

# --- Helper Function for Language Detection ---
def detect_language(code):
    cpp_keywords = ['#include', 'std::', 'cout', 'cin', 'int main']
    java_keywords = ['public class', 'System.out.println', 'import java.']
    python_keywords = ['def ', 'import ', 'print(', 'elif ']
    if any(kw in code for kw in cpp_keywords): return 'CPP'
    if any(kw in code for kw in java_keywords): return 'JAVA'
    if any(kw in code for kw in python_keywords): return 'PYTHON'
    return 'PYTHON'

# --- Auth Views ---
class SignUpView(CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'signup.html'

class CustomLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = EmailAuthenticationForm
    def get_success_url(self):
        return reverse_lazy('profile')
        
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')

# --- Profile and Post Views ---
class ProfileView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'profile.html' # CORRECTED from profile.html to user.html

    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        rank_data = get_user_ranks_and_leaderboard(self.request.user)
        context['post_form'] = PostForm()
        context['posts'] = self.object.posts.all()
        context['daily_rank'] = rank_data['daily_rank']
        context['weekly_rank'] = rank_data['weekly_rank']
        context['monthly_rank'] = rank_data['monthly_rank']
        context['leaderboard_data'] = rank_data['leaderboard_data']
        return context

class ProfileEditView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = CustomUserChangeForm
    template_name = 'edit-profile.html'
    success_url = reverse_lazy('profile')
    def get_object(self):
        return self.request.user

class CreatePostView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    success_url = reverse_lazy('profile')

    def dispatch(self, request, *args, **kwargs):
        today = timezone.now().date()
        post_count_today = Post.objects.filter(author=request.user, created_at__date=today).count()
        if post_count_today >= 3:
            messages.error(request, "You have reached your daily post limit of 3 posts.")
            return redirect('profile')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        post = form.save(commit=False)
        post.author = self.request.user
        code = form.cleaned_data['code_snippet']
        post.language = detect_language(code)
        post.save()
        calculate_points_for_post(self.request.user, post)
        return super().form_valid(form)

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'
    success_url = reverse_lazy('profile')

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('profile')
    
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

# --- Password Management Views ---
class CustomPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = 'password_change.html'
    success_url = reverse_lazy('profile')

class CustomPasswordResetView(PasswordResetView):
    template_name = 'password_reset.html'
    email_template_name = 'password_reset_email.html'
    success_url = reverse_lazy('password_reset_done')

class CustomPasswordResetDoneView(PasswordResetDoneView):
    template_name = 'password_reset_done.html'

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')

class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    template_name = 'password_reset_complete.html'