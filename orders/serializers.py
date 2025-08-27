from rest_framework import serializers
from .models import order, orderItem, Payment


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = orderItem
        fields = [
            "id",
            "product_title",
            "variant_sku",
            "variant_name",
            "attributes",
            "unit_price",
            "quantity",
            "line_total",
        ]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = order
        fields = [
            "id",
            "number",
            "status",
            "currency",
            "subtotal",
            "shipping_fee",
            "total",
            "created_at",
            "placed_at",
            "ship_to_name",
            "ship_to_line1",
            "ship_to_line2",
            "ship_to_city",
            "ship_to_state",
            "ship_to_postal_code",
            "ship_to_country",
            "ship_to_phone",
            "items",
            "session_key"
        ]



class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "id",
            "order",
            "provider",
            "status",
            "amount",
            "transaction_id",
            "raw_response",
            "created_at",
        ]
