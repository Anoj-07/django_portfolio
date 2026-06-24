from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(ModelAdmin):
    list_display = ('user', 'location', 'experience_years', 'created_at')
    list_filter = ('created_at', 'experience_years')
    search_fields = ('user__username', 'user__email', 'location', 'skills')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('User', {'fields': ('user',)}),
        ('Personal Info', {'fields': ('bio', 'avatar', 'phone', 'location')}),
        ('Public Profile', {'fields': ('display_name',)}),
        ('Professional', {'fields': ('experience_years', 'skills')}),
        ('Social Links', {'fields': ('website', 'github_url', 'linkedin_url', 'twitter_url')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
