"""Settings package entrypoint.

Selects which settings module to expose as `portfolio_api.settings`.

By default the `dev` settings are used. Set the environment variable
`DJANGO_ENV=pro` to use the production overrides, or set
`DJANGO_SETTINGS_MODULE=portfolio_api.settings.pro` to explicitly load
the `pro` module.
"""
import os

env = os.environ.get('DJANGO_ENV', 'dev').lower()

if env == 'pro':
    from .pro import *  # noqa: F401,F403
else:
    from .dev import *  # noqa: F401,F403
