from django.conf import settings


def site_settings(request):
    """Expose site-level settings to templates."""
    site_url = getattr(settings, 'SITE_URL', None)
    if not site_url or site_url == '/':
        # Build from request so it's correct on every environment
        site_url = request.build_absolute_uri('/').rstrip('/')
    return {
        'SITE_URL': site_url,
    }
