# leader/accounts/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Post
from .forms import CustomUserCreationForm, CustomUserChangeForm

class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ['email', 'first_name', 'last_name', 'is_staff']
    
    # --- THIS IS THE FIX ---
    # We must override the default ordering because 'username' does not exist.
    ordering = ('email',) 
    
    fieldsets = UserAdmin.fieldsets + (
        (None, {'fields': ('bio', 'profile_picture', 'cover_photo')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (None, {'fields': ('email', 'first_name', 'last_name')}),
    )

class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'language', 'time_complexity', 'created_at')
    list_filter = ('language', 'time_complexity', 'author')
    search_fields = ('title', 'code_snippet')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Post, PostAdmin)