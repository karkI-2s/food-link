
import uuid

from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _


# =========================================================
# SELLER PROFILE
# =========================================================

class SellerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="seller_profile"
    )

    business_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    address = models.TextField(blank=True)

    country = models.ForeignKey(
        "Country",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sellers"
    )

    logo = models.ImageField(
        upload_to="sellers/logos/",
        blank=True
    )

    is_approved = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.business_name


# =========================================================
# CATEGORY
# =========================================================

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    image = models.ImageField(
        upload_to="categories/",
        blank=True
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


# =========================================================
# COUNTRY
# =========================================================

class Country(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    flag = models.CharField(max_length=12, blank=True)
    image = models.ImageField(
        upload_to="countries/",
        blank=True
    )

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "countries"

    def __str__(self):
        return self.name


# =========================================================
# PRODUCT
# =========================================================

class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )

    currency = models.CharField(
        max_length=8,
        default="JPY"
    )

    stock = models.PositiveIntegerField(default=0)

    image = models.ImageField(
        upload_to="products/",
        blank=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products"
    )

    country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="products"
    )

    # Seller who owns this product.
    # Nullable so old products remain valid.
    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="products"
    )

    # Countries where this product may be shipped.
    # Empty means shipping restrictions have not been configured.
    shipping_countries = models.ManyToManyField(
        Country,
        blank=True,
        related_name="shippable_products"
    )

    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    ingredients_info = models.TextField(blank=True)
    allergens = models.TextField(blank=True)

    expiry_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse(
            "product_detail",
            kwargs={"slug": self.slug}
        )


# =========================================================
# RECIPE
# =========================================================

class Recipe(models.Model):

    DIFFICULTY_CHOICES = [
        ("Easy", _("Easy")),
        ("Medium", _("Medium")),
        ("Hard", _("Hard")),
    ]

    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)

    country = models.ForeignKey(
        Country,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recipes"
    )

    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_recipes"
    )

    description = models.TextField(blank=True)

    # Kept for compatibility with your existing recipes.
    ingredients = models.TextField(blank=True)
    instructions = models.TextField(blank=True)

    preparation_time = models.PositiveIntegerField(default=15)
    cooking_time = models.PositiveIntegerField(default=30)
    servings = models.PositiveIntegerField(default=2)

    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES,
        default="Easy"
    )

    video_url = models.URLField(blank=True)

    video_file = models.FileField(
        upload_to="recipes/videos/",
        blank=True
    )

    image = models.ImageField(
        upload_to="recipes/",
        blank=True
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


# =========================================================
# RECIPE INGREDIENTS
# =========================================================

class RecipeIngredient(models.Model):

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_ingredients"
    )

    # Link to a product customers can buy.
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="used_in_recipes"
    )

    ingredient_name = models.CharField(max_length=200)

    quantity = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=1
    )

    unit = models.CharField(
        max_length=40,
        blank=True
    )

    is_optional = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.ingredient_name} - {self.recipe.name}"


# =========================================================
# RECIPE KITCHEN TOOLS
# =========================================================

class RecipeTool(models.Model):

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name="recipe_tools"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="used_as_recipe_tool"
    )

    tool_name = models.CharField(max_length=200)

    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.tool_name} - {self.recipe.name}"


# =========================================================
# ORDER
# =========================================================

class Order(models.Model):

    STATUS = [
        ("Pending", _("Pending")),
        ("Confirmed", _("Confirmed")),
        ("Shipped", _("Shipped")),
        ("Delivered", _("Delivered")),
        ("Cancelled", _("Cancelled")),
    ]

    PAYMENT_STATUS = [
        ("Pending", _("Pending")),
        ("Paid", _("Paid")),
        ("Refunded", _("Refunded")),
    ]

    order_number = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="marketplace_orders"
    )

    full_name = models.CharField(max_length=200)
    email = models.EmailField()

    shipping_country = models.ForeignKey(
        Country,
        on_delete=models.PROTECT,
        related_name="orders"
    )

    city = models.CharField(max_length=120)
    address = models.TextField()
    postal_code = models.CharField(max_length=30)
    phone = models.CharField(max_length=40)

    payment_method = models.CharField(
        max_length=30,
        default="cod"
    )

    currency = models.CharField(
        max_length=8,
        default="JPY"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS,
        default="Pending"
    )

    paid_at = models.DateTimeField(
        null=True,
        blank=True
    )

    total = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    points_redeemed = models.PositiveIntegerField(default=0)

    points_discount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return str(self.order_number)


# =========================================================
# ORDER ITEM
# =========================================================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items"
    )

    # Seller snapshot for the sale.
    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="order_items"
    )

    quantity = models.PositiveIntegerField()

    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    commission_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    seller_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00")
    )

    def __str__(self):
        return f"{self.product} x {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


# =========================================================
# SELLER WALLET
# =========================================================

class SellerWallet(models.Model):

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="wallets"
    )

    currency = models.CharField(
        max_length=8,
        default="JPY"
    )

    pending_earnings = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00")
    )

    available_earnings = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00")
    )

    pending_points = models.PositiveIntegerField(default=0)
    available_points = models.PositiveIntegerField(default=0)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["seller", "currency"],
                name="unique_seller_wallet_currency"
            )
        ]

    def __str__(self):
        return f"{self.seller} - {self.currency}"


# =========================================================
# REWARD TRANSACTION
# =========================================================

class RewardTransaction(models.Model):

    STATUS = [
        ("Pending", _("Pending")),
        ("Available", _("Available")),
        ("Reversed", _("Reversed")),
    ]

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="reward_transactions"
    )

    order_item = models.OneToOneField(
        OrderItem,
        on_delete=models.PROTECT,
        related_name="reward_transaction"
    )

    points = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    description = models.CharField(
        max_length=255,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.seller} - {self.points} points"


# =========================================================
# COMMISSION TRANSACTION
# =========================================================

class CommissionTransaction(models.Model):

    order_item = models.OneToOneField(
        OrderItem,
        on_delete=models.PROTECT,
        related_name="commission_transaction"
    )

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.SET_NULL,
        null=True,
        related_name="commission_transactions"
    )

    currency = models.CharField(max_length=8, default="JPY")

    gross_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    commission_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Commission - {self.commission_amount}"


# =========================================================
# WITHDRAWAL REQUEST
# =========================================================

class WithdrawalRequest(models.Model):

    STATUS = [
        ("Pending", _("Pending")),
        ("Approved", _("Approved")),
        ("Rejected", _("Rejected")),
        ("Paid", _("Paid")),
    ]

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="withdrawal_requests"
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("1.00"))]
    )

    currency = models.CharField(max_length=8, default="JPY")

    payment_method = models.CharField(
        max_length=50,
        blank=True
    )

    payment_reference = models.CharField(
        max_length=200,
        blank=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    admin_note = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.seller} - {self.amount} {self.currency}"


# =========================================================
# COMMISSION SETTINGS
# =========================================================

class CommissionSetting(models.Model):

    commission_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("5.00"),
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("100.00"))
        ]
    )

    reward_points_per_100_currency = models.PositiveIntegerField(
        default=1
    )

    minimum_withdrawal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("1000.00")
    )

    is_active = models.BooleanField(default=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Commission {self.commission_rate}%"


# =========================================================
# SUBSCRIPTION PLAN
# =========================================================

class SubscriptionPlan(models.Model):

    name = models.CharField(max_length=100)

    description = models.TextField(blank=True)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00")
    )

    currency = models.CharField(max_length=8, default="JPY")

    duration_days = models.PositiveIntegerField(default=30)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


# =========================================================
# SELLER SUBSCRIPTION
# =========================================================

class SellerSubscription(models.Model):

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="subscriptions"
    )

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT,
        related_name="subscriptions"
    )

    start_date = models.DateTimeField()
    end_date = models.DateTimeField()

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.seller} - {self.plan}"


# =========================================================
# PRODUCT PROMOTION
# =========================================================

class ProductPromotion(models.Model):

    STATUS = [
        ("Pending", _("Pending")),
        ("Active", _("Active")),
        ("Completed", _("Completed")),
        ("Cancelled", _("Cancelled")),
    ]

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name="promotions"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="promotions"
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    currency = models.CharField(max_length=8, default="JPY")

    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Promotion - {self.product.name}"


# =========================================================
# WISHLIST
# =========================================================

class Wishlist(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="wishlist_items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="wishlisted_by"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["user", "product"],
                name="unique_user_wishlist_product"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.product}"


# =========================================================
# CONTACT MESSAGE
# =========================================================

class ContactMessage(models.Model):

    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=200)
    message = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.subject



# =========================================================
# RESTAURANT TABLE BOOKING
# =========================================================

class Booking(models.Model):

    STATUS_CHOICES = [
        ("Pending", _("Pending")),
        ("Confirmed", _("Confirmed")),
        ("Cancelled", _("Cancelled")),
    ]

    # Connect booking with logged-in customer
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="restaurant_bookings"
    )

    customer_name = models.CharField(max_length=150)

    email = models.EmailField()

    phone = models.CharField(max_length=20)

    restaurant_name = models.CharField(max_length=150)

    booking_date = models.DateField()

    booking_time = models.TimeField()

    guests = models.PositiveIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(20)
        ]
    )

    special_request = models.TextField(
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} - {self.booking_date}"

    class Meta:
        ordering = ["-created_at"]

# =========================================================
# PRODUCT SELLING EXTENSIONS
# =========================================================

class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="gallery"
    )

    image = models.ImageField(upload_to="products/gallery/")
    alt_text = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-is_primary", "-created_at"]

    def __str__(self):
        return f"Image - {self.product.name}"


class ProductReview(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="product_reviews"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    rating = models.PositiveSmallIntegerField(
        validators=[
            MinValueValidator(1),
            MaxValueValidator(5)
        ]
    )

    title = models.CharField(max_length=200, blank=True)
    comment = models.TextField(blank=True)
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "product"],
                name="unique_user_product_review"
            )
        ]

    def __str__(self):
        return f"{self.product.name} - {self.rating}/5"


# =========================================================
# SHOPPING CART
# =========================================================

class Cart(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="shopping_carts"
    )

    session_key = models.CharField(
        max_length=100,
        blank=True,
        db_index=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart {self.pk}"

    @property
    def subtotal(self):
        return sum(
            (item.line_total for item in self.items.all()),
            Decimal("0.00")
        )


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="cart_items"
    )

    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"],
                name="unique_product_in_cart"
            )
        ]

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    @property
    def line_total(self):
        return self.product.price * self.quantity


# =========================================================
# STOCK HISTORY
# =========================================================

class StockHistory(models.Model):
    MOVEMENT_CHOICES = [
        ("IN", _("Stock Added")),
        ("OUT", _("Stock Removed")),
        ("ADJUSTMENT", _("Stock Adjustment")),
    ]

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="stock_history"
    )

    movement_type = models.CharField(
        max_length=20,
        choices=MOVEMENT_CHOICES
    )

    quantity = models.IntegerField()
    previous_stock = models.PositiveIntegerField()
    new_stock = models.PositiveIntegerField()

    note = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product.name}: {self.movement_type}"


# =========================================================
# PRODUCT QUESTIONS
# =========================================================

class ProductQuestion(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    question = models.TextField()
    answer = models.TextField(blank=True)

    is_public = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    answered_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Question - {self.product.name}"


# =========================================================
# ORDER TRACKING
# =========================================================

class OrderTracking(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="tracking_updates"
    )

    status = models.CharField(max_length=50)

    location = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)

    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order.order_number} - {self.status}"


# =========================================================
# SELLER PRODUCT APPROVAL
# =========================================================

class ProductApproval(models.Model):
    STATUS_CHOICES = [
        ("Pending", _("Pending")),
        ("Approved", _("Approved")),
        ("Rejected", _("Rejected")),
    ]

    product = models.OneToOneField(
        Product,
        on_delete=models.CASCADE,
        related_name="approval"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    admin_note = models.TextField(blank=True)

    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} - {self.status}"


# =========================================================
# CUSTOMER REWARD WALLET
# =========================================================

class CustomerWallet(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="foodlink_reward_wallets"
    )

    currency = models.CharField(max_length=8, default="JPY")
    pending_points = models.PositiveIntegerField(default=0)
    available_points = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "currency"],
                name="unique_customer_wallet_currency"
            )
        ]

    def __str__(self):
        return f"{self.user} - {self.available_points} points"


# =========================================================
# CUSTOMER REWARD TRANSACTION
# =========================================================

class CustomerRewardTransaction(models.Model):

    TYPE_CHOICES = [
        ("Earn", _("Earn")),
        ("Redeem", _("Redeem")),
        ("Reversal", _("Reversal")),
    ]

    STATUS_CHOICES = [
        ("Pending", _("Pending")),
        ("Available", _("Available")),
        ("Reversed", _("Reversed")),
    ]

    wallet = models.ForeignKey(
        CustomerWallet,
        on_delete=models.CASCADE,
        related_name="transactions"
    )

    order = models.ForeignKey(
        Order,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="customer_reward_transactions"
    )

    points = models.PositiveIntegerField()

    transaction_type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.wallet.user} - {self.transaction_type} {self.points}"
