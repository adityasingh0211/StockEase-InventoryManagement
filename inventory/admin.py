from django.contrib import admin
from .models import Product, Profile

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'product_id',
        'product_name',
        'category',
        'quantity',
        'price',
        'supplier_email',
        'contact_number',
    )

    search_fields = (
        'product_id',
        'product_name',
        'supplier_email',
    )

    list_filter = (
        'category',
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'role',
        'phone_number',
        'updated_at',
    )

    search_fields = (
        'user__username',
        'user__email',
        'role',
        'phone_number',
    )

    list_filter = (
        'role',
    )
