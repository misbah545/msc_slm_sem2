from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Order, Cloth, DriverLocation

@admin.register(Order)
class OrderAdmin(ModelAdmin):
    pass

@admin.register(Cloth)
class ClothAdmin(ModelAdmin):
    pass

@admin.register(DriverLocation)
class DriverLocationAdmin(ModelAdmin):
    pass
