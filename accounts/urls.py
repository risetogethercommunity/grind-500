# leader/accounts/urls.py

from django.urls import path
from .views import (
    SignUpView, 
    CustomLoginView, 
    CustomLogoutView,
    ProfileView, 
    ProfileEditView, 
    CreatePostView,
    CustomPasswordChangeView,
    CustomPasswordResetView, 
    CustomPasswordResetDoneView,
    CustomPasswordResetConfirmView, 
    CustomPasswordResetCompleteView,
    PostUpdateView,
    PostDeleteView
)

urlpatterns = [
    # Authentication
    path('signup/', SignUpView.as_view(), name='signup'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    
    # Profile Management
    path('profile/', ProfileView.as_view(), name='profile'),
    path('profile/edit/', ProfileEditView.as_view(), name='edit_profile'),
    
    # Post Creation
    path('post/create/', CreatePostView.as_view(), name='create_post'),
    path('post/<int:pk>/edit/', PostUpdateView.as_view(), name='edit_post'),
    path('post/<int:pk>/delete/', PostDeleteView.as_view(), name='delete_post'),
    # Password Management
    path('profile/password-change/', CustomPasswordChangeView.as_view(), name='password_change'),
    path('password-reset/', CustomPasswordResetView.as_view(), name='password_reset'),
    path('password-reset/done/', CustomPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', CustomPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('reset/done/', CustomPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]