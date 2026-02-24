from django.urls import path
from . import views

urlpatterns = [

    # ---------- PART 1–3: Basic Pages ----------
    path("", views.home, name="home"),
    path("product/<int:pk>/", views.product_detail, name="product_detail"),

    # ---------- PART 4–5: Authentication ----------
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),

    # ---------- PART 6–7: Product Management ----------
    path("add-product/", views.add_product, name="add_product"),
    path("product/<int:pk>/edit/", views.edit_product, name="edit_product"),
    path("product/<int:pk>/delete/", views.delete_product, name="delete_product"),

    # ---------- PART 8: User Dashboard ----------
    path("dashboard/", views.dashboard, name="dashboard"),

    # ---------- PART 9: Wishlist Feature ----------
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/add/<int:pk>/", views.add_to_wishlist, name="add_to_wishlist"),
    path("wishlist/remove/<int:pk>/", views.remove_from_wishlist, name="remove_from_wishlist"),

    # ---------- PART 10–12: Cart Feature ----------
    path("cart/", views.cart, name="cart"),
    path("cart/add/<int:pk>/", views.add_to_cart, name="add_to_cart"),
    path("cart/update/<int:pk>/", views.update_cart, name="update_cart"),
    path("cart/remove/<int:pk>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/clear/", views.clear_cart, name="clear_cart"),

    # ---------- PART 13: Checkout ----------
    path("checkout/", views.checkout, name="checkout"),

    # ---------- PART 14: Place Order ----------
    path("place-order/", views.place_order, name="place_order"),

    # ---------- PART 15: My Orders ----------
    path("my-orders/", views.my_orders, name="my_orders"),

    # ---------- ✅ NEW PART 16: Order Detail (FIX for ERROR) ----------
    path("order/<int:order_id>/", views.order_detail, name="order_detail"),
]
