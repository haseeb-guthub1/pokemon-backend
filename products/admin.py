from django.contrib import admin

from products.models import category, product, ProductVariant, productimage

admin.site.register(category)
admin.site.register(product)
admin.site.register(ProductVariant)
admin.site.register(productimage)
