from django import template

register = template.Library()

@register.filter
def split(value, delimiter=","):
    if value is None:
        return []
    if not isinstance(value, str):
        value = str(value)
    return [item.strip() for item in value.split(delimiter) if item.strip()]
