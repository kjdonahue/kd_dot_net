import re
from urllib.parse import urlparse

from django import template
from django.urls import reverse
from django.utils.safestring import mark_safe

register = template.Library()

IMG_TAG_RE = re.compile(r'<img\b[^>]*>', re.IGNORECASE)
SRC_RE = re.compile(r'''\bsrc\s*=\s*(['"])(.*?)\1''', re.IGNORECASE)
LOADING_RE = re.compile(r'''\bloading\s*=''', re.IGNORECASE)


def _imagefit_src(src, preset):
    if not src or 'imagefit/' in src:
        return src

    path = src
    if src.startswith('http://') or src.startswith('https://'):
        path = urlparse(src).path

    return reverse(
        'imagefit_resize',
        kwargs={'path_name': 'resize', 'format': preset, 'url': path},
    )


def _rewrite_img_tag(tag, preset):
    src_match = SRC_RE.search(tag)
    if not src_match:
        return tag

    quote, src = src_match.group(1), src_match.group(2)
    rewritten = tag[: src_match.start(2)] + _imagefit_src(src, preset) + tag[src_match.end(2) :]

    if not LOADING_RE.search(rewritten):
        rewritten = re.sub(
            r'<img\b',
            '<img loading="lazy" decoding="async"',
            rewritten,
            count=1,
            flags=re.IGNORECASE,
        )
    return rewritten


@register.filter
def resize_html_images(html, preset='blog-inline'):
    """Rewrite <img src> in CKEditor HTML through imagefit so posts don't serve camera originals."""
    if not html:
        return html
    rewritten = IMG_TAG_RE.sub(lambda match: _rewrite_img_tag(match.group(0), preset), str(html))
    return mark_safe(rewritten)
