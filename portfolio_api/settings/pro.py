"""Production settings for Render deployment.

Set these environment variables in Render's dashboard:
  DJANGO_ENV=pro
  DJANGO_SECRET_KEY=<generate a strong random key>
  DJANGO_ALLOWED_HOSTS=your-app.onrender.com
  CSRF_TRUSTED_ORIGINS=https://your-app.onrender.com
  DATABASE_URL=<Render PostgreSQL connection string>
  ADMIN_URL=<secret-path>/  e.g.  mypanel2025/
"""
from .base import *
import os
import dj_database_url

# ── Core ──────────────────────────────────────────────────────────────────────
DEBUG = False

SECRET_KEY = os.environ['DJANGO_SECRET_KEY']  # fail hard if missing

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',')
    if h.strip()
]

# ── HTTPS / SSL ───────────────────────────────────────────────────────────────
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True

# Tell browsers to only ever talk to this site over HTTPS for 1 year
SECURE_HSTS_SECONDS = 31_536_000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# ── Cookies ───────────────────────────────────────────────────────────────────
SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_NAME = 'sid'          # hide that it's Django

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_NAME = 'csrftoken'

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get('CSRF_TRUSTED_ORIGINS', '').split(',')
    if o.strip()
]

# ── Response headers ──────────────────────────────────────────────────────────
X_FRAME_OPTIONS = 'DENY'
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = 'strict-origin-when-cross-origin'

# ── Database (PostgreSQL via Render) ──────────────────────────────────────────
# Render injects DATABASE_URL automatically when you attach a Postgres database.
# Fail loudly if it's missing — never silently fall back to SQLite in production.
DATABASES = {
    'default': dj_database_url.parse(
        os.environ['DATABASE_URL'],   # KeyError = missing var = deploy fails fast
        conn_max_age=600,             # keep connections alive across requests
        conn_health_checks=True,      # drop stale connections automatically
        ssl_require=True,             # Render Postgres requires SSL
    )
}

# ── Cache (DatabaseCache — persists rate-limit counters across restarts) ─────
# Run `python manage.py createcachetable` once after first deploy (in render.yaml).
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.db.DatabaseCache',
        'LOCATION': 'django_cache',
        'TIMEOUT': 3600,
        'OPTIONS': {'MAX_ENTRIES': 5000},
    }
}

# ── Static files via WhiteNoise ───────────────────────────────────────────────
# STATIC_ROOT is set in base.py; WhiteNoise middleware is already first in MIDDLEWARE.
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# ── Media files ───────────────────────────────────────────────────────────────
# Render's free tier has ephemeral disk — uploads are lost on redeploy.
# Point MEDIA_URL/ROOT at a persistent volume or use an external service
# (e.g. Cloudinary, AWS S3) for user-uploaded files.
# For a read-only portfolio this is usually fine as-is.

# ── Logging: console only (Render captures stdout) ───────────────────────────
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'level': 'WARNING',
            'propagate': False,
        },
        'portfolio': {
            'handlers': ['console'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
