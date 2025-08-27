from django.urls import path
from .views import (
    user_list_create,
    user_detail,
    address_list_create,
    address_detail,
    login_view,
    logout_view,
)

urlpatterns = [
    path("", user_list_create, name="user-list-create"),
    path("users/<int:pk>/", user_detail, name="user-detail"),
    path("addresses/", address_list_create, name="address-list-create"),
    path("addresses/<int:pk>/", address_detail, name="address-detail"),

    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
]
