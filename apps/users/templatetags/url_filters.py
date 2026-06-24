from django import template

register = template.Library()


@register.filter
def absurl(field_or_url, request):
    """
    Build an absolute URL from an ImageField / FileField or a plain URL string.

    Usage in templates:
        {% load url_filters %}
        {{ post.featured_image|absurl:request }}
        {{ some_url_string|absurl:request }}
    """
    if not field_or_url:
        return ''
    # ImageField / FileField — get the relative URL string
    raw = field_or_url.url if hasattr(field_or_url, 'url') else str(field_or_url)
    return request.build_absolute_uri(raw)
