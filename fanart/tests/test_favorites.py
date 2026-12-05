from unittest import mock

from django.db import IntegrityError
from django.test import TestCase

from fanart import models
from fanart.tests.factories import ArtistFactory, PictureFactory, UserFactory


class ToggleFavePictureTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.fan = UserFactory()
        cls.picture = PictureFactory()

    def setUp(self):
        self.client.force_login(self.fan)

    def toggle(self):
        return self.client.post(f'/fave/picture/{self.picture.pk}/')

    def test_favoriting_creates_fave_and_updates_counts(self):
        response = self.toggle()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {'picture_id': self.picture.pk, 'is_fave': True})
        self.assertTrue(models.Favorite.objects.filter(user=self.fan, picture=self.picture).exists())
        self.picture.refresh_from_db()
        self.assertEqual(self.picture.num_faves, 1)

    def test_toggling_again_removes_fave(self):
        self.toggle()
        response = self.toggle()

        self.assertEqual(response.json()['is_fave'], False)
        self.assertFalse(models.Favorite.objects.filter(user=self.fan, picture=self.picture).exists())
        self.picture.refresh_from_db()
        self.assertEqual(self.picture.num_faves, 0)

    def test_lost_race_with_concurrent_request_is_handled(self):
        """
        A concurrent request inserting the same fave between our existence
        check and our insert must not cause a 500; the unique constraint
        rejects our insert and we report the picture as favorited.
        """
        collision = IntegrityError('UNIQUE constraint failed: fanart_favorite.user_id, fanart_favorite.picture_id')
        with mock.patch.object(models.Favorite.objects, 'create', side_effect=collision):
            response = self.toggle()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['is_fave'], True)

    def test_requires_login(self):
        self.client.logout()
        response = self.toggle()
        self.assertEqual(response.status_code, 403)
        self.assertFalse(models.Favorite.objects.exists())


class ToggleFaveArtistTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.fan = UserFactory()
        cls.artist = ArtistFactory()

    def setUp(self):
        self.client.force_login(self.fan)

    def toggle(self, artist_id=None):
        return self.client.post(f'/fave/artist/{artist_id or self.artist.pk}/')

    def test_favoriting_and_unfavoriting_artist(self):
        self.assertEqual(self.toggle().json(), {'artist_id': self.artist.pk, 'is_fave': True})
        self.artist.refresh_from_db()
        self.assertEqual(self.artist.num_faves, 1)

        self.assertEqual(self.toggle().json()['is_fave'], False)
        self.artist.refresh_from_db()
        self.assertEqual(self.artist.num_faves, 0)

    def test_cannot_favorite_non_artist(self):
        profile_only = UserFactory()
        response = self.toggle(profile_only.pk)
        self.assertEqual(response.status_code, 404)

    def test_stale_fave_of_downgraded_artist_can_still_be_removed(self):
        self.toggle()
        models.User.objects.filter(pk=self.artist.pk).update(is_artist=False)

        response = self.toggle()

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['is_fave'], False)
        self.assertFalse(models.Favorite.objects.filter(user=self.fan, artist=self.artist).exists())
