from django.db import models
from django.conf import settings
from products.models import product


class cart(models.Model):
    STATUS_CHOICES = [
        ("open", "Open"),
        ("merged", "Merged"),
        ("ordered", "Ordered"),
    ]

    user = models.ForeignKey( 
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL,null=True, blank=True,
        related_name="carts"   
    )
    session_key = models.CharField(max_length=40, null=True, blank=True)  
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="open")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} cart id : {self.id}"
class cartItem(models.Model):
    cart = models.ForeignKey(cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.cart} quant: {self.quantity}"




