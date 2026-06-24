from django import template

register = template.Library()


@register.filter
def split(value, delimiter=","):
    if value is None:
        return []
    if not isinstance(value, str):
        value = str(value)
    return [item.strip() for item in value.split(delimiter) if item.strip()]


@register.filter
def absurl(field_or_url, request):
    """Build an absolute URL from an ImageField/FileField or a URL string.

    Usage:  {{ post.featured_image|absurl:request }}
    """
    if not field_or_url:
        return ''
    raw = field_or_url.url if hasattr(field_or_url, 'url') else str(field_or_url)
    return request.build_absolute_uri(raw)
