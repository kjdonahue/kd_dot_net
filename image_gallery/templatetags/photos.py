from django import template
from django.utils.html import format_html_join

from image_gallery.previews import photo_attributes

register = template.Library()


@register.simple_tag
def photo_attrs(field, sizes, width=960):
    if not field:
        return ''
    attrs = photo_attributes(field.name, sizes, width)
    return format_html_join(' ', '{}="{}"', attrs.items())
