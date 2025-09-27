# leader/accounts/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager

# --- 1. Custom User Manager ---
class CustomUserManager(BaseUserManager):
    """
    Custom user model manager where email is the unique identifier
    for authentication instead of usernames.
    """
    def create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('The Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save()
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
        return self.create_user(email, password, **extra_fields)

# --- 2. Updated CustomUser Model ---
class CustomUser(AbstractUser):
    # Remove username field, email is now the identifier
    username = None
    email = models.EmailField('email address', unique=True)
    
    bio = models.CharField(max_length=255, blank=True)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True, default='profile_pics/default.png')
    cover_photo = models.ImageField(upload_to='cover_photos/', blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = [] # No other fields are required for signup besides email and password

    objects = CustomUserManager()

    def __str__(self):
        return self.email

# --- 3. New Post Model ---
class Post(models.Model):
    # --- ADD THESE CHOICES ---
    DIFFICULTY_CHOICES = [
        ('EASY', 'Easy'),
        ('MEDIUM', 'Medium'),
        ('HARD', 'Hard'),
    ]
    # (LANGUAGE_CHOICES and TIME_COMPLEXITY_CHOICES remain the same)
    LANGUAGE_CHOICES = [
        ('PYTHON', 'Python'),
        ('CPP', 'C++'),
        ('JAVA', 'Java'),
    ]
    TIME_COMPLEXITY_CHOICES = [
        ('O(1)', 'O(1) - Constant'),
        ('O(log n)', 'O(log n) - Logarithmic'),
        ('O(n)', 'O(n) - Linear'),
        ('O(n log n)', 'O(n log n) - Log-Linear'),
        ('O(n^2)', 'O(n^2) - Quadratic'),
        ('O(n^3)', 'O(n^3) - Cubic'),
        ('O(2^n)', 'O(2^n) - Exponential'),
        ('O(n!)', 'O(n!) - Factorial'),
    ]

    author = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='posts')
    title = models.CharField(max_length=200)
    code_snippet = models.TextField()
    language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES)
    time_complexity = models.CharField(max_length=20, choices=TIME_COMPLEXITY_CHOICES)
    difficulty = models.CharField(max_length=10, choices=DIFFICULTY_CHOICES, default='MEDIUM')
    points_earned = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f'"{self.title}" by {self.author.email}'

    class Meta:
        ordering = ['-created_at']