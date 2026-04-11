from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import User, CustomerProfile, DriverProfile

@admin.register(User)
class UserAdmin(ModelAdmin):
    pass

@admin.register(CustomerProfile)
class CustomerProfileAdmin(ModelAdmin):
    pass

@admin.register(DriverProfile)
class DriverProfileAdmin(ModelAdmin):
    pass
