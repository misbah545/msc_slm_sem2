from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Notification, DeviceToken

@admin.register(Notification)
class NotificationAdmin(ModelAdmin):
    list_display = ('user', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__email', 'message')

@admin.register(DeviceToken)
class DeviceTokenAdmin(ModelAdmin):
    list_display = ('user', 'token', 'platform', 'created_at')
    list_filter = ('platform',)
    search_fields = ('user__email',)
