from django.contrib import admin
from .models import Product  # Only import what exists

admin.site.register(Product)
