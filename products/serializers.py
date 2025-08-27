from rest_framework.serializers import ModelSerializer
from products.models import *


class ProductSerializer(ModelSerializer):
    class Meta:
        model = product
        fields = "__all__"

class ProductVariantSerializer(ModelSerializer):
    class Meta:
        model = ProductVariant
        fields = "__all__"

class ProductImageSerialzer(ModelSerializer):
    class Meta:
        model = productimage
        fields = "__all__"

class ProductCategorySerializer(ModelSerializer):
    class Meta:
        model = category
        fields = "__all__"