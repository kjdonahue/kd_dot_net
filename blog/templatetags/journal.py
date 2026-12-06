from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from django import template
from django.conf import settings
from django.templatetags.static import static
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from image_gallery.previews import photo_attributes
from image_gallery.templatetags.photos import photo_attrs

register = template.Library()

FALLBACK_PHOTOS = ('patagonia', 'flatirons', 'flowers', 'loch_vale', 'dark_leaves', 'maple_leaves')


@register.simple_tag
def featured_photo_attrs(post, sizes, width=960):
    if post.image and post.image.storage.exists(post.image.name):
        return photo_attrs(post.image, sizes, width)
    name = FALLBACK_PHOTOS[post.pk % len(FALLBACK_PHOTOS)]
    return format_html('src="{}"', static(f'kd_dot_net/styles/pics/{name}.webp'))


@register.filter
def excerpt(body):
    return BeautifulSoup(body, 'html.parser').get_text(' ', strip=True)


@register.simple_tag(takes_context=True)
def article_body(context, post):
    # Only trusted post HTML is rendered here. Never rewrite the stored body.
    if '<img' not in post.body.lower():
        return mark_safe(post.body)
    body = BeautifulSoup(post.body, 'html.parser')
    host = context['request'].get_host()
    for image in body.find_all('img', src=True):
        image.attrs.setdefault('loading', 'lazy')
        image.attrs.setdefault('decoding', 'async')
        try:
            url = urlsplit(image['src'])
        except ValueError:
            continue
        if (url.scheme not in ('', 'http', 'https') or (url.netloc and url.netloc != host)
                or not url.path.startswith(settings.MEDIA_URL) or image.has_attr('srcset')):
            continue
        name = unquote(url.path[len(settings.MEDIA_URL):])
        attrs = photo_attributes(name, '(max-width: 800px) 90vw, 54rem')
        if 'srcset' in attrs:
            image['src'] = attrs.pop('src')
            for attr, value in attrs.items():
                image.attrs.setdefault(attr, value)
    return mark_safe(str(body))
