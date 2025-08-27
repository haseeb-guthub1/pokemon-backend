from django.db import models
from django.conf import settings


class order(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("unpaid", "Unpaid"),
        ("paid", "Paid"),
        ("fulfilled", "Fulfilled"),
        ("canceled", "Canceled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders"
    )
    session_key = models.CharField(max_length=40, null=True, blank=True)  
    number = models.CharField(max_length=20, unique=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="draft")
    currency = models.CharField(max_length=10, default="USD")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    placed_at = models.DateTimeField(null=True, blank=True)

    ship_to_name = models.CharField(max_length=255)
    ship_to_line1 = models.CharField(max_length=255)
    ship_to_line2 = models.CharField(max_length=255, blank=True, null=True)
    ship_to_city = models.CharField(max_length=100)
    ship_to_state = models.CharField(max_length=100, blank=True, null=True)
    ship_to_postal_code = models.CharField(max_length=20)
    ship_to_country = models.CharField(max_length=2)
    ship_to_phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.number

class orderItem(models.Model):
    order = models.ForeignKey(order, on_delete=models.CASCADE, related_name="items")
    product_title = models.CharField(max_length=255)
    variant_sku = models.CharField(max_length=100)
    variant_name = models.CharField(max_length=100, blank=True, null=True)
    attributes = models.JSONField(default=dict, blank=True)

    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)
    line_total = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.product_title

class Payment(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("failed", "Failed"),
        ("refunded", "Refunded"),
    ]

    order = models.OneToOneField(order, on_delete=models.CASCADE, related_name="payment")
    provider = models.CharField(max_length=50) 
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    raw_response = models.JSONField(default=dict, blank=True)  
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.order.status

    



