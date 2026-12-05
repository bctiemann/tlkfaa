"""
factory_boy factories for fanart models.

Usage in a TestCase:

    from fanart.tests.factories import ArtistFactory, PictureFactory

    class MyTests(TestCase):
        @classmethod
        def setUpTestData(cls):
            cls.artist = ArtistFactory()
            cls.picture = PictureFactory(artist=cls.artist)
"""

import factory
from django.utils import timezone

from fanart import models


class UserFactory(factory.django.DjangoModelFactory):
    """A plain (non-artist) user account."""

    class Meta:
        model = models.User
        skip_postgeneration_save = True

    username = factory.Sequence(lambda n: f'user{n}')
    email = factory.LazyAttribute(lambda o: f'{o.username}@example.com')
    dir_name = factory.LazyAttribute(lambda o: models.make_dir_name(o.username))
    sort_name = factory.LazyAttribute(lambda o: o.username.lower())
    is_artist = False
    password = factory.django.Password('test-password')


class ArtistFactory(UserFactory):
    """A public artist with an artist page."""

    username = factory.Sequence(lambda n: f'artist{n}')
    is_artist = True


class PictureFactory(factory.django.DjangoModelFactory):
    """An approved, public picture. No image file is written to disk."""

    class Meta:
        model = models.Picture

    artist = factory.SubFactory(ArtistFactory)
    filename = factory.Sequence(lambda n: f'picture{n}.png')
    title = factory.Sequence(lambda n: f'Picture {n}')
    type = 'image'
    mime_type = 'image/png'
    file_size = 1024
    width = 800
    height = 600
    date_uploaded = factory.LazyFunction(timezone.now)
    date_approved = factory.LazyFunction(timezone.now)


class CharacterFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Character

    name = factory.Sequence(lambda n: f'Character {n}')
    creator = factory.SubFactory(ArtistFactory)
    owner = factory.SelfAttribute('creator')
    species = 'Lion'


class CanonCharacterFactory(CharacterFactory):
    """A canon (official) character: no creator or owner."""

    is_canon = True
    creator = None
    owner = None


class FavoriteFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = models.Favorite

    user = factory.SubFactory(UserFactory)
