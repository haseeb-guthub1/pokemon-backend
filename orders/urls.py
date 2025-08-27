from django.urls import path
from . import views

urlpatterns = [
    # Orders
    path("", views.list_orders_view, name="order-list"),
    path("<int:order_id>/", views.order_detail_view, name="order-detail"),
    path("create/", views.create_order_from_cart_view, name="order-create"),
    path("<int:order_id>/payment/", views.create_payment_view, name="payment-create"),
]
