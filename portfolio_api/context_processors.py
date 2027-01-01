from django.conf import settings
from django.contrib.auth.models import User
from django.utils.functional import SimpleLazyObject


def _get_site_profile():
    """Profile of the person this site is about (same rule as the home page)."""
    active = User.objects.filter(is_active=True).select_related('profile')
    owner = active.filter(username__iexact='anojrawal').first() or active.first()
    return getattr(owner, 'profile', None)


def site_settings(request):
    """Expose site-level settings to templates."""
    site_url = getattr(settings, 'SITE_URL', None)
    if not site_url or site_url == '/':
        # Build from request so it's correct on every environment
        site_url = request.build_absolute_uri('/').rstrip('/')
    # Lazy, so pages that don't use these (the admin) never run the query.
    profile = SimpleLazyObject(_get_site_profile)
    return {
        'SITE_URL': site_url,
        'site_profile': profile,
        'site_name': SimpleLazyObject(lambda: getattr(profile, 'display_name', '') or 'Anoj Rawal'),
    }
