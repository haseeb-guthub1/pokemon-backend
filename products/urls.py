from django.urls import path
from products.views import *

urlpatterns =[
    path('',product_list_view),
    path("<int:id>/",product_detail_view),
    path("delete/<int:id>/",product_delete_view),
    path("create/",product_create_view),
    path("update/<int:id>/",product_update_view),
    path("product-image/",product_image_upload_view),
    path("product-image/<int:id>/",get_product_image)


]

