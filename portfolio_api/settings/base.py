"""Base settings for the project.

This file contains common settings shared by `dev` and `pro`.
"""
from pathlib import Path
import os

from django.utils.csp import CSP

from .unfold import UNFOLD  # noqa: F401  the admin theme and sidebar

NPM_BIN_PATH = os.environ.get('NPM_BIN_PATH', '/home/anojrawal/.nvm/versions/node/v22.22.1/bin/npm')

# Build paths inside the project like this: BASE_DIR / 'subdir'.
# NOTE: base.py is located at portfolio_api/portfolio_api/settings/base.py
# so move three parents up to reach the project root.
BASE_DIR = Path(__file__).resolve().parent.parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.0/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'django-insecure-3^7h6l+f+h(!j^4(s!)7n5!j60#s98^d@$_tf35_isnm1y+vol')

# Public site URL used across templates (override in environment for production)
SITE_URL = os.environ.get('SITE_URL', '/')


# Application definition

INSTALLED_APPS = [
    'unfold',
    'unfold.contrib.filters',
    'unfold.contrib.forms',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    'tailwind',
    'themes',
    'django_cotton',
    'labb',

    'apps.users',
    'apps.blog',
    'apps.contact',
    'apps.projects',
    'apps.resume',
    'apps.chatbot',
    'apps.security',
]

# LocMemCache: per-process, resets on restart — fine for dev and single-worker deploys.
# Overridden to DatabaseCache in pro.py for persistence across restarts.
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'portfolio-ratelimit',
    }
}

# django-ratelimit: use IP address as the default key
RATELIMIT_USE_CACHE = 'default'

# Chatbot. Without a key it still works, by quoting matching content.
GROQ_API_KEY = os.environ.get('GROQ_API_KEY', '')
CHATBOT_MODEL = os.environ.get('CHATBOT_MODEL', 'openai/gpt-oss-120b')
# AI answers per day, for the whole site and for each visitor.
CHATBOT_DAILY_LIMIT = int(os.environ.get('CHATBOT_DAILY_LIMIT', 100))
CHATBOT_VISITOR_LIMIT = int(os.environ.get('CHATBOT_VISITOR_LIMIT', 20))

# Browsers only run and load what is listed here, so injected scripts do nothing.
# If uploads move to another host (Cloudinary, S3), add that host to img-src.
SECURE_CSP = {
    'default-src': [CSP.SELF],
    'script-src': [CSP.SELF, CSP.NONCE],
    'style-src': [CSP.SELF, 'https://fonts.googleapis.com'],
    'font-src': ['https://fonts.gstatic.com'],
    'img-src': [CSP.SELF, 'data:'],
    'object-src': [CSP.NONE],
    'base-uri': [CSP.SELF],
    'form-action': [CSP.SELF],
    'frame-ancestors': [CSP.NONE],
}

LOGIN_URL = 'admin:login'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # must be directly after SecurityMiddleware
    'django.middleware.csp.ContentSecurityPolicyMiddleware',
    'django.middleware.gzip.GZipMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'apps.security.middleware.SecurityMiddleware',
]

ROOT_URLCONF = 'portfolio_api.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',

        'DIRS': [BASE_DIR / 'templates'],

        'APP_DIRS': True,

        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.csp',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'portfolio_api.context_processors.site_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'portfolio_api.wsgi.application'


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {'min_length': 12},
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.0/topics/i18n/

LANGUAGE_CODE = 'en-us'

TIME_ZONE = 'UTC'

USE_I18N = True

USE_TZ = True

TAILWIND_APP_NAME = 'themes'


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.0/howto/static-files/

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# Ensure logs directory exists
LOGS_ROOT = BASE_DIR / 'logs'
try:
    LOGS_ROOT.mkdir(exist_ok=True)
except Exception:
    # best-effort; if creation fails, handlers will still try to write
    pass

# Logging configuration: console + rotating file handler
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
        'simple': {
            'format': '[%(levelname)s] %(message)s'
        },
    },
    'handlers': {
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
        'file': {
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': str(LOGS_ROOT / 'portfolio.log'),
            'maxBytes': 10 * 1024 * 1024,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': True,
        },
        'portfolio': {
            'handlers': ['console', 'file'],
            'level': 'DEBUG',
            'propagate': False,
        },
    }
}
