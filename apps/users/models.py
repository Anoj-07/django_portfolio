import re

from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    display_name = models.CharField(
        max_length=150,
        blank=True,
        help_text="Display name shown on the homepage"
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', default='avatars/default.jpg')
    phone = models.CharField(max_length=20, blank=True)
    location = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    experience_years = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "User Profiles"
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    @property
    def skill_list(self):
        if not self.skills:
            return []
        # Accept commas or one-per-line, with or without pasted bullet points.
        skills = (skill.strip(' \t•-') for skill in re.split(r'[,\r\n]+', self.skills))
        return [skill for skill in skills if skill]
    
    def save(self, *args, **kwargs):
        if not self.pk:
            super().save(*args, **kwargs)
        else:
            super().save(*args, **kwargs)
