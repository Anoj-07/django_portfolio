from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import ContactMessage, Newsletter


@admin.register(ContactMessage)
class ContactMessageAdmin(ModelAdmin):
    list_display = ('name', 'email', 'subject', 'created_at', 'is_read', 'replied')
    list_filter = ('is_read', 'replied', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)
    fieldsets = (
        ('Contact Info', {'fields': ('name', 'email', 'phone')}),
        ('Message', {'fields': ('subject', 'message')}),
        ('Status', {'fields': ('is_read', 'replied')}),
        ('Timestamps', {'fields': ('created_at',)}),
    )
    actions = ['mark_as_read']

    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
    mark_as_read.short_description = "Mark selected messages as read"


@admin.register(Newsletter)
class NewsletterAdmin(ModelAdmin):
    list_display = ('email', 'subscribed', 'created_at')
    list_filter = ('subscribed', 'created_at')
    search_fields = ('email',)
    readonly_fields = ('created_at',)
