import shutil

import pytest
from django.conf import settings
from django.core.cache import cache


def pytest_runtest_setup(item):
    if item.get_closest_marker('mysql') and settings.DATABASES['default']['ENGINE'] != 'django.db.backends.mysql':
        pytest.skip('needs MySQL; tests are running on SQLite')


@pytest.fixture(autouse=True)
def _clear_cache():
    """Start every test with an empty cache (ratelimit counters live there)."""
    cache.clear()
    yield
    cache.clear()


def pytest_sessionfinish(session, exitstatus):
    # settings_test points MEDIA_ROOT at a fresh temp dir for each run.
    if 'tlkfaa-test-media-' in str(settings.MEDIA_ROOT):
        shutil.rmtree(settings.MEDIA_ROOT, ignore_errors=True)
