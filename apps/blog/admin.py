from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import BlogPost, BlogComment


@admin.register(BlogPost)
class BlogPostAdmin(ModelAdmin):
    list_display = ('title', 'author', 'status', 'created_at', 'published_at')
    list_filter = ('status', 'created_at', 'published_at')
    search_fields = ('title', 'content')
    prepopulated_fields = {'slug': ('title',)}
    date_hierarchy = 'created_at'
    fieldsets = (
        ('Post Info', {'fields': ('title', 'slug', 'author')}),
        ('Content', {'fields': ('excerpt', 'content', 'featured_image')}),
        ('Meta', {'fields': ('tags', 'status', 'published_at')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    readonly_fields = ('created_at', 'updated_at')


@admin.register(BlogComment)
class BlogCommentAdmin(ModelAdmin):
    list_display = ('author', 'post', 'is_approved', 'created_at')
    list_filter = ('is_approved', 'created_at')
    search_fields = ('author', 'email', 'content')
    readonly_fields = ('created_at',)
