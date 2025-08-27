from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from django.db import IntegrityError
import uuid

from .models import order, orderItem, Payment
from .serializers import OrderSerializer, OrderItemSerializer, PaymentSerializer
from cart.models import cart
from rest_framework.permissions import AllowAny
from .payments import process_payment


def _get_or_create_cart(request):
    """
    Find an open cart for the current user or session.
    Create one if missing.
    """
    if request.user.is_authenticated:
        user_cart, created = cart.objects.get_or_create(
            user=request.user,
            status="open",
        )
        return user_cart
    else:
        # guests → fallback to session_key
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key

        # IMPORTANT: always use the same session_key
        session_cart, created = cart.objects.get_or_create(
            session_key=session_key,
            status="open",
        )
        return session_cart


# --------- ORDER VIEWS ---------
@api_view(["GET"])
@permission_classes([AllowAny])
def list_orders_view(request):
    """
    List all orders for logged-in users OR guests.
    """
    if request.user.is_authenticated:
        # Logged-in → filter by user
        orders = order.objects.filter(user=request.user).order_by("-created_at")
    else:
        # Guest → use their cart.id
        session_cart = _get_or_create_cart(request)
        session_key = session_cart.session_key
        print(session_key)

        orders = order.objects.filter(session_key=session_key).order_by("-created_at")

    serializer = OrderSerializer(orders, many=True)
    return Response(serializer.data)



@api_view(["GET"])
@permission_classes([AllowAny])
def order_detail_view(request, order_id):
    """
    Get details of a single order.
    """
    user_order = get_object_or_404(order, id=order_id)
    serializer = OrderSerializer(user_order)
    return Response(serializer.data)



# --------- ORDER VIEWS ---------

@api_view(["POST"])
def create_order_from_cart_view(request):
    """
    Turn a cart into an order.
    Works for both logged-in users and guests.
    """
    user_cart = _get_or_create_cart(request)

    if not user_cart or user_cart.items.count() == 0:
        return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)

    # 💳 Create order
    while True:
        try:
            order_number = f"ORD{user_cart.user.id if user_cart.user else 'guest'}{user_cart.id}-{uuid.uuid4().hex[:6]}"
            new_order = order.objects.create(
                user=user_cart.user,
                number=order_number,
                status="unpaid",
                subtotal=sum(item.quantity * item.unit_price for item in user_cart.items.all()),
                shipping_fee=0,
                total=sum(item.quantity * item.unit_price for item in user_cart.items.all()),
                ship_to_name=request.data.get("ship_to_name"),
                ship_to_line1=request.data.get("ship_to_line1"),
                ship_to_line2=request.data.get("ship_to_line2", ""),
                ship_to_city=request.data.get("ship_to_city"),
                ship_to_state=request.data.get("ship_to_state", ""),
                ship_to_postal_code=request.data.get("ship_to_postal_code"),
                ship_to_country=request.data.get("ship_to_country"),
                ship_to_phone=request.data.get("ship_to_phone", ""),
                session_key =user_cart.session_key
            )
            break
        except IntegrityError:
            continue

    # Copy cart items → order items
    for item in user_cart.items.all():
        orderItem.objects.create(
            order=new_order,
            product_title=item.product.title,
            unit_price=item.unit_price,
            quantity=item.quantity,
            line_total=item.unit_price * item.quantity,
        )

    # Mark cart as ordered
    user_cart.status = "ordered"
    user_cart.save()

    serializer = OrderSerializer(new_order)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["POST"])
def create_payment_view(request, order_id):
    """
    Attach a payment record to an order and process the payment.
    """
    user_order = get_object_or_404(order, id=order_id)

    if hasattr(user_order, "payment"):
        return Response({"error": "Payment already exists"}, status=status.HTTP_400_BAD_REQUEST)

    # Process payment
    payment_details = request.data
    success, message = process_payment(user_order, payment_details)

    # Create payment record
    payment_serializer = PaymentSerializer(data=request.data)
    if payment_serializer.is_valid():
        payment = payment_serializer.save(order=user_order)
        if success:
            payment.status = "paid"
            payment.raw_response = {"message": message}
            payment.save()
            user_order.status = "paid"
            user_order.save()
            return Response({"message": "Payment successful"}, status=status.HTTP_200_OK)
        else:
            payment.status = "failed"
            payment.raw_response = {"message": message}
            payment.save()
            return Response({"error": "Payment failed"}, status=status.HTTP_400_BAD_REQUEST)
    return Response(payment_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
