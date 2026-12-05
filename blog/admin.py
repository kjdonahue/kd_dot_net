from django.contrib import admin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseNotAllowed
from django.urls import path

from .editor import PostForm, list_images, upload_images
from .models import Post

# Register your models here.

# Custom display for Post - specifies the fields to show
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    form = PostForm
    fieldsets = (
        (None, {'fields': ('title', 'body', 'image')}),
        ('Publishing', {'fields': ('status', 'publish', 'author', 'slug')}),
    )
    list_display = ('title', 'slug', 'author', 'publish', 'status')
    list_filter = ('status', 'created', 'publish', 'author')
    search_fields = ('title', 'body')
    prepopulated_fields = {'slug': ('title',)}
    raw_id_fields = ('author',)
    date_hierarchy = 'publish'
    ordering = ('status', 'publish')

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        initial.setdefault('author', request.user.pk)
        return initial

    def get_urls(self):
        return [
            path('media/', self.admin_site.admin_view(self.media_view), name='blog_post_media'),
        ] + super().get_urls()

    def media_view(self, request):
        if not (self.has_add_permission(request) or self.has_change_permission(request)):
            raise PermissionDenied
        if request.method == 'GET':
            return list_images(request)
        if request.method == 'POST':
            return upload_images(request)
        return HttpResponseNotAllowed(['GET', 'POST'])
