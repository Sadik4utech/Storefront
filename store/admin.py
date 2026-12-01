from collections.abc import Iterable
from typing import Any

from django.contrib import admin ,messages
from django.db.models.aggregates import Count
from django.db.models.query import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html, urlencode
from django.urls import reverse
from store.models import Collection, Customer, Order, Product
# Register your models here.

class InventoryFilter(admin.SimpleListFilter):
    title = 'inventory'
    parameter_name = 'inventory'

    def lookups(self, request: Any, model_admin: Any):
        return [
            ('<10','Low'),
            ('<20','Medium')
        ]

    def queryset(self, request: Any, queryset: QuerySet[Any, Any]) -> QuerySet[Any, Any] | None:
        if self.value() == '<10':
            return queryset.filter(inventory__lt=10)
        elif self.value() == '<20':
            return queryset.filter(inventory__lt =20 , inventory__gt = 10)

        


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display=['title','product_count']
    list_per_page = 10
    search_fields=['title']
    @admin.display(ordering='product_count')
    def product_count(self,collection):
        url = (reverse('admin:store_product_changelist')
               + '?'
               + urlencode({
                   "collection__id" : str(collection.id)
               })
               )
        return format_html('<a href="{}"> {} </a>' ,url,collection.product_count)

    def get_queryset(self, request: HttpRequest) -> QuerySet:
        return super().get_queryset(request).annotate(
            product_count = Count('product')
        )   


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    autocomplete_fields=['collection']
    prepopulated_fields={
        'slug':['title']
    }
    exclude=['promotions']
    actions= ['clear_inventory']
    list_display = ['title','price','inventory_status','collection_title']
    list_editable = ['price']
    list_per_page = 10
    list_select_related = ['collection']
    list_filter = ['collection', 'last_update',InventoryFilter]


    def collection_title(self,product):
        return product.collection.title

    @admin.display(ordering='inventory')
    def inventory_status(self,product):
        if product.inventory < 10:
            return 'Low'
        return 'Ok' 

    @admin.action(description='Clear invetory')
    def clear_inventory(self,request,queryset):
        updated_count = queryset.update(inventory=0)
        self.message_user(request,f'{updated_count} products were sucessfully updated.',messages.ERROR)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ['first_name','last_name','membership','orders']
    list_editable = ['membership']
    list_per_page = 10
    ordering = ['first_name','last_name']
    search_fields=['first_name__istartswith','last_name__istartswith']


    @admin.display(ordering='orders')
    def orders(self,order):
        url = (
            reverse('admin:store_order_changelist')
            + '?'
            + urlencode({
                'customer__id':str(order.id)
            })
        )
        return format_html('<a href="{}">{}</a>',url,order.order_count)

    def get_queryset(self, request: HttpRequest) -> QuerySet:
        return super().get_queryset(request).annotate(
            order_count = Count('order')
        )

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    autocomplete_fields = ['customer']
    list_display = ['id','placed_at','customer']