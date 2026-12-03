from django.contrib import admin

from .models import Category, Order, OrderItem, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'sort_order')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'in_stock', 'featured', 'sort_order')
    list_filter = ('category', 'in_stock', 'featured')
    list_editable = ('price', 'in_stock', 'featured', 'sort_order')
    search_fields = ('name', 'tagline')
    prepopulated_fields = {'slug': ('name',)}


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'name', 'price', 'quantity')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('number', 'full_name', 'email', 'total', 'created_at')
    search_fields = ('number', 'full_name', 'email')
    readonly_fields = ('number', 'created_at')
    inlines = [OrderItemInline]
