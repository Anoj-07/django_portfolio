"""Base settings for the project.

This file contains common settings shared by `dev` and `pro`.
"""
from pathlib import Path
import os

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
]

UNFOLD = {
    "SITE_TITLE": "Portfolio Admin",
    "SITE_HEADER": "Anoj Rawal",
    "SITE_URL": "/",
    "SITE_SYMBOL": "code",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "font": {
            "subtle-light": "100 116 139",
            "subtle-dark":  "148 163 184",
            "default-light": "11 43 48",
            "default-dark":  "223 240 242",
            "important-light": "7 26 32",
            "important-dark":  "244 250 251",
        },
        # Teal Blue / Cyan palette  (matches --color-accent: #0e7490)
        "primary": {
            "50":  "236 253 252",
            "100": "204 251 241",
            "200": "153 246 228",
            "300": "94 234 212",
            "400": "45 212 191",
            "500": "20 184 166",
            "600": "13 148 136",
            "700": "15 118 110",
            "800": "17 94 89",
            "900": "19 78 74",
            "950": "4 47 46",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "Content",
                "items": [
                    {"title": "Blog Posts", "icon": "article", "link": "/admin/blog/blogpost/"},
                    {"title": "Projects", "icon": "work", "link": "/admin/projects/project/"},
                    {"title": "Comments", "icon": "comment", "link": "/admin/blog/blogcomment/"},
                ],
            },
            {
                "title": "Contacts",
                "items": [
                    {"title": "Messages", "icon": "mail", "link": "/admin/contact/contactmessage/"},
                    {"title": "Newsletter", "icon": "notifications", "link": "/admin/contact/newsletter/"},
                ],
            },
            {
                "title": "Users",
                "items": [
                    {"title": "Users", "icon": "person", "link": "/admin/auth/user/"},
                    {"title": "Profiles", "icon": "manage_accounts", "link": "/admin/users/userprofile/"},
                ],
            },
        ],
    },
}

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

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # must be directly after SecurityMiddleware
    'django.middleware.gzip.GZipMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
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
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                'portfolio_api.context_processors.site_settings',
            ],
        },
    },
]

WSGI_APPLICATION = 'portfolio_api.wsgi.application'


# Database
# https://docs.djangoproject.com/en/6.0/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# Password validation
# https://docs.djangoproject.com/en/6.0/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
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

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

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
