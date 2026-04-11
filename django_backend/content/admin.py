from django.contrib import admin
from .models import NewsUpdate


@admin.register(NewsUpdate)
class NewsUpdateAdmin(admin.ModelAdmin):
    list_display = ['title', 'publish_date', 'is_active', 'created_at']
    list_filter = ['is_active', 'publish_date']
    search_fields = ['title', 'content']
    date_hierarchy = 'publish_date'
    # prepopulated_fields = {'slug': ('title',)}  # Add slug if added to model

