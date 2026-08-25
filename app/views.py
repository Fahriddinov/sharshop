from django.shortcuts import render, get_object_or_404
from .models import Product
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.db.models import Q
from .models import *
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def home(request):
    products = Product.objects.all()
    return render(request, 'home.html', {'products': products})


def login_page(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password )

        if user is not None:
            login(request, user)
            return redirect("home")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login.html")

@login_required
def logout_page(request):
    logout(request)
    return redirect("home")



def register_page(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]
        phone = request.POST["phone"]
        password = request.POST["password"]

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect("register")

        if User.objects.filter(phone=phone).exists():
            messages.error(request, "Phone number already exists")
            return redirect("register")

        user = User.objects.create_user(
            username=username,
            email=email,
            phone=phone,
            password=password
        )

        login(request, user)
        return redirect("home")

    return render(request, "register.html")


def product_detail(request, pk):
    product = get_object_or_404(Product, id=pk)
    return render(request, 'product_detail.html', {'product': product})


@login_required
def cart(request):
    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    total = sum(
        item.product.price * item.quantity
        for item in cart.items.all()
    )

    return render(request, "cart.html", {
        "cart": cart,
        "total": total
    })


@login_required
def favorites(request):
    favorites = Favorite.objects.filter(user=request.user)
    return render(request, "favorites.html", {"favorites": favorites})


@login_required
def profile(request):

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items__product"
    ).order_by("-created_at")

    return render(request, "profile.html", {
        "orders": orders
    })


def search(request):

    query = request.GET.get("q", "")
    sort = request.GET.get("sort", "")

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query)
        )

    if sort == "price_low":
        products = products.order_by("price")

    elif sort == "price_high":
        products = products.order_by("-price")

    elif sort == "newest":
        products = products.order_by("-created_at")

    return render(request, "search.html", {
        "products": products,
        "query": query,
        "sort": sort
    })

@login_required
def add_cart(request, pk):
    product = get_object_or_404(Product, id=pk)
    cart, created = Cart.objects.get_or_create(user=request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)

    if not created:
        item.quantity += 1
        item.save()

    return redirect("cart")

@login_required
def add_favorite(request, pk):
    product = get_object_or_404(Product, id=pk)
    Favorite.objects.get_or_create(user=request.user, product=product)

    return redirect("favorites")

@login_required
def buy(request):
    cart, created = Cart.objects.get_or_create(user=request.user)

    if not cart.items.exists():
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    total = 0

    order = Order.objects.create(
        user=request.user,
        total_price=0
    )

    for item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )
        total += item.product.price * item.quantity

    order.total_price = total
    order.save()
    cart.items.all().delete()
    messages.success(request, "Order placed successfully!")

    return redirect("profile")

@login_required
def buy_now(request, pk):
    product = get_object_or_404(Product, id=pk)

    order = Order.objects.create(
        user=request.user,
        total_price=product.price
    )

    OrderItem.objects.create(
        order=order,
        product=product,
        quantity=1,
        price=product.price
    )

    messages.success(request, "Purchase completed successfully!")

    return redirect("profile")



from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect

from .models import Product, Order, OrderItem
from .services import send_order_to_telegram


@login_required
def buy_now(request, pk):

    product = get_object_or_404(
        Product,
        id=pk
    )

    if product.stock <= 0:
        return redirect("product_detail", pk=product.id)


    # Создаём заказ

    order = Order.objects.create(
        user=request.user,
        total_price=product.price,
        status="pending"
    )


    # Добавляем товар

    OrderItem.objects.create(
        order=order,
        product=product,
        quantity=1,
        price=product.price
    )


    # Уведомляем Telegram

    send_order_to_telegram(order)


    return redirect("profile")

@login_required
def remove_cart(request, pk):
    item = get_object_or_404(
        CartItem,
        id=pk,
        cart__user=request.user
    )

    item.delete()

    return redirect("cart")


@login_required
def remove_favorite(request, pk):
    favorite = get_object_or_404(
        Favorite,
        id=pk,
        user=request.user
    )

    favorite.delete()

    return redirect("favorites")


@login_required
def increase_cart(request, pk):
    item = get_object_or_404(
        CartItem,
        id=pk,
        cart__user=request.user
    )

    if item.quantity < item.product.stock:
        item.quantity += 1
        item.save()

    return redirect("cart")


@login_required
def decrease_cart(request, pk):
    item = get_object_or_404(
        CartItem,
        id=pk,
        cart__user=request.user
    )

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()

    return redirect("cart")