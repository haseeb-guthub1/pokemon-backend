from rest_framework import serializers
from .models import cart, cartItem


class CartItemSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    line_total = serializers.SerializerMethodField()

    class Meta:
        model = cartItem
        fields = ["id", "product", "product_id", "product_title", "quantity", "unit_price", "line_total"]

    def get_line_total(self, obj):
        return obj.quantity * obj.unit_price


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = cart
        fields = ["id", "status", "items", "subtotal"]

    def get_subtotal(self, obj):
        return sum([item.quantity * item.unit_price for item in obj.items.all()])
