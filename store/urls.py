from django.urls import path

from store.views import product_detail, product_list

urlpatterns = [
    path("",product_list,name='products'),
    path("details/<int:id>",product_detail,name='details'),
]