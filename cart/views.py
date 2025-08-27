from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status

from django.conf import settings
from django.shortcuts import get_object_or_404

from .models import cart, cartItem
from products.models import product
from .serializers import CartSerializer, CartItemSerializer


# ----------- Helpers -----------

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

        session_cart, created = cart.objects.get_or_create(
            session_key=session_key,
            status="open",
        )
        return session_cart


# ----------- Views -----------

@api_view(["GET"])
def cart_detail_view(request):
    """
    Get the current user's (or session's) active cart.
    """
    user_cart = _get_or_create_cart(request)
    serializer = CartSerializer(user_cart)
    return Response(serializer.data)


@api_view(["POST"])
def add_to_cart_view(request):
    """
    Add a product variant to the user's cart.
    Body: { "variant_id": int, "quantity": int }
    """
    variant_id = request.data.get("variant_id")
    quantity = int(request.data.get("quantity", 1))

    variant = get_object_or_404(product, id=variant_id)

    # stock check
    if quantity < 1:
        return Response({"error": "Quantity must be at least 1"}, status=status.HTTP_400_BAD_REQUEST)
    if variant.stock < quantity:
        return Response({"error": f"Only {variant.stock} left in stock"}, status=status.HTTP_400_BAD_REQUEST)

    user_cart = _get_or_create_cart(request)

    # does item already exist?
    item, created = cartItem.objects.get_or_create(
        cart=user_cart,
        product=variant,
        defaults={"quantity": quantity, "unit_price": variant.price},
    )
    if not created:
        # update quantity
        new_qty = item.quantity + quantity
        if new_qty > variant.stock:
            return Response({"error": f"Only {variant.stock} left in stock"}, status=status.HTTP_400_BAD_REQUEST)
        item.quantity = new_qty
        item.unit_price = variant.price  # snapshot latest price
        item.save()

    serializer = CartSerializer(user_cart)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["PATCH"])
def update_cart_item_view(request, item_id):
    """
    Update quantity of an existing cart item.
    Body: { "quantity": int }
    """
    user_cart = _get_or_create_cart(request)
    item = get_object_or_404(cartItem, id=item_id, cart=user_cart)

    quantity = int(request.data.get("quantity", 1))
    if quantity < 1:
        item.delete()
        return Response({"message": "Item removed from cart"}, status=status.HTTP_204_NO_CONTENT)

    if quantity > item.product.stock:
        return Response({"error": f"Only {item.product.stock} left in stock"}, status=status.HTTP_400_BAD_REQUEST)

    item.quantity = quantity
    item.unit_price = item.product.price  # refresh price if changed
    item.save()

    serializer = CartSerializer(user_cart)
    return Response(serializer.data)


@api_view(["DELETE"])
def remove_cart_item_view(request, item_id):
    """
    Remove an item completely from the cart.
    """
    user_cart = _get_or_create_cart(request)
    item = get_object_or_404(cartItem, id=item_id, cart=user_cart)
    item.delete()

    serializer = CartSerializer(user_cart)
    return Response(serializer.data)
