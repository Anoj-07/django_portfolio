from django.conf import settings


def site_settings(request):
    """Expose site-level settings to templates.

    Provides `SITE_URL` key (default '/').
    """
    return {
        'SITE_URL': getattr(settings, 'SITE_URL', '/')
    }
