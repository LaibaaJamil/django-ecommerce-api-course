
"""Settings for a live website. Secrets come from environment variables."""

import os
from .common import *  # noqa: F401,F403

DEBUG = False

SECRET_KEY = os.environ['SECRET_KEY']

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ['ALLOWED_HOSTS'].split(',')
    if h.strip()
]

# HTTPS security settings
if os.environ.get('USE_HTTPS') == '1':
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
