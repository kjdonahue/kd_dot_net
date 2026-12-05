"""kd_dot_net URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path, re_path
from django.conf.urls.static import static
from django.conf import settings

from . import views
from image_gallery.previews import legacy_preview, preview

#app_name = 'kd_dot_net'
urlpatterns = [
    path('photo/', include('image_gallery.urls')),
    path('admin/', admin.site.urls),
    path('', views.index, name='index'),
    path('portfolio/', views.portfolio, name='portfolio'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('blog/', include('blog.urls')),

    #ckeditor shit
    re_path(r'^ckeditor/', include('ckeditor_uploader.urls')),

    path('media-preview/<int:width>/<path:name>', preview, name='media-preview'),
    re_path(r'^imagefit/resize/(?P<preset>frontpage-hd|frontpage-tile|blog-card-tile)/+media/(?P<name>.+)$',
            legacy_preview),
    
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
