from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Education, Experience


class EntryAdmin(ModelAdmin):
    list_editable = ('is_published',)
    list_filter = ('is_published',)
    list_fullwidth = True
    warn_unsaved_form = True
    shared_fieldsets = (
        ('Dates', {'fields': (('start_date', 'end_date'),)}),
        ('Details', {'fields': ('location', 'description', 'is_published')}),
    )


@admin.register(Experience)
class ExperienceAdmin(EntryAdmin):
    list_display = ('role', 'company', 'employment_type', 'start_date', 'end_date', 'is_published')
    list_filter = ('is_published', 'employment_type')
    search_fields = ('role', 'company', 'description')
    fieldsets = (
        ('Job', {'fields': ('role', ('company', 'company_url'), 'employment_type')}),
        *EntryAdmin.shared_fieldsets,
    )


@admin.register(Education)
class EducationAdmin(EntryAdmin):
    list_display = ('degree', 'institution', 'start_date', 'end_date', 'is_published')
    search_fields = ('degree', 'institution', 'description')
    fieldsets = (
        ('Course', {'fields': ('degree', ('institution', 'institution_url'), 'grade')}),
        *EntryAdmin.shared_fieldsets,
    )
