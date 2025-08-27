from django.contrib import admin
from orders.models import order, orderItem, Payment

admin.site.register(order)
admin.site.register(orderItem)
admin.site.register(Payment)
