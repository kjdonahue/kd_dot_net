from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import SimpleTestCase
from django.urls import reverse
from PIL import Image

from .previews import photo_attributes


class PreviewTests(SimpleTestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        media = self.settings(MEDIA_ROOT=temp.name)
        media.enable()
        self.addCleanup(media.disable)
        (self.root / 'images').mkdir()
        self.name = 'images/Trail photo.jpg'
        self.source = self.root / self.name

    def test_oriented_preview_is_reused_and_invalidated_on_replacement(self):
        with Image.new('RGB', (1600, 800), 'navy') as image:
            exif = image.getexif()
            exif[274] = 6
            image.save(self.source, exif=exif)
        attrs = photo_attributes(self.name, '90vw', 480)
        self.assertEqual((attrs['width'], attrs['height']), (800, 1600))
        self.assertIn('800w', attrs['srcset'])
        response = self.client.get(attrs['src'])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/webp')
        self.assertIn('immutable', response['Cache-Control'])
        with Image.open(BytesIO(b''.join(response.streaming_content))) as thumb:
            self.assertEqual(thumb.size, (480, 960))
        with patch('image_gallery.previews.write_preview', side_effect=AssertionError):
            again = self.client.get(attrs['src'])
            self.assertEqual(again.status_code, 200)
            again.close()
            conditional = self.client.get(attrs['src'], HTTP_IF_NONE_MATCH=response['ETag'])
            self.assertEqual(conditional.status_code, 304)
        Image.new('RGB', (60, 40)).save(self.source)
        replacement = photo_attributes(self.name, '90vw', 480)
        self.assertNotEqual(attrs['src'], replacement['src'])
        self.assertTrue(replacement['srcset'].endswith(' 60w'))
        legacy = self.client.get('/imagefit/resize/frontpage-tile//media/images/Trail%20photo.jpg')
        self.assertEqual(legacy.url, replacement['src'])

    def test_animation_and_missing_files_keep_the_original_media_url(self):
        frames = [Image.new('RGB', (8, 8), color) for color in ('red', 'blue')]
        frames[0].save(self.source.with_suffix('.gif'), save_all=True, append_images=frames[1:])
        for name in ('images/Trail photo.gif', self.name):
            self.assertEqual(set(photo_attributes(name, '90vw')), {'src'})
        response = self.client.get(reverse('media-preview', args=[480, self.name]))
        self.assertEqual(response.status_code, 404)

    def test_preview_accepts_only_known_widths_and_photo_paths(self):
        for width, name in [(481, self.name), (480, 'previews/cached.webp'), (480, 'images/../other.jpg')]:
            response = self.client.get(reverse('media-preview', args=[width, name]))
            self.assertEqual(response.status_code, 404)
