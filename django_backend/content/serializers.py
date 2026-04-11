from rest_framework import serializers
from .models import NewsUpdate


class NewsUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NewsUpdate
        fields = ['id', 'title', 'content', 'image', 'publish_date', 'is_active', 'created_at']

