
from django import forms
from django.utils.translation import gettext_lazy as _

from .models import (
    Booking,
    SellerProfile,
    Product,
    ProductImage,
    ProductReview,
    ProductQuestion,
)


# =====================================================
# COMMON FORM STYLE
# =====================================================

class StyledModelForm(forms.ModelForm):
    """
    Common styling for all Food Link forms.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field_name, field in self.fields.items():

            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({
                    "class": "form-check-input"
                })

            elif isinstance(field.widget, forms.Select):
                field.widget.attrs.update({
                    "class": "form-select"
                })

            elif isinstance(field.widget, forms.Textarea):
                field.widget.attrs.update({
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": _("Enter %(field)s") % {
                        "field": field.label or field_name
                    }
                })

            else:
                field.widget.attrs.update({
                    "class": "form-control",
                    "placeholder": _("Enter %(field)s") % {
                        "field": field.label or field_name
                    }
                })


# =====================================================
# 1. RESTAURANT TABLE BOOKING
# =====================================================

class BookingForm(StyledModelForm):

    class Meta:
        model = Booking

        fields = (
            "customer_name",
            "email",
            "phone",
            "restaurant_name",
            "booking_date",
            "booking_time",
            "guests",
            "special_request",
        )

        labels = {
            "customer_name": _("Full Name"),
            "email": _("Email Address"),
            "phone": _("Phone Number"),
            "restaurant_name": _("Restaurant Name"),
            "booking_date": _("Booking Date"),
            "booking_time": _("Booking Time"),
            "guests": _("Number of Guests"),
            "special_request": _("Special Request"),
        }

        widgets = {
            "customer_name": forms.TextInput(attrs={
                "placeholder": _("Your full name")
            }),

            "email": forms.EmailInput(attrs={
                "placeholder": _("Your email address")
            }),

            "phone": forms.TextInput(attrs={
                "placeholder": _("Your phone number")
            }),

            "restaurant_name": forms.TextInput(attrs={
                "placeholder": _("Restaurant name")
            }),

            "booking_date": forms.DateInput(attrs={
                "type": "date"
            }),

            "booking_time": forms.TimeInput(attrs={
                "type": "time"
            }),

            "guests": forms.NumberInput(attrs={
                "min": 1,
                "max": 20
            }),

            "special_request": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": _("Any special requests?")
            }),
        }

    def clean_guests(self):
        guests = self.cleaned_data.get("guests")

        if guests is not None and not 1 <= guests <= 20:
            raise forms.ValidationError(
                _("Guests must be between 1 and 20.")
            )

        return guests


# =====================================================
# 2. SELLER PROFILE FORM
# =====================================================

class SellerProfileForm(StyledModelForm):

    class Meta:
        model = SellerProfile

        fields = (
            "business_name",
            "description",
            "phone",
            "address",
            "country",
            "logo",
        )

        labels = {
            "business_name": _("Business Name"),
            "description": _("Business Description"),
            "phone": _("Business Phone"),
            "address": _("Business Address"),
            "country": _("Country"),
            "logo": _("Business Logo"),
        }

        widgets = {
            "business_name": forms.TextInput(attrs={
                "placeholder": _("Your business name")
            }),

            "description": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": _("Describe your business")
            }),

            "phone": forms.TextInput(attrs={
                "placeholder": _("Business phone number")
            }),

            "address": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": _("Business address")
            }),

            "country": forms.TextInput(attrs={
                "placeholder": _("Country")
            }),

            "logo": forms.ClearableFileInput(),
        }


# =====================================================
# 3. SELLER PRODUCT CREATE / UPDATE FORM
# =====================================================

class ProductForm(StyledModelForm):

    class Meta:
        model = Product

        fields = (
            "name",
            "slug",
            "description",
            "price",
            "currency",
            "stock",
            "image",
            "category",
            "country",
            "shipping_countries",
            "ingredients_info",
            "allergens",
            "expiry_date",
        )

        labels = {
            "name": _("Product Name"),
            "slug": _("Product Slug"),
            "description": _("Product Description"),
            "price": _("Price"),
            "currency": _("Currency"),
            "stock": _("Available Stock"),
            "image": _("Product Image"),
            "category": _("Category"),
            "country": _("Country of Origin"),
            "shipping_countries": _("Shipping Countries"),
            "ingredients_info": _("Ingredients Information"),
            "allergens": _("Allergen Information"),
            "expiry_date": _("Expiry Date"),
        }

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": _("Product name")
            }),

            "slug": forms.TextInput(attrs={
                "placeholder": _("product-name")
            }),

            "description": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": _("Write detailed product description")
            }),

            "price": forms.NumberInput(attrs={
                "step": "0.01",
                "min": "0",
                "placeholder": _("Product price")
            }),

            "currency": forms.TextInput(attrs={
                "placeholder": _("JPY")
            }),

            "stock": forms.NumberInput(attrs={
                "min": 0,
                "placeholder": _("Available quantity")
            }),

            "image": forms.ClearableFileInput(),

            "category": forms.Select(),

            "country": forms.Select(),

            "shipping_countries": forms.SelectMultiple(attrs={
                "size": 6
            }),

            "ingredients_info": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": _("Ingredients information")
            }),

            "allergens": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": _("Allergen information")
            }),

            "expiry_date": forms.DateInput(attrs={
                "type": "date"
            }),
        }

    def clean_price(self):
        price = self.cleaned_data.get("price")

        if price is not None and price < 0:
            raise forms.ValidationError(
                _("Price cannot be negative.")
            )

        return price

    def clean_stock(self):
        stock = self.cleaned_data.get("stock")

        if stock is not None and stock < 0:
            raise forms.ValidationError(
                _("Stock cannot be negative.")
            )

        return stock


# =====================================================
# 4. PRODUCT IMAGE GALLERY FORM
# =====================================================

class ProductImageForm(StyledModelForm):

    class Meta:
        model = ProductImage

        fields = (
            "image",
            "alt_text",
            "is_primary",
        )

        labels = {
            "image": _("Product Image"),
            "alt_text": _("Image Description"),
            "is_primary": _("Set as Primary Image"),
        }

        widgets = {
            "image": forms.ClearableFileInput(),

            "alt_text": forms.TextInput(attrs={
                "placeholder": _("Describe this product image")
            }),

            "is_primary": forms.CheckboxInput(),
        }


# =====================================================
# 5. PRODUCT REVIEW FORM
# =====================================================

class ProductReviewForm(StyledModelForm):

    class Meta:
        model = ProductReview

        fields = (
            "rating",
            "title",
            "comment",
        )

        labels = {
            "rating": _("Rating"),
            "title": _("Review Title"),
            "comment": _("Your Review"),
        }

        widgets = {
            "rating": forms.Select(
                choices=[
                    (5, _("★★★★★ - Excellent")),
                    (4, _("★★★★ - Very Good")),
                    (3, _("★★★ - Good")),
                    (2, _("★★ - Fair")),
                    (1, _("★ - Poor")),
                ]
            ),

            "title": forms.TextInput(attrs={
                "placeholder": _("Review title")
            }),

            "comment": forms.Textarea(attrs={
                "rows": 5,
                "placeholder": _("Share your product experience")
            }),
        }


# =====================================================
# 6. PRODUCT QUESTION FORM
# =====================================================

class ProductQuestionForm(StyledModelForm):

    class Meta:
        model = ProductQuestion

        fields = (
            "question",
        )

        labels = {
            "question": _("Your Question"),
        }

        widgets = {
            "question": forms.Textarea(attrs={
                "rows": 3,
                "placeholder": _("Ask a question about this product")
            }),
        }
