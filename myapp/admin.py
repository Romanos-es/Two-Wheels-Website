from django.contrib import admin
from .models import Product, Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    readonly_fields = ('product', 'quantity', 'unit_price', 'line_total')
    extra = 0
    can_delete = False


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'category', 'price', 'available')
    list_filter = ('category', 'available')
    search_fields = ('name', 'description')
    prepopulated_fields = {"slug": ("name",)}
    fieldsets = (
        (None, {'fields': ('name', 'slug', 'category', 'price', 'available', 'badge', 'icon')}),
        ('Content', {'fields': ('description', 'details', 'specs')}),
        ('Images', {'fields': ('static_image', 'image', 'gallery')}),
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'payment_method', 'total_price', 'status', 'created_at')
    list_filter = ('payment_method', 'status', 'created_at')
    search_fields = ('full_name', 'email', 'notes')
    readonly_fields = ('total_price', 'created_at')
    inlines = [OrderItemInline]
