from django.shortcuts import get_object_or_404, render
from products.models import *
from products.serializers import ProductImageSerialzer, ProductSerializer

from rest_framework.decorators import api_view
from rest_framework.response import Response
# Create your views here.


@api_view(["GET"])
def product_list_view(request):
    queryset = product.objects.all()
    serializer = ProductSerializer(queryset,many=True)
    data = serializer.data
    return Response(data)

@api_view(["GET"])
def product_detail_view(request, id):
    queryset = get_object_or_404(product,id=id)
    serializer = ProductSerializer(queryset)
    data = serializer.data
    return Response(data)

@api_view(["DELETE"])
def product_delete_view(request,id):
    queryset = get_object_or_404(product,id=id)
    queryset.delete()
    return Response({"message": "object deleted"})

@api_view(["POST"])
def product_create_view(request):
    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data )
    return Response({"message":"could not create product"})

@api_view(["PUT", "PATCH"])
def product_update_view(request, id):
    querset = get_object_or_404(product,id=id)
    serializer = ProductSerializer(instance=querset, data=request.data,partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response({"message":"could not update product"})

@api_view(["POST"])
def product_image_upload_view(request):
    serializer =  ProductImageSerialzer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response({"message":"could not update product"})

@api_view(["GET"])
def get_product_image(request ,id):
    queryset = get_object_or_404(productimage, product = id)
    serializer =  ProductImageSerialzer(queryset)
    
    return Response(serializer.data)
    
