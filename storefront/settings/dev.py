"""Settings for learning on your own computer."""
import os

from .common import *  # noqa: F401,F403

DEBUG = True

# In development Django serves the static files itself, so WhiteNoise is not needed.
MIDDLEWARE.remove('whitenoise.middleware.WhiteNoiseMiddleware')

# Developer tools. They are NOT installed in production.
INTERNAL_IPS = ['127.0.0.1']

# Debug toolbar: the grey "DjDT" tab on the right side of every page.
# Switch it off for load tests with:  $env:DISABLE_DEBUG_TOOLBAR = "1"
if os.environ.get('DISABLE_DEBUG_TOOLBAR') != '1':
    INSTALLED_APPS += ['debug_toolbar']
    MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

# Silk records every request, so it slows the site down. It is OFF unless you ask:
#   PowerShell:  $env:ENABLE_SILK = "1"      then run:  python manage.py migrate
if os.environ.get('ENABLE_SILK') == '1':
    INSTALLED_APPS += ['silk']
    MIDDLEWARE.append('silk.middleware.SilkyMiddleware')
    SILKY_PYTHON_PROFILER = True
