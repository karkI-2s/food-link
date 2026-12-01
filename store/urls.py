
from django.urls import path, re_path
from django.contrib.auth import views as auth_views
from django.views.generic.base import RedirectView

from . import views


urlpatterns = [

    # =====================================================
    # HOME
    # =====================================================

    path("", views.home, name="home"),

    # =====================================================
    # SHOP AND CATEGORIES
    # =====================================================

    path("shop/", views.shop, name="shop"),
    path("categories/", views.categories, name="categories"),
    path("countries/", views.countries, name="countries"),

    re_path(
        r"^country-store/?$",
        RedirectView.as_view(pattern_name="countries", permanent=False),
        name="country_store_index",
    ),

    path(
        "country/<slug:slug>/",
        views.country_store,
        name="country_store"
    ),

    # =====================================================
    # PRODUCT
    # =====================================================

    path(
        "product/<slug:slug>/",
        views.product_detail,
        name="product_detail"
    ),

    # =====================================================
    # CART
    # =====================================================

    path("cart/", views.cart, name="cart"),

    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart"
    ),

    path(
        "cart/remove/<int:product_id>/",
        views.remove_from_cart,
        name="remove_from_cart"
    ),

    # =====================================================
    # CHECKOUT
    # =====================================================

    path("checkout/", views.checkout, name="checkout"),

    # =====================================================
    # ORDERS
    # =====================================================

    path(
        "order/success/<uuid:order_number>/",
        views.order_success,
        name="order_success"
    ),

    path(
        "order/<uuid:order_number>/",
        views.order_detail,
        name="order_detail"
    ),

    path("orders/", views.my_orders, name="my_orders"),
    path("tracking/", views.tracking, name="tracking"),

    # =====================================================
    # RECIPES
    # =====================================================

    path("recipes/", views.recipes, name="recipes"),

    path(
        "recipes/<slug:slug>/",
        views.recipe_detail,
        name="recipe_detail"
    ),

    # =====================================================
    # RESTAURANT TABLE BOOKING
    # =====================================================

    path(
        "booking/",
        views.booking_view,
        name="booking"
    ),
    
    path(
    "my-bookings/",
    views.my_bookings,
    name="my_bookings"
),

    # =====================================================
    # AUTHENTICATION
    # =====================================================

    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register, name="register"),

    # =====================================================
    # PASSWORD RESET
    # =====================================================

    path(
        "password-reset/",
        auth_views.PasswordResetView.as_view(
            template_name="store/password_reset_form.html",
            email_template_name="store/password_reset_email.html",
            subject_template_name="store/password_reset_subject.txt",
        ),
        name="password_reset"
    ),

    path(
        "password-reset/done/",
        auth_views.PasswordResetDoneView.as_view(
            template_name="store/password_reset_done.html",
        ),
        name="password_reset_done"
    ),

    path(
        "password-reset/<uidb64>/<token>/",
        auth_views.PasswordResetConfirmView.as_view(
            template_name="store/password_reset_confirm.html",
        ),
        name="password_reset_confirm"
    ),

    path(
        "password-reset/complete/",
        auth_views.PasswordResetCompleteView.as_view(
            template_name="store/password_reset_complete.html",
        ),
        name="password_reset_complete"
    ),

    # =====================================================
    # USER ACCOUNT
    # =====================================================

    path("profile/", views.profile, name="profile"),
    path("wishlist/", views.wishlist, name="wishlist"),

    re_path(
        r"^Wishlist/?$",
        RedirectView.as_view(pattern_name="wishlist", permanent=False),
        name="wishlist_legacy",
    ),

    path(
        "wishlist/toggle/<int:product_id>/",
        views.toggle_wishlist,
        name="toggle_wishlist"
    ),

    # =====================================================
    # SELLER DASHBOARD
    # =====================================================

    path(
        "seller/",
        views.seller_dashboard,
        name="seller_dashboard"
    ),

    path(
        "seller/orders/<uuid:order_number>/",
        views.seller_order_detail,
        name="seller_order_detail"
    ),

    # =====================================================
    # ADMIN DASHBOARD
    # =====================================================

    path(
        "dashboard/",
        views.admin_dashboard,
        name="dashboard"
    ),

    # =====================================================
    # INFORMATION
    # =====================================================

    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),
    path("faq/", views.faq, name="faq"),

    path(
        "privacy-policy/",
        views.privacy_policy,
        name="privacy_policy"
    ),

    path(
        "terms/",
        views.terms_conditions,
        name="terms_conditions"
    ),

]
