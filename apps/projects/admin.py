from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Project


@admin.register(Project)
class ProjectAdmin(ModelAdmin):
    list_display = ('title', 'author', 'status', 'start_date', 'created_at')
    list_filter = ('status', 'start_date', 'created_at')
    search_fields = ('title', 'description', 'technologies')
    prepopulated_fields = {'slug': ('title',)}
    fieldsets = (
        ('Project Info', {'fields': ('title', 'slug', 'author')}),
        ('Description', {'fields': ('short_description', 'description')}),
        ('Details', {'fields': ('technologies', 'status', 'start_date', 'end_date')}),
        ('Links', {'fields': ('github_url', 'live_url')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    readonly_fields = ('created_at', 'updated_at')
