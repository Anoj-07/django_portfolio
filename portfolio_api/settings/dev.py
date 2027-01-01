
"""
Development settings.
Imports base settings and enables development-specific options.
"""

import os
import socket
from pathlib import Path
from dotenv import load_dotenv
import dj_database_url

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
# DATABASE: DATABASE_URL from .env (Neon), else local SQLite
# =====================================================

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    DATABASE_URL = f"sqlite:///{BASE_DIR / 'db.sqlite3'}"

# The engine (Postgres or SQLite) is chosen from the URL scheme.
DATABASES = {
    "default": dj_database_url.parse(
        DATABASE_URL,
        conn_max_age=60,
        conn_health_checks=True,
    )
}
