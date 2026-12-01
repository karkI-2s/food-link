
from django.contrib import admin
from django.utils.html import format_html
from django.utils.translation import gettext_lazy as _
from django.utils.translation import gettext

from .models import (
    Category,
    Country,
    SellerProfile,
    Product,
    Recipe,
    RecipeIngredient,
    RecipeTool,
    Order,
    OrderItem,
    Wishlist,
    ContactMessage,
    SellerWallet,
    RewardTransaction,
    CommissionTransaction,
    WithdrawalRequest,
    CommissionSetting,
    SubscriptionPlan,
    SellerSubscription,
    ProductPromotion,
    Booking,

    # Additional Marketplace Models
    ProductImage,
    ProductReview,
    ProductQuestion,
    StockHistory,
    OrderTracking,
)


# =========================================================
# CATEGORY MANAGEMENT
# =========================================================

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
    )

    search_fields = (
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


# =========================================================
# COUNTRY MANAGEMENT
# =========================================================

@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "slug",
    )

    search_fields = (
        "name",
        "slug",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }


# =========================================================
# SELLER MANAGEMENT
# =========================================================

@admin.register(SellerProfile)
class SellerProfileAdmin(admin.ModelAdmin):

    list_display = (
        "business_name",
        "user",
        "country",
        "is_approved",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_approved",
        "is_active",
        "country",
    )

    search_fields = (
        "business_name",
        "user__username",
        "user__email",
        "phone",
    )

    readonly_fields = (
        "created_at",
    )

    actions = (
        "approve_sellers",
        "reject_sellers",
    )

    @admin.action(description=_("Approve selected sellers"))
    def approve_sellers(self, request, queryset):

        updated = queryset.update(
            is_approved=True,
            is_active=True,
        )

        self.message_user(
            request,
            gettext("%(count)s seller(s) approved successfully.")
            % {"count": updated}
        )

    @admin.action(description=_("Reject selected sellers"))
    def reject_sellers(self, request, queryset):

        updated = queryset.update(
            is_approved=False,
        )

        self.message_user(
            request,
            gettext("%(count)s seller(s) rejected.")
            % {"count": updated}
        )


# =========================================================
# PRODUCT IMAGE INLINE
# =========================================================

class ProductImageInline(admin.TabularInline):

    model = ProductImage
    extra = 1

    fields = (
        "image",
        "alt_text",
        "is_primary",
    )


# =========================================================
# PRODUCT MANAGEMENT
# =========================================================

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "category",
        "country",
        "seller",
        "price",
        "currency",
        "stock",
        "is_featured",
        "is_active",
    )

    list_filter = (
        "category",
        "country",
        "seller",
        "is_featured",
        "is_active",
    )

    search_fields = (
        "name",
        "description",
        "seller__business_name",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    filter_horizontal = (
        "shipping_countries",
    )

    inlines = (
        ProductImageInline,
    )


# =========================================================
# RECIPE INGREDIENT INLINE
# =========================================================

class RecipeIngredientInline(admin.TabularInline):

    model = RecipeIngredient
    extra = 1

    fields = (
        "ingredient_name",
        "product",
        "quantity",
        "unit",
        "is_optional",
    )


# =========================================================
# RECIPE TOOL INLINE
# =========================================================

class RecipeToolInline(admin.TabularInline):

    model = RecipeTool
    extra = 1

    fields = (
        "tool_name",
        "product",
        "quantity",
    )


# =========================================================
# RECIPE MANAGEMENT
# =========================================================

@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "country",
        "creator",
        "difficulty",
        "is_active",
        "created_at",
    )

    list_filter = (
        "country",
        "difficulty",
        "is_active",
    )

    search_fields = (
        "name",
        "description",
        "country__name",
    )

    prepopulated_fields = {
        "slug": ("name",)
    }

    readonly_fields = (
        "created_at",
    )

    inlines = (
        RecipeIngredientInline,
        RecipeToolInline,
    )


# =========================================================
# ORDER ITEM INLINE
# =========================================================

class OrderItemInline(admin.TabularInline):

    model = OrderItem
    extra = 0

    fields = (
        "product",
        "seller",
        "quantity",
        "unit_price",
        "commission_amount",
        "seller_amount",
    )

    readonly_fields = (
        "product",
        "seller",
        "quantity",
        "unit_price",
        "commission_amount",
        "seller_amount",
    )

    can_delete = False


# =========================================================
# ORDER MANAGEMENT
# =========================================================

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "order_number",
        "full_name",
        "shipping_country",
        "status",
        "payment_status",
        "currency",
        "total",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_status",
        "payment_method",
        "shipping_country",
        "created_at",
    )

    search_fields = (
        "full_name",
        "email",
        "phone",
        "order_number",
    )

    readonly_fields = (
        "order_number",
        "created_at",
    )

    inlines = (
        OrderItemInline,
    )


# =========================================================
# PRODUCT REVIEW MANAGEMENT
# =========================================================

@admin.register(ProductReview)
class ProductReviewAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "user",
        "rating",
        "title",
        "is_approved",
        "created_at",
    )

    list_filter = (
        "rating",
        "is_approved",
        "created_at",
    )

    search_fields = (
        "product__name",
        "user__username",
        "title",
        "comment",
    )

    readonly_fields = (
        "created_at",
    )

    actions = (
        "approve_reviews",
        "hide_reviews",
    )

    @admin.action(description=_("Approve selected reviews"))
    def approve_reviews(self, request, queryset):

        updated = queryset.update(
            is_approved=True
        )

        self.message_user(
            request,
            gettext("%(count)s review(s) approved.")
            % {"count": updated}
        )

    @admin.action(description=_("Hide selected reviews"))
    def hide_reviews(self, request, queryset):

        updated = queryset.update(
            is_approved=False
        )

        self.message_user(
            request,
            gettext("%(count)s review(s) hidden.")
            % {"count": updated}
        )


# =========================================================
# PRODUCT QUESTION MANAGEMENT
# =========================================================

@admin.register(ProductQuestion)
class ProductQuestionAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "user",
        "question",
        "is_public",
        "created_at",
    )

    list_filter = (
        "is_public",
        "created_at",
    )

    search_fields = (
        "product__name",
        "user__username",
        "question",
        "answer",
    )

    readonly_fields = (
        "created_at",
        "answered_at",
    )


# =========================================================
# STOCK HISTORY MANAGEMENT
# =========================================================

@admin.register(StockHistory)
class StockHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "movement_type",
        "quantity",
        "previous_stock",
        "new_stock",
        "created_by",
        "created_at",
    )

    list_filter = (
        "movement_type",
        "created_at",
    )

    search_fields = (
        "product__name",
        "note",
        "created_by__username",
    )

    readonly_fields = (
        "product",
        "movement_type",
        "quantity",
        "previous_stock",
        "new_stock",
        "note",
        "created_by",
        "created_at",
    )


# =========================================================
# ORDER TRACKING MANAGEMENT
# =========================================================

@admin.register(OrderTracking)
class OrderTrackingAdmin(admin.ModelAdmin):

    list_display = (
        "order",
        "status",
        "location",
        "updated_by",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "order__order_number",
        "location",
        "description",
    )

    readonly_fields = (
        "created_at",
    )


# =========================================================
# SELLER WALLET
# =========================================================

@admin.register(SellerWallet)
class SellerWalletAdmin(admin.ModelAdmin):

    list_display = (
        "seller",
        "currency",
        "pending_earnings",
        "available_earnings",
        "pending_points",
        "available_points",
        "updated_at",
    )

    list_filter = (
        "currency",
    )

    search_fields = (
        "seller__business_name",
        "seller__user__username",
    )

    readonly_fields = (
        "updated_at",
    )


# =========================================================
# REWARD TRANSACTIONS
# =========================================================

@admin.register(RewardTransaction)
class RewardTransactionAdmin(admin.ModelAdmin):

    list_display = (
        "seller",
        "order_item",
        "points",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "seller__business_name",
        "description",
    )

    readonly_fields = (
        "seller",
        "order_item",
        "points",
        "status",
        "description",
        "created_at",
    )


# =========================================================
# COMMISSION TRANSACTIONS
# =========================================================

@admin.register(CommissionTransaction)
class CommissionTransactionAdmin(admin.ModelAdmin):

    list_display = (
        "seller",
        "order_item",
        "gross_amount",
        "commission_rate",
        "commission_amount",
        "currency",
        "created_at",
    )

    list_filter = (
        "currency",
        "created_at",
    )

    search_fields = (
        "seller__business_name",
        "order_item__order__order_number",
    )

    readonly_fields = (
        "order_item",
        "seller",
        "gross_amount",
        "commission_rate",
        "commission_amount",
        "currency",
        "created_at",
    )


# =========================================================
# WITHDRAWAL MANAGEMENT
# =========================================================

@admin.register(WithdrawalRequest)
class WithdrawalRequestAdmin(admin.ModelAdmin):

    list_display = (
        "seller",
        "amount",
        "currency",
        "payment_method",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "currency",
        "created_at",
    )

    search_fields = (
        "seller__business_name",
        "payment_reference",
    )

    readonly_fields = (
        "seller",
        "amount",
        "currency",
        "payment_method",
        "payment_reference",
        "created_at",
        "updated_at",
    )

    actions = (
        "approve_withdrawals",
        "reject_withdrawals",
    )

    @admin.action(description=_("Approve selected withdrawal requests"))
    def approve_withdrawals(self, request, queryset):

        updated = queryset.filter(
            status="Pending"
        ).update(status="Approved")

        self.message_user(
            request,
            gettext("%(count)s withdrawal request(s) approved.")
            % {"count": updated}
        )

    @admin.action(description=_("Reject selected withdrawal requests"))
    def reject_withdrawals(self, request, queryset):

        updated = queryset.filter(
            status="Pending"
        ).update(status="Rejected")

        self.message_user(
            request,
            gettext("%(count)s withdrawal request(s) rejected.")
            % {"count": updated}
        )


# =========================================================
# COMMISSION SETTINGS
# =========================================================

@admin.register(CommissionSetting)
class CommissionSettingAdmin(admin.ModelAdmin):

    list_display = (
        "commission_rate",
        "reward_points_per_100_currency",
        "minimum_withdrawal",
        "is_active",
        "updated_at",
    )

    readonly_fields = (
        "updated_at",
    )


# =========================================================
# SUBSCRIPTION PLANS
# =========================================================

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "price",
        "currency",
        "duration_days",
        "is_active",
    )

    list_filter = (
        "is_active",
        "currency",
    )

    search_fields = (
        "name",
        "description",
    )


# =========================================================
# SELLER SUBSCRIPTIONS
# =========================================================

@admin.register(SellerSubscription)
class SellerSubscriptionAdmin(admin.ModelAdmin):

    list_display = (
        "seller",
        "plan",
        "start_date",
        "end_date",
        "is_active",
    )

    list_filter = (
        "is_active",
        "plan",
    )

    search_fields = (
        "seller__business_name",
        "plan__name",
    )


# =========================================================
# PRODUCT PROMOTIONS
# =========================================================

@admin.register(ProductPromotion)
class ProductPromotionAdmin(admin.ModelAdmin):

    list_display = (
        "product",
        "seller",
        "price",
        "currency",
        "starts_at",
        "ends_at",
        "status",
    )

    list_filter = (
        "status",
        "currency",
    )

    search_fields = (
        "product__name",
        "seller__business_name",
    )


# =========================================================
# WISHLIST
# =========================================================

@admin.register(Wishlist)
class WishlistAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "product",
        "created_at",
    )

    search_fields = (
        "user__username",
        "product__name",
    )

    readonly_fields = (
        "created_at",
    )


# =========================================================
# CONTACT MESSAGES
# =========================================================

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "email",
        "subject",
        "created_at",
    )

    search_fields = (
        "name",
        "email",
        "subject",
        "message",
    )

    readonly_fields = (
        "name",
        "email",
        "subject",
        "message",
        "created_at",
    )


# =========================================================
# RESTAURANT TABLE BOOKING
# =========================================================

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = (
        "customer_name",
        "restaurant_name",
        "booking_date",
        "booking_time",
        "guests",
        "phone",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "booking_date",
        "created_at",
    )

    search_fields = (
        "customer_name",
        "email",
        "phone",
        "restaurant_name",
    )

    list_editable = (
        "status",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )

    date_hierarchy = "booking_date"
