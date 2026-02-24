from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User

from .forms import RegisterForm, LoginForm, ProductForm, CheckoutForm
from .models import Product, Wishlist, Order, OrderItem


# ----------------------------------------------------
# HOME PAGE (Part 1)
# ----------------------------------------------------
def home(request):
    products = Product.objects.all().order_by("-created_at")
    return render(request, "market/home.html", {"products": products})


# ----------------------------------------------------
# REGISTER (Part 2)
# ----------------------------------------------------
def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data["username"],
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )
            login(request, user)
            messages.success(request, "Account created!")
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "market/register.html", {"form": form})


# ----------------------------------------------------
# LOGIN (Part 3)
# ----------------------------------------------------
def user_login(request):
    form = LoginForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        login(request, form.get_user())
        return redirect("home")

    return render(request, "market/login.html", {"form": form})


# ----------------------------------------------------
# LOGOUT
# ----------------------------------------------------
def user_logout(request):
    logout(request)
    return redirect("home")


# ----------------------------------------------------
# PRODUCT DETAIL (Part 4)
# ----------------------------------------------------
def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk)

    in_wishlist = (
        Wishlist.objects.filter(user=request.user, product=product).exists()
        if request.user.is_authenticated else False
    )

    return render(request, "market/product_detail.html", {
        "product": product,
        "in_wishlist": in_wishlist
    })


# ----------------------------------------------------
# ADD PRODUCT (Part 5)
# ----------------------------------------------------
@login_required
def add_product(request):
    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.owner = request.user
            product.save()
            messages.success(request, "Product added!")
            return redirect("home")
    else:
        form = ProductForm()

    return render(request, "market/add_product.html", {"form": form})


# ----------------------------------------------------
# EDIT PRODUCT (Part 6)
# ----------------------------------------------------
@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.owner != request.user:
        messages.error(request, "Not allowed!")
        return redirect("product_detail", pk=pk)

    if request.method == "POST":
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, "Product updated!")
            return redirect("product_detail", pk=pk)
    else:
        form = ProductForm(instance=product)

    return render(request, "market/edit_product.html", {
        "form": form,
        "product": product,
    })


# ----------------------------------------------------
# DELETE PRODUCT (Part 7)
# ----------------------------------------------------
@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if product.owner != request.user:
        messages.error(request, "Not allowed!")
        return redirect("product_detail", pk=pk)

    product.delete()
    messages.success(request, "Product deleted!")
    return redirect("home")


# ----------------------------------------------------
# DASHBOARD (Part 8)
# ----------------------------------------------------
@login_required
def dashboard(request):
    products = Product.objects.filter(owner=request.user)
    return render(request, "market/dashboard.html", {"products": products})


# ----------------------------------------------------
# WISHLIST (Part 9)
# ----------------------------------------------------
@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user)
    return render(request, "market/wishlist.html", {"wishlist": items})


@login_required
def add_to_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    messages.success(request, "Added to wishlist!")
    return redirect("product_detail", pk=pk)


@login_required
def remove_from_wishlist(request, pk):
    product = get_object_or_404(Product, pk=pk)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, "Removed from wishlist!")
    return redirect("wishlist")


# ----------------------------------------------------
# CART SYSTEM (Part 10–12)
# ----------------------------------------------------
def get_cart(request):
    return request.session.get("cart", {})


def cart(request):
    cart = get_cart(request)

    cart_items = []
    cart_total = 0

    for product_id, item in cart.items():
        product = Product.objects.get(id=product_id)
        quantity = item.get("quantity", 0)
        price = float(product.price)
        total_price = quantity * price

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "price": price,
            "total_price": total_price,
        })

        cart_total += total_price

    return render(request, "market/cart.html", {
        "cart_items": cart_items,
        "cart_total": cart_total,
    })


def add_to_cart(request, pk):
    cart = get_cart(request)

    if str(pk) in cart:
        cart[str(pk)]["quantity"] += 1
    else:
        cart[str(pk)] = {"quantity": 1}

    request.session["cart"] = cart
    messages.success(request, "Added to cart!")
    return redirect("product_detail", pk=pk)


# ----------------------------------------------------
# NEW — INCREASE / DECREASE QUANTITY
# ----------------------------------------------------
def increase_quantity(request, pk):
    cart = get_cart(request)

    if str(pk) in cart:
        cart[str(pk)]["quantity"] += 1

    request.session["cart"] = cart
    return redirect("cart")


def decrease_quantity(request, pk):
    cart = get_cart(request)

    if str(pk) in cart:
        if cart[str(pk)]["quantity"] > 1:
            cart[str(pk)]["quantity"] -= 1
        else:
            cart.pop(str(pk))  # remove item if qty becomes 0

    request.session["cart"] = cart
    return redirect("cart")


# ----------------------------------------------------
# UPDATE CART (fallback for manual quantity change)
# ----------------------------------------------------
def update_cart(request, pk):
    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        cart = get_cart(request)

        if quantity <= 0:
            cart.pop(str(pk), None)
        else:
            cart[str(pk)] = {"quantity": quantity}

        request.session["cart"] = cart

    return redirect("cart")


def remove_from_cart(request, pk):
    cart = get_cart(request)
    cart.pop(str(pk), None)
    request.session["cart"] = cart
    return redirect("cart")


def clear_cart(request):
    request.session["cart"] = {}
    return redirect("cart")


# ----------------------------------------------------
# CHECKOUT (Part 13)
# ----------------------------------------------------
@login_required
def checkout(request):
    cart = request.session.get("cart", {})

    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    cart_items = []
    total_amount = 0

    for product_id, item in cart.items():
        product = Product.objects.get(id=product_id)
        quantity = item.get("quantity", 0)
        price = float(product.price)
        total_price = quantity * price

        cart_items.append({
            "product": product,
            "quantity": quantity,
            "total_price": total_price,
        })

        total_amount += total_price

    # Attempt to auto-fill checkout form with last order details (if any)
    initial = {}
    last_order = Order.objects.filter(user=request.user).order_by("-created_at").first()
    if last_order:
        initial = {
            "full_name": last_order.full_name,
            "email": last_order.email if hasattr(last_order, "email") else "",
            "phone": last_order.phone if hasattr(last_order, "phone") else "",
            "address": last_order.address,
            "city": last_order.city,
            "state": last_order.state,
            "pincode": last_order.pincode,
            "landmark": last_order.landmark if hasattr(last_order, "landmark") else "",
        }

    form = CheckoutForm(initial=initial)

    return render(request, "market/checkout.html", {
        "cart_items": cart_items,
        "cart_total": total_amount,
        "form": form,
    })


# ----------------------------------------------------
# PLACE ORDER (Part 14)
# ----------------------------------------------------
@login_required
def place_order(request):
    if request.method != "POST":
        return redirect("checkout")

    cart = request.session.get("cart", {})
    if not cart:
        messages.error(request, "Cart is empty.")
        return redirect("cart")

    # validate checkout form data
    form = CheckoutForm(request.POST)
    if not form.is_valid():
        # If invalid, re-display checkout page with errors and current cart summary
        cart_items = []
        total_amount = 0
        for product_id, item in cart.items():
            product = Product.objects.get(id=product_id)
            quantity = item.get("quantity", 0)
            price = float(product.price)
            total_price = quantity * price

            cart_items.append({
                "product": product,
                "quantity": quantity,
                "total_price": total_price,
            })

            total_amount += total_price

        return render(request, "market/checkout.html", {
            "cart_items": cart_items,
            "cart_total": total_amount,
            "form": form,
        })

    # form is valid — create order
    cd = form.cleaned_data

    order = Order.objects.create(
        user=request.user,
        full_name=cd.get("full_name"),
        email=cd.get("email", ""),
        phone=cd.get("phone", ""),
        address=cd.get("address"),
        city=cd.get("city"),
        state=cd.get("state"),
        pincode=cd.get("pincode"),
        landmark=cd.get("landmark", ""),
        total_amount=0,  # will update after items added
    )

    total_amount = 0

    for product_id, item in cart.items():
        product = Product.objects.get(id=product_id)
        quantity = item.get("quantity", 0)
        price = float(product.price)
        total_price = quantity * price

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=price
        )

        total_amount += total_price

    order.total_amount = total_amount
    order.save()

    # clear the session cart
    request.session["cart"] = {}

    messages.success(request, "Order placed successfully!")
    return redirect("order_detail", order.id)


# ----------------------------------------------------
# MY ORDERS (Part 15)
# ----------------------------------------------------
@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "market/my_orders.html", {"orders": orders})


# ----------------------------------------------------
# ORDER DETAIL (Part 16)
# ----------------------------------------------------
@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = order.items.all()

    return render(request, "market/order_detail.html", {
        "order": order,
        "items": items
    })
