"""Rate limits stored in the database.

An in-memory counter would not work in production: every serverless instance on
Vercel has its own memory, so each one would start again from zero.
"""
import datetime
import logging

from django.db.models import F, Sum
from django.utils import timezone
from django.utils.crypto import salted_hmac

from .models import RequestCount

logger = logging.getLogger('portfolio.security')

MINUTE = 60
HOUR = 60 * MINUTE
DAY = 24 * HOUR


def client_ip(request):
    # Our host adds the last address itself, so a visitor can't fake that one.
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[-1].strip()
    return forwarded or request.META.get('REMOTE_ADDR', '')


def _visitor(request):
    return salted_hmac('security.visitor', client_ip(request)).hexdigest()


def _window(seconds):
    now = int(timezone.now().timestamp())
    return datetime.datetime.fromtimestamp(now - now % seconds, tz=datetime.UTC)


def is_limited(request, scope, limit, seconds):
    """Whether this visitor has used up the limit, without counting anything."""
    return RequestCount.objects.filter(
        scope=scope, visitor=_visitor(request), window=_window(seconds), count__gte=limit,
    ).exists()


def allow(request, scope, limit, seconds, site_limit=None):
    """Count one action. Returns False, counting nothing, once a limit is reached."""
    window = _window(seconds)
    if site_limit is not None:
        total = RequestCount.objects.filter(scope=scope, window=window).aggregate(n=Sum('count'))['n'] or 0
        if total >= site_limit:
            logger.warning('Site-wide limit reached: %s', scope)
            return False

    row, created = RequestCount.objects.get_or_create(scope=scope, visitor=_visitor(request), window=window)
    if created:
        RequestCount.objects.filter(window__lt=timezone.now() - datetime.timedelta(days=2)).delete()
    # Check and add in one query, so simultaneous requests can't slip past the limit.
    allowed = RequestCount.objects.filter(pk=row.pk, count__lt=limit).update(count=F('count') + 1)
    if not allowed:
        logger.warning('Visitor limit reached: %s from %s', scope, client_ip(request))
    return bool(allowed)
