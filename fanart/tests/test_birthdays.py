import datetime

import pytest
from django.test import TestCase
from django.utils import timezone

from fanart import models
from fanart.tests.factories import ArtistFactory


@pytest.mark.mysql
class UpcomingBirthdaysTests(TestCase):
    """
    upcoming_birthdays() uses MySQL-only date SQL (and silently falls back to
    a different query elsewhere), so these only run against MySQL.
    """

    def test_lists_only_birthdays_in_next_30_days(self):
        today = timezone.now().replace(hour=12)
        soon = ArtistFactory(num_pictures=1, birth_date=today.replace(year=today.year - 20) + datetime.timedelta(days=10))
        ArtistFactory(num_pictures=1, birth_date=today.replace(year=today.year - 20) + datetime.timedelta(days=60))
        ArtistFactory(num_pictures=0, birth_date=soon.birth_date)  # no pictures: excluded

        result = models.User.objects.upcoming_birthdays()

        self.assertEqual([row['id'] for row in result], [soon.pk])
