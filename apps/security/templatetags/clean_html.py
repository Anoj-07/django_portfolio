import nh3
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def clean_html(value):
    """Show HTML written in the admin, minus scripts, event handlers and the like."""
    return mark_safe(nh3.clean(value or ''))
