from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from bs4 import BeautifulSoup
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from PIL import Image

from .models import Post


class PostEditingTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        media = self.settings(MEDIA_ROOT=temp.name)
        media.enable()
        self.addCleanup(media.disable)
        author = User.objects.create_superuser('writer', password=None)
        self.client.force_login(author)
        self.author = author
        self.url = reverse('admin:blog_post_media')
        self.root = Path(temp.name)

    def test_editor_upload_and_library_use_existing_media_storage(self):
        output = BytesIO()
        Image.new('RGB', (60, 40)).save(output, 'PNG')
        photos = [SimpleUploadedFile(name, output.getvalue()) for name in ('one.png', 'two.png')]
        result = self.client.post(self.url, {'photos': photos}).json()
        urls = [item['file'] for item in result['data']['items']]
        self.assertEqual(len(urls), 2)
        files = self.client.get(self.url).json()['data']['sources'][0]['files']
        self.assertEqual({item['file'] for item in files}, set(urls))
        editor = self.client.get(reverse('admin:blog_post_add'))
        self.assertContains(editor, 'jodit.min.js')
        self.assertEqual(editor.context['adminform'].form.initial['author'], self.author.pk)
        self.assertFalse(self.client.post(self.url, {'photos': SimpleUploadedFile('bad.png', b'bad')}).json()['success'])
        self.client.force_login(User.objects.create_user('staff', is_staff=True))
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.post(self.url).status_code, 403)

    def test_published_html_renders_responsive_photos_without_changing_post(self):
        (self.root / 'uploads').mkdir()
        Image.new('RGB', (1234, 800)).save(self.root / 'uploads/trail.jpg')
        body = ('<p>Snow &amp; sunshine</p><p>On the pass.</p>'
                '<a href="/media/uploads/trail.jpg"><img src="/media/uploads/trail.jpg" alt="The pass"></a>'
                '<img src="https://elsewhere.example/media/other.jpg">')
        post = Post.objects.create(title='On the divide', slug='divide', body=body, author=self.author,
                                   status=Post.Status.PUBLISHED, image='uploads/trail.jpg')
        detail = BeautifulSoup(self.client.get(post.get_absolute_url()).content, 'html.parser')
        image, external = detail.select('.article-body img')
        self.assertIn('/media-preview/', image['srcset'])
        self.assertEqual(image['loading'], 'lazy')
        self.assertEqual(image.parent['href'], '/media/uploads/trail.jpg')
        self.assertEqual(external['src'], 'https://elsewhere.example/media/other.jpg')
        self.assertNotIn('srcset', external.attrs)
        self.assertEqual(Post.objects.get(pk=post.pk).body, body)
        listing = BeautifulSoup(self.client.get(reverse('blog:blog')).content, 'html.parser')
        self.assertEqual(listing.select_one('.journal-excerpt').text, 'Snow & sunshine On the pass.')
        self.assertIn('srcset', listing.select_one('.journal-photo img').attrs)

    def test_missing_featured_photo_uses_same_fallback_on_card_and_post(self):
        post = Post.objects.create(title='Trail notes', slug='trail-notes', author=self.author,
                                   status=Post.Status.PUBLISHED, image='uploads/missing.jpg')
        listing = BeautifulSoup(self.client.get(reverse('blog:blog')).content, 'html.parser')
        detail = BeautifulSoup(self.client.get(post.get_absolute_url()).content, 'html.parser')
        fallback = listing.select_one('.journal-photo img')['src']
        self.assertTrue(fallback.startswith('/static/kd_dot_net/styles/pics/'))
        self.assertEqual(detail.select_one('.header-image img')['src'], fallback)
        (self.root / 'uploads').mkdir()
        Image.new('RGB', (120, 80)).save(self.root / post.image.name)
        restored = BeautifulSoup(self.client.get(post.get_absolute_url()).content, 'html.parser')
        self.assertIn('/media-preview/', restored.select_one('.header-image img')['src'])
