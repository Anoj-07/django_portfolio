
"""
Development settings.
Imports base settings and enables development-specific options.
"""

import os
import socket
from pathlib import Path
from dotenv import load_dotenv
from urllib.parse import urlparse, parse_qsl

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load environment variables from .env
load_dotenv(BASE_DIR / ".env")

# Import base settings
from .base import *


# =====================================================
# DEVELOPMENT CONFIGURATION
# =====================================================

DEBUG = True

ALLOWED_HOSTS = [
    "127.0.0.1",
    "localhost",
]

try:
    ALLOWED_HOSTS.append(socket.gethostname())
except Exception:
    pass

INTERNAL_IPS = [
    "127.0.0.1",
]


# =====================================================
# NEON POSTGRESQL DATABASE CONFIGURATION
# =====================================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in .env")

tmpPostgres = urlparse(DATABASE_URL)

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": tmpPostgres.path.lstrip("/"),
        "USER": tmpPostgres.username,
        "PASSWORD": tmpPostgres.password,
        "HOST": tmpPostgres.hostname,
        "PORT": tmpPostgres.port or 5432,
        "OPTIONS": dict(parse_qsl(tmpPostgres.query)),
        "CONN_MAX_AGE": 60,
        "CONN_HEALTH_CHECKS": True,
    }
}
