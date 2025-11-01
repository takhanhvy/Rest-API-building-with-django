from django.contrib import admin
from .models import Product, ApiKey

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "created_at", "updated_at")


@admin.register(ApiKey)
class ApiKeyAdmin(admin.ModelAdmin):
    list_display = (
        "key",
        "can_list_products",
        "can_create_product",
        "can_update_product",
        "can_view_most_expensive",
    )
