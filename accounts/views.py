# leader/accounts/views.py

from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.contrib import messages
from django.views.generic import CreateView, DetailView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth.views import (
    LoginView, LogoutView, PasswordChangeView,
    PasswordResetView, PasswordResetDoneView,
    PasswordResetConfirmView, PasswordResetCompleteView
)
from .forms import CustomUserCreationForm, CustomUserChangeForm, EmailAuthenticationForm, PostForm
from .models import CustomUser, Post
from dsa.services import (
    calculate_points_for_post, 
    get_user_ranks_and_leaderboard,
    handle_post_update,
    handle_post_delete
)

# --- Helper Function for Language Detection ---
def detect_language(code):
    cpp_keywords = ['#include', 'std::', 'cout', 'cin', 'int main']
    java_keywords = ['public class', 'System.out.println', 'import java.']
    python_keywords = ['def ', 'import ', 'print(', 'elif ']
    if any(kw in code for kw in cpp_keywords): return 'CPP'
    if any(kw in code for kw in java_keywords): return 'JAVA'
    if any(kw in code for kw in python_keywords): return 'PYTHON'
    return 'PYTHON'

# --- Auth Views (Unchanged) ---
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
    template_name = 'profile.html'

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

# --- CORRECTED CreatePostView ---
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
        # Assign the author and language BEFORE the main save
        form.instance.author = self.request.user
        form.instance.language = detect_language(form.cleaned_data['code_snippet'])
        
        # Now, call the parent's form_valid. This will save the object
        # and return the correct HttpResponseRedirect.
        response = super().form_valid(form)
        
        # After the super call, the new post is available as `self.object`
        # Now we can safely call our point calculation service.
        calculate_points_for_post(self.request.user, self.object)
        
        return response

class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'post_edit.html'
    success_url = reverse_lazy('profile')

    def form_valid(self, form):
        post = form.save(commit=False)
        handle_post_update(self.request.user, post)
        return redirect(self.get_success_url())

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'post_confirm_delete.html'
    success_url = reverse_lazy('profile')
    
    def form_valid(self, form):
        post = self.get_object()
        handle_post_delete(self.request.user, post)
        messages.success(self.request, f"Successfully deleted the post titled '{post.title}'.")
        return super().form_valid(form)
        
    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

# --- Password Management Views (Unchanged) ---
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