"""
Smoke tests: every major public page renders without error.

These are plain pytest functions rather than TestCase classes because
pytest.mark.parametrize (one reported test per URL) doesn't work on
unittest-style methods.
"""

import pytest
from wiki.models import URLPath

from fanart.tests.factories import (
    ArtistFactory, CanonCharacterFactory, CharacterFactory, PictureFactory, UserFactory,
)

STATIC_PAGES = [
    '/',
    '/about/',
    '/tos/',
    '/privacy/',
    '/help/',
    '/Guidelines/',
    '/Register/',
    '/Recovery/',
    '/Artists/',
    '/Artists/newest/',
    '/Artists/recently_active/',
    '/Artists/top_rated/',
    '/Artists/top_rated_active/',
    '/Artists/most_prolific/',
    '/Artists/random/',
    '/Artists/search/',
    '/Artists/name/a/',
    '/Artwork/',
    '/Artwork/newest/',
    '/Artwork/newest_by_faves/',
    '/Artwork/top_rated/',
    '/Artwork/top_rated_recent/',
    '/Artwork/random/',
    '/Artwork/search/',
    '/Artwork/tag/',
    '/Artwork/character/',
    '/Characters/',
    '/Characters/canon/',
    '/Characters/newest/',
    '/Characters/most_tagged/',
    '/Characters/recently_tagged/',
    '/Characters/search/',
    '/Showcases/',
    '/Prompts/',
    '/FeaturedArtists/',
    '/FeaturedArtwork/',
    '/Contests/',
    '/Contests/global/',
    '/Contests/personal/',
    '/TradingTree/',
    '/ColoringCave/',
    '/revision_log/',
    '/wiki/',
]

# Pages that depend on a specific object; formatted with the objects created
# by the `site_data` fixture.
OBJECT_PAGES = [
    '/Artists/{artist.dir_name}/',
    '/Artists/{artist.dir_name}/Gallery/',
    '/Artists/{artist.dir_name}/Characters/',
    '/picture/{picture.pk}/',
    '/character/{character.pk}/',
    '/character/{canon_character.pk}/',
    '/tooltip/picture/{picture.pk}/',
    '/tooltip/character/{character.pk}/',
]

LOGGED_IN_PAGES = [
    '/',
    '/Artists/',
    '/Artwork/',
    '/Artwork/unviewed/',
    '/FavoritePictures/',
    '/picture/{picture.pk}/',
    '/picture/{picture.pk}/fans/',
    '/Artists/{artist.dir_name}/',
]


@pytest.fixture
def site_data(db):
    URLPath.create_root(title='Wiki')  # otherwise /wiki/ redirects to its setup page
    artist = ArtistFactory(num_pictures=1)
    picture = PictureFactory(artist=artist)
    return {
        'artist': artist,
        'picture': picture,
        'character': CharacterFactory(creator=artist),
        'canon_character': CanonCharacterFactory(),
        'fan': UserFactory(),
    }


@pytest.mark.parametrize('url', STATIC_PAGES)
def test_public_page_renders(client, site_data, url):
    response = client.get(url)
    assert response.status_code == 200


@pytest.mark.parametrize('url', OBJECT_PAGES)
def test_public_object_page_renders(client, site_data, url):
    response = client.get(url.format(**site_data))
    assert response.status_code == 200


@pytest.mark.parametrize('url', LOGGED_IN_PAGES)
def test_logged_in_page_renders(client, site_data, url):
    client.force_login(site_data['fan'])
    response = client.get(url.format(**site_data))
    assert response.status_code == 200
