from django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from .models import Project, ProjectImage


class ProjectImageInline(TabularInline):
    model = ProjectImage
    extra = 1


@admin.register(Project)
class ProjectAdmin(ModelAdmin):
    list_display = ('title', 'author', 'status', 'start_date', 'created_at')
    list_filter = ('status', 'start_date', 'created_at')
    search_fields = ('title', 'description', 'technologies')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [ProjectImageInline]
    fieldsets = (
        ('Project Info', {'fields': ('title', 'slug', 'author')}),
        ('Description', {'fields': ('short_description', 'description')}),
        ('Images', {'fields': ('thumbnail', 'featured_image')}),
        ('Details', {'fields': ('technologies', 'status', 'start_date', 'end_date')}),
        ('Links', {'fields': ('github_url', 'live_url')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(ProjectImage)
class ProjectImageAdmin(ModelAdmin):
    list_display = ('project', 'caption', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('project__title', 'caption')
