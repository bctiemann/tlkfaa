import os
import shutil
import tempfile

from django.conf import settings
from django.test import TestCase, override_settings

from fanart.tests.factories import CanonCharacterFactory, CharacterFactory, PictureFactory

PLACEHOLDER = settings.CHARACTER_PLACEHOLDER_IMG_URL


class CanonCharacterImageTests(TestCase):
    """
    Canon characters without a profile_picture get their images from files
    dropped into MEDIA_ROOT/canon_characters/<id>.{gif,jpg,png} (plus
    <id>.s.jpg / <id>.p.jpg for thumbnail and preview).
    """

    def setUp(self):
        self.media_root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.media_root, ignore_errors=True)
        override = override_settings(MEDIA_ROOT=self.media_root)
        override.enable()
        self.addCleanup(override.disable)
        os.makedirs(os.path.join(self.media_root, 'canon_characters'))
        self.character = CanonCharacterFactory()

    def drop_file(self, name):
        open(os.path.join(self.media_root, 'canon_characters', name), 'wb').close()

    def test_no_files_uses_placeholder(self):
        self.assertEqual(self.character.picture_url, PLACEHOLDER)
        self.assertEqual(self.character.thumbnail_url, PLACEHOLDER)
        self.assertEqual(self.character.preview_url, PLACEHOLDER)

    def test_dropped_files_are_used(self):
        pk = self.character.pk
        self.drop_file(f'{pk}.png')
        self.drop_file(f'{pk}.s.jpg')
        self.drop_file(f'{pk}.p.jpg')

        self.assertEqual(self.character.picture_url, f'{settings.MEDIA_URL}canon_characters/{pk}.png')
        self.assertEqual(self.character.thumbnail_url, f'{settings.MEDIA_URL}canon_characters/{pk}.s.jpg')
        self.assertEqual(self.character.preview_url, f'{settings.MEDIA_URL}canon_characters/{pk}.p.jpg')

    def test_full_image_extension_priority_is_gif_jpg_png(self):
        pk = self.character.pk
        self.drop_file(f'{pk}.png')
        self.drop_file(f'{pk}.jpg')
        self.assertEqual(self.character.picture_url, f'{settings.MEDIA_URL}canon_characters/{pk}.jpg')

    def test_files_in_legacy_images_subdir_are_ignored(self):
        """Regression: the lookup used to check MEDIA_ROOT/images/canon_characters/."""
        legacy_dir = os.path.join(self.media_root, 'images', 'canon_characters')
        os.makedirs(legacy_dir)
        open(os.path.join(legacy_dir, f'{self.character.pk}.png'), 'wb').close()
        self.assertEqual(self.character.picture_url, PLACEHOLDER)

    def test_profile_picture_takes_precedence_over_dropped_files(self):
        picture = PictureFactory()
        self.character.profile_picture = picture
        self.drop_file(f'{self.character.pk}.png')
        self.assertEqual(self.character.picture_url, picture.url)
        self.assertEqual(self.character.thumbnail_url, picture.thumbnail_url)

    def test_non_canon_character_ignores_dropped_files(self):
        character = CharacterFactory()
        self.drop_file(f'{character.pk}.png')
        self.assertEqual(character.picture_url, PLACEHOLDER)
