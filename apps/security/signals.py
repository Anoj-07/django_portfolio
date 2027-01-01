"""Record logins, and count failures so the middleware can stop password guessing."""
import logging

from django.contrib.auth.signals import user_logged_in, user_login_failed
from django.dispatch import receiver

from .limits import allow, client_ip
from .middleware import LOGIN_FAILURES

logger = logging.getLogger('portfolio.security')


@receiver(user_logged_in)
def log_login(sender, request, user, **kwargs):
    logger.info('Login: user %s from %s', user.pk, client_ip(request))


@receiver(user_login_failed)
def log_failed_login(sender, credentials, request=None, **kwargs):
    if request is None:
        return
    # The typed username is left out: people sometimes type their password there.
    logger.warning('Failed login from %s', client_ip(request))
    allow(request, *LOGIN_FAILURES)
