"""Settings for a live website. Secrets come from environment variables."""
import os

from .common import *  # noqa: F401,F403

DEBUG = False

# These two are required. If they are missing, the site refuses to start (on purpose).
SECRET_KEY = os.environ['SECRET_KEY']
ALLOWED_HOSTS = [h.strip() for h in os.environ['ALLOWED_HOSTS'].split(',') if h.strip()]

# Set USE_HTTPS=1 when the site is served over https (PythonAnywhere does this).
if os.environ.get('USE_HTTPS') == '1':
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
