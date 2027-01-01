
"""
Production settings for Django deployment on Vercel.

Required environment variables:

DJANGO_ENV=pro
DJANGO_SECRET_KEY=your-strong-secret-key
DATABASE_URL=your-neon-postgresql-connection-string

Optional environment variables:

DJANGO_ALLOWED_HOSTS=your-project.vercel.app
CSRF_TRUSTED_ORIGINS=https://your-project.vercel.app
ADMIN_URL=your-secret-admin-path/
"""

from .base import *

import os
import dj_database_url
from django.core.exceptions import ImproperlyConfigured


# ============================================================
# CORE SETTINGS
# ============================================================

DEBUG = False

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]

# The fallback key in base.py is in the repository. Anyone who has it could forge
# sessions, so refuse to start with it.
if SECRET_KEY.startswith("django-insecure"):
    raise ImproperlyConfigured("Set DJANGO_SECRET_KEY to a new, private value.")


# ============================================================
# ALLOWED HOSTS
# ============================================================

ALLOWED_HOSTS = [
    "anojrawal.com.np",
    "www.anojrawal.com.np",
    "anojrawal07.vercel.app",
]

# Additional domains from environment variables
ALLOWED_HOSTS += [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS", ""
    ).split(",")
    if host.strip()
]

# Automatically allow Vercel deployment domains
for variable in [
    "VERCEL_URL",
    "VERCEL_PROJECT_PRODUCTION_URL",
]:
    domain = os.environ.get(variable)

    if domain:
        ALLOWED_HOSTS.append(domain)

# Remove duplicates
ALLOWED_HOSTS = list(set(ALLOWED_HOSTS))


# ============================================================
# CSRF TRUSTED ORIGINS
# ============================================================

CSRF_TRUSTED_ORIGINS = [
    "https://anojrawal.com.np",
    "https://www.anojrawal.com.np",
]

CSRF_TRUSTED_ORIGINS += [
    origin.strip()
    for origin in os.environ.get(
        "CSRF_TRUSTED_ORIGINS", ""
    ).split(",")
    if origin.strip()
]

CSRF_TRUSTED_ORIGINS = list(
    set(CSRF_TRUSTED_ORIGINS)
)


# ============================================================
# HTTPS / SSL SECURITY
# ============================================================

SECURE_PROXY_SSL_HEADER = (
    "HTTP_X_FORWARDED_PROTO",
    "https",
)

SECURE_SSL_REDIRECT = True

SECURE_HSTS_SECONDS = 31536000

SECURE_HSTS_INCLUDE_SUBDOMAINS = True

SECURE_HSTS_PRELOAD = True

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = (
    "strict-origin-when-cross-origin"
)

X_FRAME_OPTIONS = "DENY"


# ============================================================
# SESSION COOKIE SECURITY
# ============================================================

SESSION_COOKIE_SECURE = True

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

SESSION_COOKIE_NAME = "sid"

SESSION_COOKIE_AGE = 60 * 60 * 24  # sign in again after a day


# ============================================================
# CSRF COOKIE SECURITY
# ============================================================

CSRF_COOKIE_SECURE = True

CSRF_COOKIE_HTTPONLY = True

CSRF_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_NAME = "csrftoken"


# ============================================================
# DATABASE - NEON POSTGRESQL
# ============================================================

DATABASE_URL = os.environ.get("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError(
        "DATABASE_URL is missing from environment variables."
    )

DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=0,
        conn_health_checks=True,
        ssl_require=True,
    )
}


# ============================================================
# CACHE
# ============================================================

# LocMemCache is suitable for basic caching in serverless
# environments, but is not shared between Vercel instances.

CACHES = {
    "default": {
        "BACKEND": (
            "django.core.cache.backends.locmem.LocMemCache"
        ),
        "LOCATION": "django-portfolio-cache",
        "TIMEOUT": 3600,
        "OPTIONS": {
            "MAX_ENTRIES": 1000,
        },
    }
}


# ============================================================
# STATIC FILES - WHITENOISE
# ============================================================

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"

# Puts a fingerprint in each file name, so browsers load new styles right after a
# deploy instead of an old saved copy. (STATICFILES_STORAGE, used here before, has
# been ignored since Django 5.1.)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}

# If a file is missing from the list, use its plain name rather than failing the page.
WHITENOISE_MANIFEST_STRICT = False


# ============================================================
# MEDIA FILES
# ============================================================

# Vercel serverless filesystem is not persistent.
# Use Cloudinary or AWS S3 for persistent media uploads.


# ============================================================
# PRODUCTION LOGGING
# ============================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "formatters": {
        "verbose": {
            "format": (
                "%(asctime)s [%(levelname)s] "
                "%(name)s: %(message)s"
            ),
        },
    },

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },

    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },

        "portfolio": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
