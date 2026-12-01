from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import Booking, Category, Country, Product, Order, Wishlist

class MarketplaceTests(TestCase):
    def setUp(self):
        self.country = Country.objects.create(name="Japan", slug="japan")
        self.category = Category.objects.create(name="Food", slug="food")
        self.product = Product.objects.create(name="Rice", slug="rice", price="500.00", stock=5, country=self.country, category=self.category)

    def test_public_pages(self):
        for url in ["/", "/shop/", "/categories/", "/countries/", "/country/japan/", "/product/rice/", "/cart/", "/recipes/", "/about/", "/contact/", "/tracking/"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_country_store_index_redirects_to_countries(self):
        for url in ["/country-store", "/country-store/"]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    "/countries/",
                    fetch_redirect_response=False,
                )

    def test_capitalized_wishlist_url_redirects_to_canonical_url(self):
        for url in ["/Wishlist", "/Wishlist/"]:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    reverse("wishlist"),
                    fetch_redirect_response=False,
                )

    def test_country_store_filters_categories_by_slug_and_search(self):
        snacks = Category.objects.create(name="Snacks", slug="snacks")
        Product.objects.create(
            name="Rice Crackers",
            slug="rice-crackers",
            price="250.00",
            stock=5,
            country=self.country,
            category=snacks,
            ingredients_info="Rice",
        )

        response = self.client.get(
            reverse("country_store", args=[self.country.slug]),
            {"category": "snacks", "q": "rice"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context["products"].values_list("slug", flat=True)),
            ["rice-crackers"],
        )
        self.assertEqual(response.context["product_count"], 1)
        self.assertEqual(
            set(response.context["categories"]),
            {self.category, snacks},
        )

    def test_country_store_sorts_products_by_price(self):
        Product.objects.create(
            name="Noodles",
            slug="noodles",
            price="300.00",
            stock=5,
            country=self.country,
            category=self.category,
        )

        response = self.client.get(
            reverse("country_store", args=[self.country.slug]),
            {"sort": "price_low"},
        )

        self.assertEqual(
            list(response.context["products"].values_list("slug", flat=True)),
            ["noodles", "rice"],
        )

    def test_wishlist_renders_products_and_can_remove_them(self):
        user = get_user_model().objects.create_user(
            username="wishlist-user",
            password="test-password",
        )
        self.client.force_login(user)
        Wishlist.objects.create(user=user, product=self.product)

        response = self.client.get(reverse("wishlist"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.product.name)
        self.assertContains(
            response,
            reverse("toggle_wishlist", args=[self.product.pk]),
        )

        response = self.client.post(
            reverse("toggle_wishlist", args=[self.product.pk])
        )

        self.assertRedirects(response, reverse("wishlist"))
        self.assertFalse(
            Wishlist.objects.filter(user=user, product=self.product).exists()
        )

    def test_seller_dashboard_renders_and_opens_recent_order(self):
        staff_user = get_user_model().objects.create_user(
            username="seller-staff",
            password="test-password",
            is_staff=True,
        )
        self.client.force_login(staff_user)
        order = Order.objects.create(
            full_name="Test Buyer",
            email="buyer@example.com",
            shipping_country=self.country,
            city="Tokyo",
            address="1 Market Street",
            postal_code="100-0001",
            phone="123456789",
            currency="USD",
            total="125.00",
        )

        response = self.client.get(reverse("seller_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "css/seller_dashboard.css")
        self.assertContains(response, "USD 125.00")
        self.assertEqual(response.context["total_customers"], 1)
        self.assertContains(
            response,
            reverse("admin:store_product_changelist"),
        )
        self.assertContains(
            response,
            reverse("admin:store_order_changelist"),
        )
        self.assertContains(
            response,
            reverse("seller_order_detail", kwargs={"order_number": order.order_number}),
        )

        detail_response = self.client.get(
            reverse("seller_order_detail", kwargs={"order_number": order.order_number})
        )

        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, "Test Buyer")
        self.assertContains(detail_response, "USD 125.00")

        customer = get_user_model().objects.create_user(
            username="regular-customer",
            password="test-password",
        )
        self.client.force_login(customer)
        restricted_response = self.client.get(
            reverse("seller_order_detail", kwargs={"order_number": order.order_number})
        )
        self.assertEqual(restricted_response.status_code, 302)

    def test_cart_requires_post(self):
        self.assertEqual(self.client.get(reverse("add_to_cart", args=[self.product.pk])).status_code, 405)
        self.assertEqual(self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 99}).status_code, 302)
        self.assertEqual(self.client.session.get("cart", {}), {})
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2})
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 2)

    def test_checkout_and_private_order(self):
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 2})
        result = self.client.post(reverse("checkout"), {"full_name": "Test Person", "email": "test@example.com", "country": self.country.pk, "city": "Test", "address": "Test", "postal_code": "123", "phone": "123", "payment_method": "cod"})
        self.assertEqual(result.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 3)
        self.assertEqual(self.client.get(result.url).status_code, 200)
        from django.test import Client
        self.assertEqual(Client().get(result.url).status_code, 404)

    def test_reject_online_payment(self):
        self.client.post(reverse("add_to_cart", args=[self.product.pk]), {"quantity": 1})
        self.client.post(reverse("checkout"), {"payment_method": "online"})
        self.assertEqual(Order.objects.count(), 0)

    def test_booking_page_loads(self):
        response = self.client.get(reverse("booking"))

        self.assertEqual(response.status_code, 200)
        self.assertIn("form", response.context)

    def test_booking_submission_saves_booking(self):
        response = self.client.post(
            reverse("booking"),
            {
                "customer_name": "Test Customer",
                "email": "customer@example.com",
                "phone": "123456789",
                "restaurant_name": "Test Restaurant",
                "booking_date": "2027-01-15",
                "booking_time": "19:30",
                "guests": 4,
                "special_request": "Window seat",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["success"])
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(
            response.context["booking"].customer_name,
            "Test Customer",
        )

    def test_invalid_booking_is_not_saved(self):
        response = self.client.post(
            reverse("booking"),
            {"customer_name": "Test Customer"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["success"])
        self.assertEqual(Booking.objects.count(), 0)
        self.assertTrue(response.context["form"].errors)
