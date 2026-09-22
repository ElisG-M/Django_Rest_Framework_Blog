from django.contrib import admin
from .models import Media


@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ('id', 'key', 'name', 'media_type', 'size')
    list_filter = ('media_type',)
    search_fields = ('key', 'name')
