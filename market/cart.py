# market/cart.py
from decimal import Decimal
from django.conf import settings
from .models import Product

CART_SESSION_ID = "cart"

class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(CART_SESSION_ID)
        if not cart:
            cart = self.session[CART_SESSION_ID] = {}
        self.cart = cart

    def add(self, product, quantity=1, replace_quantity=False):
        """
        Add a product to the cart or update its quantity.
        product: Product instance
        quantity: int
        """
        product_id = str(product.id)
        if product_id not in self.cart:
            self.cart[product_id] = {
                "quantity": 0,
                "price": str(product.price),
                "name": product.name,
            }

        if replace_quantity:
            self.cart[product_id]["quantity"] = quantity
        else:
            self.cart[product_id]["quantity"] += quantity

        self.save()

    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
            self.save()

    def save(self):
        self.session[CART_SESSION_ID] = self.cart
        self.session.modified = True

    def clear(self):
        self.session[CART_SESSION_ID] = {}
        self.session.modified = True

    def __iter__(self):
        """
        Iterate over the items and convert price to Decimal and
        attach product instances
        """
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)
        products_map = {str(p.id): p for p in products}

        for pid, item in list(self.cart.items()):
            product = products_map.get(pid)
            if not product:
                # product removed from DB — skip it
                continue

            item_data = {
                "product": product,
                "quantity": item["quantity"],
                "price": Decimal(item["price"]),
                "total_price": Decimal(item["price"]) * item["quantity"],
            }
            yield item_data

    def __len__(self):
        return sum(item["quantity"] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item["price"]) * item["quantity"] for item in self.cart.values())
