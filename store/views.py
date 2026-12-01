from decimal import Decimal

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import transaction
from django.db.models import Q, Sum
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .forms import BookingForm
from .models import (
    Category, Country, Product, Recipe, Order, OrderItem, Wishlist,
    ContactMessage, SellerProfile, SellerWallet, RewardTransaction,
    CommissionSetting, CustomerWallet, CustomerRewardTransaction, Booking,
)


# =========================================================
# HELPERS
# =========================================================

def _is_staff(user):
    return user.is_authenticated and user.is_staff


def _cart_data(request):
    cart_session = request.session.get("cart", {})
    if not isinstance(cart_session, dict):
        cart_session = {}
        request.session["cart"] = {}

    product_ids = [int(key) for key in cart_session if str(key).isdigit()]
    products = Product.objects.filter(
        id__in=product_ids, is_active=True
    ).select_related("category", "country")

    items = []
    for product in products:
        try:
            quantity = int(cart_session.get(str(product.pk), 0))
        except (TypeError, ValueError):
            continue
        if quantity <= 0 or product.stock <= 0:
            continue
        quantity = min(quantity, product.stock)
        items.append({
            "product": product,
            "quantity": quantity,
            "line_total": product.price * quantity,
        })

    subtotal = sum(
        (item["line_total"] for item in items),
        Decimal("0.00")
    )
    return items, subtotal


def _cart_count(request):
    cart_session = request.session.get("cart", {})
    if not isinstance(cart_session, dict):
        return 0
    count = 0
    for quantity in cart_session.values():
        try:
            count += max(0, int(quantity))
        except (TypeError, ValueError):
            continue
    return count


def _checkout_context(items, subtotal, data=None):
    context = {
        "countries": Country.objects.all(),
        "cart_items": items,
        "items": items,
        "subtotal": subtotal,
        "total": subtotal,
    }
    if data:
        context["form_data"] = data
    return context


def _get_quantity(request):
    try:
        quantity = int(request.POST.get("quantity", "1"))
    except (TypeError, ValueError):
        return None
    if quantity < 1 or quantity > 10000:
        return None
    return quantity


def _accessible_orders(request):
    guest_orders = request.session.get("guest_orders", [])
    if not isinstance(guest_orders, list):
        guest_orders = []

    if request.user.is_authenticated:
        return Order.objects.filter(
            Q(user=request.user) | Q(order_number__in=guest_orders)
        ).select_related("shipping_country")

    return Order.objects.filter(
        order_number__in=guest_orders
    ).select_related("shipping_country")


# =========================================================
# REWARD POINT HELPERS
# =========================================================

def _points_rate():
    setting = CommissionSetting.objects.filter(
        is_active=True
    ).order_by("-updated_at").first()
    return setting.reward_points_per_100_currency if setting else 1


def _customer_wallet(user, currency):
    wallet, _ = CustomerWallet.objects.get_or_create(
        user=user, currency=currency
    )
    return wallet


def _seller_wallet(seller, currency):
    wallet, _ = SellerWallet.objects.get_or_create(
        seller=seller, currency=currency
    )
    return wallet


def _calculate_reward_points(amount):
    return int((Decimal(amount) / Decimal("100")) * _points_rate())


def _settle_order_rewards(order):
    """Credit customer and seller rewards once an order is Delivered and Paid."""
    if order.status != "Delivered" or order.payment_status != "Paid":
        return

    if order.user_id:
        wallet = _customer_wallet(order.user, order.currency)
        already_earned = CustomerRewardTransaction.objects.filter(
            order=order, transaction_type="Earn"
        ).exists()

        if not already_earned:
            points = _calculate_reward_points(
                order.total + order.points_discount
            )
            if points:
                CustomerRewardTransaction.objects.create(
                    wallet=wallet,
                    order=order,
                    points=points,
                    transaction_type="Earn",
                    status="Available",
                    description=_("Reward for order %(order_number)s") % {
                        "order_number": order.order_number
                    },
                )
                wallet.available_points += points
                wallet.save(update_fields=["available_points", "updated_at"])

    for item in order.items.select_related("seller").all():
        if not item.seller:
            continue
        if RewardTransaction.objects.filter(order_item=item).exists():
            continue

        points = _calculate_reward_points(item.line_total)
        if points:
            wallet = _seller_wallet(item.seller, order.currency)
            RewardTransaction.objects.create(
                seller=item.seller,
                order_item=item,
                points=points,
                status="Available",
                description=_("Reward for order %(order_number)s") % {
                    "order_number": order.order_number
                },
            )
            wallet.available_points += points
            wallet.save(update_fields=["available_points", "updated_at"])


# =========================================================
# HOME
# =========================================================

def home(request):
    context = {
        "featured_countries": Country.objects.all()[:8],
        "categories": Category.objects.all()[:8],
        "featured_products": Product.objects.filter(
            is_active=True
        ).select_related("category", "country")[:8],
        "featured_recipes": Recipe.objects.select_related("country")[:4],
    }
    return render(request, "store/home.html", context)


# =========================================================
# SHOP
# =========================================================

def shop(request):
    products = Product.objects.filter(
        is_active=True
    ).select_related("category", "country")

    query = request.GET.get("q", "").strip()[:120]
    category_slug = request.GET.get("category", "").strip()[:100]
    country_id = request.GET.get("country", "").strip()
    sort = request.GET.get("sort", "newest").strip()

    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if country_id.isdigit():
        products = products.filter(country_id=int(country_id))

    product_count = products.count()
    sort_options = {
        "newest": "-created_at",
        "oldest": "created_at",
        "price_low": "price",
        "price_high": "-price",
        "name": "name",
    }
    selected_sort = sort if sort in sort_options else "newest"
    products = products.order_by(sort_options[selected_sort])

    context = {
        "products": products,
        "product_count": product_count,
        "categories": Category.objects.all(),
        "countries": Country.objects.all(),
        "query": query,
        "selected_category": category_slug,
        "selected_country": country_id,
        "selected_sort": selected_sort,
    }
    return render(request, "store/shop.html", context)


# =========================================================
# CATEGORIES AND COUNTRIES
# =========================================================

def categories(request):
    return render(
        request, "store/categories.html",
        {"categories": Category.objects.all()}
    )


def countries(request):
    query = request.GET.get("q", "").strip()[:120]
    country_list = Country.objects.all()
    if query:
        country_list = country_list.filter(name__icontains=query)
    return render(
        request, "store/countries.html",
        {"countries": country_list, "query": query}
    )


def country_store(request, slug):
    country = get_object_or_404(Country, slug=slug)
    products = Product.objects.filter(
        country=country, is_active=True
    ).select_related("category", "country")

    query = request.GET.get("q", "").strip()[:120]
    category_slug = request.GET.get("category", "").strip()[:100]
    sort = request.GET.get("sort", "").strip()

    if query:
        products = products.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(ingredients_info__icontains=query)
        )
    if category_slug and category_slug != "all":
        products = products.filter(category__slug=category_slug)

    sort_options = {
        "": "-created_at",
        "price_low": "price",
        "price_high": "-price",
        "name": "name",
    }
    selected_sort = sort if sort in sort_options else ""
    products = products.order_by(sort_options[selected_sort])

    product_count = products.count()
    category_list = Category.objects.filter(
        products__country=country,
        products__is_active=True
    ).distinct()

    return render(
        request,
        "store/country_store.html",
        {
            "country": country,
            "products": products,
            "product_count": product_count,
            "categories": category_list,
            "query": query,
            "selected_category": category_slug,
            "selected_sort": selected_sort,
        },
    )


# =========================================================
# PRODUCT DETAIL
# =========================================================

def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category", "country"),
        slug=slug,
        is_active=True,
    )
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True,
    ).exclude(pk=product.pk).select_related("category", "country")[:4]

    is_wishlisted = False
    if request.user.is_authenticated:
        is_wishlisted = Wishlist.objects.filter(
            user=request.user, product=product
        ).exists()

    return render(
        request,
        "store/product_detail.html",
        {
            "product": product,
            "related_products": related_products,
            "is_wishlisted": is_wishlisted,
        },
    )


# =========================================================
# CART
# =========================================================

def cart(request):
    if request.method == "POST":
        product_id = request.POST.get("product_id", "").strip()
        if not product_id.isdigit():
            return HttpResponseBadRequest(_("Invalid product"))
        return add_product_to_session(request, int(product_id))

    items, subtotal = _cart_data(request)
    return render(
        request,
        "store/cart.html",
        {
            "cart_items": items,
            "items": items,
            "subtotal": subtotal,
            "total": subtotal,
        },
    )


def add_product_to_session(request, product_id):
    product = get_object_or_404(
        Product, pk=product_id, is_active=True
    )
    quantity = _get_quantity(request)

    if quantity is None:
        messages.error(request, _("Please enter a valid quantity."))
        return redirect("product_detail", slug=product.slug)
    if product.stock <= 0:
        messages.error(request, _("This product is out of stock."))
        return redirect("product_detail", slug=product.slug)

    cart_session = request.session.get("cart", {})
    if not isinstance(cart_session, dict):
        cart_session = {}

    try:
        current_quantity = int(cart_session.get(str(product_id), 0))
    except (TypeError, ValueError):
        current_quantity = 0

    new_quantity = current_quantity + quantity
    if new_quantity > product.stock:
        messages.error(
            request,
            _("Only %(stock)s items are available.") % {
                "stock": product.stock
            },
        )
        return redirect("product_detail", slug=product.slug)

    cart_session[str(product_id)] = new_quantity
    request.session["cart"] = cart_session
    request.session.modified = True

    messages.success(
        request,
        _("%(product)s added to your cart.") % {
            "product": product.name
        },
    )
    return redirect("cart")


@require_POST
def add_to_cart(request, product_id):
    return add_product_to_session(request, product_id)


@require_POST
def update_cart(request, product_id):
    product = get_object_or_404(
        Product, pk=product_id, is_active=True
    )
    quantity = _get_quantity(request)

    if quantity is None:
        messages.error(request, _("Please enter a valid quantity."))
        return redirect("cart")
    if quantity > product.stock:
        messages.error(
            request,
            _("Only %(stock)s items are available.") % {
                "stock": product.stock
            },
        )
        return redirect("cart")

    cart_session = request.session.get("cart", {})
    if not isinstance(cart_session, dict):
        cart_session = {}
    if str(product_id) not in cart_session:
        messages.error(request, _("This product is not in your cart."))
        return redirect("cart")

    cart_session[str(product_id)] = quantity
    request.session["cart"] = cart_session
    request.session.modified = True
    messages.success(request, _("Cart updated."))
    return redirect("cart")


@require_POST
def remove_from_cart(request, product_id):
    cart_session = request.session.get("cart", {})
    if not isinstance(cart_session, dict):
        cart_session = {}
    cart_session.pop(str(product_id), None)
    request.session["cart"] = cart_session
    request.session.modified = True
    messages.success(request, _("Product removed from cart."))
    return redirect("cart")


# =========================================================
# CHECKOUT
# =========================================================

def checkout(request):
    items, subtotal = _cart_data(request)
    if not items:
        messages.warning(request, _("Your cart is empty."))
        return redirect("cart")

    currencies = {item["product"].currency for item in items}
    if len(currencies) != 1:
        messages.error(
            request,
            _("Please purchase products with the same currency together."),
        )
        return redirect("cart")
    currency = next(iter(currencies))

    customer_wallet = None
    if request.user.is_authenticated:
        customer_wallet = CustomerWallet.objects.filter(
            user=request.user, currency=currency
        ).first()

    if request.method == "POST":
        fields = [
            "full_name", "email", "city", "address",
            "postal_code", "phone",
        ]
        data = {
            field: request.POST.get(field, "").strip()
            for field in fields
        }
        country_id = request.POST.get("country", "").strip()
        payment_method = request.POST.get("payment_method", "cod")
        points_raw = request.POST.get("points_to_use", "0").strip()

        errors = []
        try:
            points_to_use = int(points_raw or "0")
            if points_to_use < 0:
                raise ValueError
        except (TypeError, ValueError):
            points_to_use = 0
            errors.append(_("Please enter a valid number of reward points."))

        points_discount = Decimal("0.00")
        if points_to_use:
            if not request.user.is_authenticated:
                errors.append(_("Please log in to use reward points."))
            elif (
                not customer_wallet
                or points_to_use > customer_wallet.available_points
            ):
                errors.append(
                    _("You do not have enough available reward points.")
                )
            else:
                points_discount = min(Decimal(points_to_use), subtotal)
                points_to_use = int(points_discount)

        if any(not value for value in data.values()):
            errors.append(_("Please complete all delivery information."))
        if len(data["full_name"]) > 200:
            errors.append(_("Name is too long."))
        if len(data["email"]) > 254:
            errors.append(_("Email address is too long."))
        if len(data["city"]) > 120:
            errors.append(_("City name is too long."))
        if len(data["address"]) > 2000:
            errors.append(_("Address is too long."))
        if len(data["postal_code"]) > 30:
            errors.append(_("Postal code is too long."))
        if len(data["phone"]) > 40:
            errors.append(_("Phone number is too long."))

        try:
            validate_email(data["email"])
        except ValidationError:
            errors.append(_("Please enter a valid email address."))

        if payment_method != "cod":
            errors.append(
                _("Online payment is not configured. Choose Cash on Delivery.")
            )

        country = None
        if country_id.isdigit():
            country = Country.objects.filter(pk=int(country_id)).first()
        if not country:
            errors.append(_("Please select a valid country."))

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(
                request,
                "store/checkout.html",
                {
                    **_checkout_context(items, subtotal, data),
                    "available_points": (
                        customer_wallet.available_points
                        if customer_wallet else 0
                    ),
                    "points_to_use": points_to_use,
                    "points_discount": points_discount,
                },
            )

        try:
            with transaction.atomic():
                locked_wallet = None
                if points_to_use and customer_wallet:
                    locked_wallet = CustomerWallet.objects.select_for_update().get(
                        pk=customer_wallet.pk
                    )
                    if locked_wallet.available_points < points_to_use:
                        raise ValueError(
                            _("Your reward point balance changed. Please try again.")
                        )

                order = Order.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    full_name=data["full_name"],
                    email=data["email"],
                    city=data["city"],
                    address=data["address"],
                    postal_code=data["postal_code"],
                    phone=data["phone"],
                    shipping_country=country,
                    payment_method="cod",
                    currency=currency,
                    total=max(
                        Decimal("0.00"), subtotal - points_discount
                    ),
                    points_redeemed=points_to_use,
                    points_discount=points_discount,
                    status="Pending",
                )

                if points_to_use and locked_wallet:
                    locked_wallet.available_points -= points_to_use
                    locked_wallet.save(
                        update_fields=["available_points", "updated_at"]
                    )
                    CustomerRewardTransaction.objects.create(
                        wallet=locked_wallet,
                        order=order,
                        points=points_to_use,
                        transaction_type="Redeem",
                        status="Available",
                        description=_(
                            "Points used for order %(order_number)s"
                        ) % {
                            "order_number": order.order_number
                        },
                    )

                order_items = []
                for item in items:
                    product = Product.objects.select_for_update().get(
                        pk=item["product"].pk
                    )
                    quantity = item["quantity"]

                    if not product.is_active:
                        raise ValueError(
                            _("%(product)s is no longer available.") % {
                                "product": product.name
                            }
                        )
                    if product.stock < quantity:
                        raise ValueError(
                            _("Not enough stock for %(product)s. Available: %(stock)s.") % {
                                "product": product.name,
                                "stock": product.stock,
                            }
                        )

                    product.stock -= quantity
                    product.save(update_fields=["stock"])
                    order_items.append(
                        OrderItem(
                            order=order,
                            product=product,
                            seller=product.seller,
                            quantity=quantity,
                            unit_price=product.price,
                        )
                    )

                OrderItem.objects.bulk_create(order_items)

        except ValueError as error:
            messages.error(request, str(error))
            return redirect("cart")

        request.session["cart"] = {}
        guest_orders = request.session.get("guest_orders", [])
        if not isinstance(guest_orders, list):
            guest_orders = []
        guest_orders.append(str(order.order_number))
        request.session["guest_orders"] = guest_orders
        request.session.modified = True

        messages.success(
            request,
            _("Your order has been placed successfully!")
        )
        return redirect("order_success", order_number=order.order_number)

    checkout_context = _checkout_context(items, subtotal)
    checkout_context["available_points"] = (
        customer_wallet.available_points if customer_wallet else 0
    )
    return render(request, "store/checkout.html", checkout_context)


# =========================================================
# ORDER SUCCESS, DETAIL, MY ORDERS AND TRACKING
# =========================================================

def order_success(request, order_number):
    order = get_object_or_404(
        _accessible_orders(request), order_number=order_number
    )
    return render(
        request, "store/order_success.html", {"order": order}
    )


def order_detail(request, order_number):
    order = get_object_or_404(
        _accessible_orders(request), order_number=order_number
    )

    customer_reward_points = 0
    if order.user_id:
        customer_reward_points = (
            CustomerRewardTransaction.objects.filter(
                order=order,
                transaction_type="Earn",
                status="Available",
            ).aggregate(total=Sum("points"))["total"] or 0
        )

    seller_reward_points = (
        RewardTransaction.objects.filter(
            order_item__order=order,
            status="Available",
        ).aggregate(total=Sum("points"))["total"] or 0
    )

    return render(
        request,
        "store/order_detail.html",
        {
            "order": order,
            "customer_reward_points": customer_reward_points,
            "seller_reward_points": seller_reward_points,
        },
    )


def my_orders(request):
    orders = _accessible_orders(request)
    return render(
        request, "store/my_orders.html", {"orders": orders}
    )


def tracking(request):
    order = None
    order_number = (
        request.GET.get("order", "")
        or request.GET.get("order_number", "")
    ).strip()

    if order_number:
        order = _accessible_orders(request).filter(
            order_number=order_number
        ).first()
        if not order:
            messages.warning(
                request,
                _("Order not found or you do not have permission to view it."),
            )

    return render(
        request, "store/tracking.html", {"order": order}
    )


# =========================================================
# RECIPES
# =========================================================

def recipes(request):
    recipe_list = Recipe.objects.select_related("country").all()
    query = request.GET.get("q", "").strip()[:120]
    country_slug = request.GET.get("country", "").strip()
    difficulty = request.GET.get("difficulty", "").strip()

    if query:
        recipe_list = recipe_list.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(ingredients__icontains=query)
        )
    if country_slug:
        recipe_list = recipe_list.filter(country__slug=country_slug)

    valid_difficulties = {
        value for value, label in Recipe.DIFFICULTY_CHOICES
    }
    if difficulty in valid_difficulties:
        recipe_list = recipe_list.filter(difficulty=difficulty)

    return render(
        request,
        "store/recipes.html",
        {
            "recipes": recipe_list,
            "countries": Country.objects.all(),
            "query": query,
            "selected_country": country_slug,
            "selected_difficulty": difficulty,
        },
    )


def recipe_detail(request, slug):
    recipe = get_object_or_404(
        Recipe.objects.select_related("country"), slug=slug
    )
    related_recipes = Recipe.objects.filter(
        country=recipe.country
    ).exclude(pk=recipe.pk)[:4]
    return render(
        request,
        "store/recipe_detail.html",
        {
            "recipe": recipe,
            "related_recipes": related_recipes,
        },
    )


# =========================================================
# AUTHENTICATION
# =========================================================

def login_view(request):
    if request.user.is_authenticated:
        return redirect("profile")

    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, _("Welcome back!"))
            return redirect("profile")
        messages.error(
            request, _("Please check your username and password.")
        )

    return render(request, "store/login.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, _("You have logged out."))
    return redirect("home")


def register(request):
    if request.user.is_authenticated:
        return redirect("profile")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                _("Your account has been created successfully!")
            )
            return redirect("profile")
        messages.error(
            request,
            _("Please correct the errors in the registration form."),
        )

    return render(request, "store/register.html", {"form": form})


# =========================================================
# PROFILE AND CUSTOMER REWARDS
# =========================================================

@login_required
def profile(request):
    return render(
        request, "store/profile.html", {"user": request.user}
    )


@login_required
def my_rewards(request):
    return render(
        request,
        "store/my_rewards.html",
        {
            "wallets": CustomerWallet.objects.filter(user=request.user),
            "transactions": CustomerRewardTransaction.objects.filter(
                wallet__user=request.user
            ).select_related("order", "wallet"),
        },
    )


# =========================================================
# WISHLIST
# =========================================================

@login_required
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(
        user=request.user
    ).select_related(
        "product", "product__category", "product__country"
    )
    products = [
        item.product for item in wishlist_items if item.product.is_active
    ]
    return render(
        request,
        "store/wishlist.html",
        {
            "wishlist_items": wishlist_items,
            "products": products,
        },
    )


@login_required
@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(
        Product, pk=product_id, is_active=True
    )
    item = Wishlist.objects.filter(
        user=request.user, product=product
    ).first()

    if item:
        item.delete()
        messages.success(request, _("Removed from your wishlist."))
    else:
        Wishlist.objects.create(user=request.user, product=product)
        messages.success(request, _("Added to your wishlist."))

    return redirect(request.POST.get("next") or "wishlist")


# =========================================================
# SELLER DASHBOARD
# =========================================================

@login_required
def seller_dashboard(request):
    is_staff = request.user.is_staff
    seller = SellerProfile.objects.filter(
        user=request.user,
        is_active=True,
        is_approved=True,
    ).first()

    if not is_staff and not seller:
        messages.error(
            request, _("You do not have an approved seller account.")
        )
        return redirect("profile")

    if is_staff:
        products = Product.objects.all()
        order_items = OrderItem.objects.select_related(
            "order", "product", "seller", "order__user"
        )
        orders = Order.objects.all()
        wallet = None
        seller_total_earned_points = 0
        seller_available_points = 0
    else:
        products = Product.objects.filter(seller=seller)
        order_items = OrderItem.objects.filter(
            seller=seller
        ).select_related("order", "product", "order__user")
        orders = Order.objects.filter(
            items__seller=seller
        ).distinct()
        wallet = SellerWallet.objects.filter(
            seller=seller, currency="JPY"
        ).first()

        seller_total_earned_points = (
            RewardTransaction.objects.filter(
                seller=seller,
                status="Available",
            ).aggregate(total=Sum("points"))["total"] or 0
        )
        seller_available_points = (
            wallet.available_points if wallet else 0
        )

    context = {
        "seller": seller,
        "seller_wallet": wallet,
        "products": products,
        "seller_order_items": order_items.order_by(
            "-order__created_at"
        )[:50],
        "seller_total_earned_points": seller_total_earned_points,
        "seller_available_points": seller_available_points,
        "revenue_by_currency": orders.exclude(
            status="Cancelled"
        ).values("currency").annotate(
            total=Sum("total")
        ).order_by("currency"),
        "total_products": products.count(),
        "total_orders": orders.count(),
        "total_customers": orders.values("email").distinct().count(),
        "recent_orders": orders.select_related(
            "user", "shipping_country"
        )[:10],
    }
    return render(request, "store/seller_dashboard.html", context)


# =========================================================
# SELLER ORDER DETAIL
# =========================================================

@login_required
def seller_order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.select_related("shipping_country"),
        order_number=order_number,
    )
    seller = SellerProfile.objects.filter(
        user=request.user,
        is_active=True,
        is_approved=True,
    ).first()

    if not request.user.is_staff:
        if not seller:
            raise Http404(_("Seller account not found."))
        seller_items = order.items.filter(
            seller=seller
        ).select_related("product", "seller")
        if not seller_items.exists():
            raise Http404(_("Order not found."))
    else:
        seller_items = order.items.select_related("product", "seller")

    if request.method == "POST":
        if not request.user.is_staff:
            messages.error(
                request,
                _("Only administrators can update order status.")
            )
            return redirect(
                "seller_order_detail",
                order_number=order.order_number,
            )

        new_status = request.POST.get("status", order.status)
        new_payment_status = request.POST.get(
            "payment_status", order.payment_status
        )
        valid_statuses = {
            value for value, label in Order.STATUS
        }
        valid_payments = {
            value for value, label in Order.PAYMENT_STATUS
        }

        if (
            new_status not in valid_statuses
            or new_payment_status not in valid_payments
        ):
            messages.error(
                request,
                _("Invalid order or payment status.")
            )
        else:
            with transaction.atomic():
                locked_order = Order.objects.select_for_update().get(
                    pk=order.pk
                )
                locked_order.status = new_status
                locked_order.payment_status = new_payment_status
                locked_order.save(
                    update_fields=["status", "payment_status"]
                )
                _settle_order_rewards(locked_order)

            messages.success(
                request,
                _(
                    "Order updated successfully. "
                    "Eligible reward points credited."
                ),
            )
            return redirect(
                "seller_order_detail",
                order_number=order.order_number,
            )

    seller_reward_points = 0
    if seller:
        seller_reward_points = (
            RewardTransaction.objects.filter(
                order_item__order=order,
                seller=seller,
                status="Available",
            ).aggregate(total=Sum("points"))["total"] or 0
        )

    return render(
        request,
        "store/seller_order_detail.html",
        {
            "order": order,
            "seller": seller,
            "seller_order_items": seller_items,
            "seller_reward_points": seller_reward_points,
        },
    )


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@login_required
@user_passes_test(_is_staff)
def admin_dashboard(request):
    orders = Order.objects.all()
    total_revenue = orders.exclude(
        status="Cancelled"
    ).aggregate(total=Sum("total"))["total"] or Decimal("0.00")

    context = {
        "total_products": Product.objects.count(),
        "total_categories": Category.objects.count(),
        "total_countries": Country.objects.count(),
        "total_recipes": Recipe.objects.count(),
        "total_orders": orders.count(),
        "total_revenue": total_revenue,
        "recent_orders": orders.select_related(
            "user", "shipping_country"
        )[:10],
    }
    return render(request, "store/dashboard.html", context)


# =========================================================
# ABOUT, CONTACT, FAQ, POLICIES
# =========================================================

def about(request):
    return render(request, "store/about.html")


def contact(request):
    if request.method == "POST":
        data = {
            "name": request.POST.get("name", "").strip(),
            "email": request.POST.get("email", "").strip(),
            "subject": request.POST.get("subject", "").strip(),
            "message": request.POST.get("message", "").strip(),
        }
        errors = []

        if not all(data.values()):
            errors.append(_("Please complete all contact fields."))
        if len(data["name"]) > 150:
            errors.append(_("Name is too long."))
        if len(data["email"]) > 254:
            errors.append(_("Email address is too long."))
        if len(data["subject"]) > 200:
            errors.append(_("Subject is too long."))
        if len(data["message"]) > 5000:
            errors.append(_("Message is too long."))

        try:
            validate_email(data["email"])
        except ValidationError:
            errors.append(_("Please enter a valid email address."))

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(
                request, "store/contact.html", {"form_data": data}
            )

        ContactMessage.objects.create(**data)
        messages.success(
            request,
            _("Thank you! Your message has been received.")
        )
        return redirect("contact")

    return render(request, "store/contact.html")


def faq(request):
    return render(request, "store/faq.html")


def privacy_policy(request):
    return render(request, "store/privacy_policy.html")


def terms_conditions(request):
    return render(request, "store/terms_conditions.html")


# =========================================================
# RESTAURANT TABLE BOOKING
# =========================================================

def booking_view(request):
    """
    Save a restaurant booking.
    If the customer is logged in, connect the booking to that account.
    Guest bookings are still allowed and will have user=None.
    """
    if request.method == "POST":
        form = BookingForm(request.POST)
        if form.is_valid():
            booking = form.save(commit=False)

            if request.user.is_authenticated:
                booking.user = request.user

            booking.save()

            messages.success(
                request,
                _("Your booking request was submitted successfully!"),
            )
            return render(
                request,
                "store/booking.html",
                {
                    "form": BookingForm(),
                    "success": True,
                    "booking": booking,
                },
            )
    else:
        form = BookingForm()

    return render(
        request,
        "store/booking.html",
        {
            "form": form,
            "success": False,
        },
    )


@login_required
def my_bookings(request):
    """
    Show only restaurant bookings that belong to the logged-in customer.
    """
    bookings = Booking.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "store/my_bookings.html",
        {
            "bookings": bookings,
        },
    )