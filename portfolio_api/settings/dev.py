"""Development settings - imports everything from base and enables developer-friendly options."""
from .base import *
import os
import socket
import dj_database_url

# Development-specific overrides
DEBUG = True

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

try:
    ALLOWED_HOSTS.append(socket.gethostname())
except Exception:
    pass

INTERNAL_IPS = ['127.0.0.1']

# If DATABASE_URL is set (e.g. in .env), use it — otherwise fall back to SQLite.
_db_url = os.environ.get('DATABASE_URL')
if _db_url:
    DATABASES = {
        'default': dj_database_url.parse(
            _db_url,
            conn_max_age=60,
            conn_health_checks=True,
        )
    }
