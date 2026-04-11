from django.db import models
from django.utils import timezone


class NewsUpdate(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='news/', blank=True, null=True)
    publish_date = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-publish_date']
        indexes = [
            models.Index(fields=['is_active', 'publish_date']),
        ]
    
    def __str__(self):
        return self.title

