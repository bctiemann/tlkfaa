"""
Settings for the test suite (selected by pytest.ini).

Builds on tlkfaa.settings but deliberately ignores env.yaml, so tests behave
the same on every machine and in CI regardless of local configuration.
"""

import os
import tempfile

os.environ['TLKFAA_ENV_FILE'] = ''

from .settings import *  # noqa: E402,F401,F403

SECRET_KEY = 'test-secret-key'
DEBUG = False
ALLOWED_HOSTS = ['testserver', 'localhost']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': ':memory:',
        # A file-backed test DB lets `pytest --reuse-db` skip rebuilding all
        # the migrations (~10s) on subsequent runs. Git-ignored.
        'TEST': {'NAME': os.path.join(BASE_DIR, '.test-database.sqlite3')},
    },
}

# The debug toolbar refuses to run under tests (debug_toolbar.E001).
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'debug_toolbar']
MIDDLEWARE = [m for m in MIDDLEWARE if not m.startswith('debug_toolbar.')]

# The manifest storage needs `collectstatic` output to resolve {% static %}.
STORAGES = {
    **STORAGES,
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}

# User.save() and friends create directories under MEDIA_ROOT; keep them out
# of the real media dir. Each test run gets a fresh throwaway directory.
MEDIA_ROOT = tempfile.mkdtemp(prefix='tlkfaa-test-media-')

# Run Celery tasks inline instead of sending them to a broker.
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = 'memory://'
CELERY_RESULT_BACKEND = 'cache+memory://'

RECAPTCHA_ENABLED = False
SKETCHER_ENABLED = False
DRAWPILE_ENABLED = False

EMAIL_BACKEND = 'django.core.mail.backends.locmem.EmailBackend'

# Fast (insecure) hashing; password strength doesn't matter in tests.
PASSWORD_HASHERS = ['django.contrib.auth.hashers.MD5PasswordHasher']

# The default config writes to logs/django.log, which doesn't exist in a
# fresh checkout. Only surface warnings and above, on the console.
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'console': {'class': 'logging.StreamHandler'},
    },
    'root': {
        'handlers': ['console'],
        'level': 'WARNING',
    },
}
