from django.contrib import admin
from django.db.models import Count
from django.utils.html import format_html

from . import models


@admin.register(models.Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = ['title', 'products_count']
    search_fields = ['title']

    @admin.display(ordering='products_count')
    def products_count(self, collection):
        return collection.products_count

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(products_count=Count('products'))


class ProductImageInline(admin.TabularInline):
    model = models.ProductImage
    readonly_fields = ['thumbnail']
    extra = 0

    def thumbnail(self, instance):
        if instance.image.name != '':
            return format_html('<img src="{}" class="thumbnail" />', instance.image.url)
        return ''


@admin.register(models.Product)
class ProductAdmin(admin.ModelAdmin):
    inlines = [ProductImageInline]
    list_display = ['title', 'unit_price', 'inventory', 'collection']
    list_editable = ['unit_price']
    list_filter = ['collection', 'last_update']
    list_select_related = ['collection']
    search_fields = ['title']
    prepopulated_fields = {'slug': ['title']}

    class Media:
        css = {'all': ['store/styles.css']}


@admin.register(models.Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name', 'last_name', 'membership']
    list_editable = ['membership']
    list_select_related = ['user']
    search_fields = ['user__first_name__istartswith', 'user__last_name__istartswith']


class OrderItemInline(admin.TabularInline):
    model = models.OrderItem
    extra = 0
    autocomplete_fields = ['product']


@admin.register(models.Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'placed_at', 'customer', 'payment_status']
    list_select_related = ['customer__user']
    inlines = [OrderItemInline]


admin.site.register(models.Promotion)
admin.site.register(models.Review)
