from pathlib import PurePosixPath

from ckeditor_uploader.utils import get_media_url, storage
from ckeditor_uploader.views import get_image_files, get_upload_filename
from django import forms
from django.core.exceptions import ValidationError
from django.http import JsonResponse
from django.urls import reverse, reverse_lazy

from image_gallery.previews import PHOTO_EXTENSIONS

from .models import Post


class PostEditor(forms.Textarea):
    class Media:
        css = {'all': ['blog/vendor/jodit-4.21.1/jodit.min.css', 'blog/editor.css']}
        js = ['blog/vendor/jodit-4.21.1/jodit.min.js', 'blog/editor.js']


class PostForm(forms.ModelForm):
    body = forms.CharField(strip=False, widget=PostEditor(attrs={
        'data-media-url': reverse_lazy('admin:blog_post_media'),
        'rows': 16,
    }))

    class Meta:
        model = Post
        fields = '__all__'


IMAGE_TYPES = {'JPEG': '.jpg', 'PNG': '.png', 'GIF': '.gif', 'WEBP': '.webp'}


def list_images(request):
    files = []
    for path in get_image_files(request.user):
        name = path.replace('\\', '/')
        suffix = PurePosixPath(name).suffix.lower()
        if suffix not in PHOTO_EXTENSIONS:
            continue
        url = get_media_url(name)
        thumb = url if suffix == '.gif' else reverse('media-preview', args=[480, name])
        files.append({'file': url, 'fileIsAbsolute': True, 'thumb': thumb,
                      'thumbIsAbsolute': True, 'isImage': True})
    return JsonResponse({'success': True, 'data': {'sources': [
        {'name': 'Uploads', 'baseurl': '', 'path': '', 'files': files},
    ]}})


def upload_images(request):
    field = forms.ImageField()
    try:
        uploads = [field.clean(photo) for photo in request.FILES.getlist('photos')]
        if not uploads or any(photo.image.format not in IMAGE_TYPES for photo in uploads):
            raise ValidationError('Choose a JPEG, PNG, GIF or WebP image.')
    except ValidationError as error:
        return JsonResponse({'success': False, 'data': {'messages': error.messages}})

    items = []
    for photo in uploads:
        name = PurePosixPath(photo.name).stem + IMAGE_TYPES[photo.image.format]
        saved = storage.save(get_upload_filename(name, request), photo)
        items.append({'file': get_media_url(saved), 'isImage': True})
    return JsonResponse({'success': True, 'data': {'baseurl': '', 'items': items}})
