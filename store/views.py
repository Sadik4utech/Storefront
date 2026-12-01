from django.shortcuts import get_object_or_404
from .models import Product
from .serializer import ProductSerializer
from rest_framework.decorators import api_view
from rest_framework.response import Response
# Create your views here.

@api_view()
def product_list(request):
    return Response("Ok")

@api_view()
def product_detail(request,id):
    product = Product.objects.get(sku=id)
    serializer = ProductSerializer(product)
    return Response(serializer.data)