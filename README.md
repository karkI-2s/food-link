# Future Link — Global Food Marketplace (repaired prototype)

This archive repairs the original Django Future Link marketplace while preserving the provided storefront templates and CSS. It removes the unrelated Restaurant Finder application and the bundled Windows virtual environment.

## Windows PowerShell setup

```powershell
cd future_link_repaired
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit http://127.0.0.1:8000/ and http://127.0.0.1:8000/admin/ . Add countries, categories, products, and recipes through Django Admin. New installations start with an empty database.

Run `python manage.py check` and `python manage.py test store` to validate the project.

## What works

- Django startup, URLs, product/category/country browsing, search and recipes
- Session cart with POST/CSRF operations, stock validation, checkout order records, order history and restricted order tracking
- Account registration/login, staff-only dashboard routes, contact message storage, Django Admin
- Initial database migration and media configuration

## Important limitations

**Development prototype, not production-ready.** No live payment processor, shipping calculation, tax computation, email confirmation, real seller onboarding, or real fulfillment. Cash-on-delivery is the only selectable checkout option and is for demonstration/testing. Do not use real customer data. Wishlist and seller/admin dashboard pages are retained as placeholders, not implemented marketplace workflows. Product prices are treated as a single currency per order; there is no currency conversion. Inventory and checkout need additional load/concurrency testing before real transactions. Review security, privacy, and applicable commerce requirements before deployment.

The original database and `.env` were deliberately excluded to avoid distributing personal information and secrets. Generate a strong `DJANGO_SECRET_KEY` before deployment, configure HTTPS, hostnames, secure cookies, email, and production static/media hosting. No original API keys are included.
