
"""
Django settings for Food Link project.
Django Version: 5.2.8
Multi-Language Support Enabled
"""

import os
from pathlib import Path
from dotenv import load_dotenv


# ==================================================
# BASE DIRECTORY
# ==================================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# ==================================================
# API CONFIGURATION
# ==================================================

GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY", "")


# ==================================================
# SECURITY SETTINGS
# ==================================================

SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "dev-only-change-me-before-deployment"
)

DEBUG = os.getenv(
    "DJANGO_DEBUG", "True"
).strip().lower() == "true"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        "127.0.0.1,localhost,testserver"
    ).split(",")
    if host.strip()
]


# ==================================================
# INSTALLED APPLICATIONS
# ==================================================

INSTALLED_APPS = [

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    # FOOD LINK APPLICATION
    "store",

]


# ==================================================
# MIDDLEWARE
# ==================================================

MIDDLEWARE = [

    "django.middleware.security.SecurityMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    # MULTI-LANGUAGE MIDDLEWARE
    "django.middleware.locale.LocaleMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.auth.middleware.AuthenticationMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",

]


# ==================================================
# URL CONFIGURATION
# ==================================================

ROOT_URLCONF = "config.urls"


# ==================================================
# TEMPLATE CONFIGURATION
# ==================================================

TEMPLATES = [

    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {

            "context_processors": [

                "django.template.context_processors.debug",

                "django.template.context_processors.request",

                "django.contrib.auth.context_processors.auth",

                "django.contrib.messages.context_processors.messages",

                "django.template.context_processors.static",

                "django.template.context_processors.media",

                "django.template.context_processors.tz",

                # MULTI-LANGUAGE CONTEXT PROCESSOR
                "django.template.context_processors.i18n",

            ],

        },

    },

]


# ==================================================
# WSGI CONFIGURATION
# ==================================================

WSGI_APPLICATION = "config.wsgi.application"


# ==================================================
# DATABASE CONFIGURATION
# ==================================================

DATABASES = {

    "default": {

        "ENGINE": "django.db.backends.sqlite3",

        "NAME": BASE_DIR / "db.sqlite3",

    }

}


# ==================================================
# PASSWORD VALIDATION
# ==================================================

AUTH_PASSWORD_VALIDATORS = [

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },

    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },

]


# ==================================================
# MULTI-LANGUAGE CONFIGURATION
# ==================================================

# DEFAULT LANGUAGE
LANGUAGE_CODE = "en"

# ENABLE INTERNATIONALIZATION
USE_I18N = True

# AVAILABLE LANGUAGES
LANGUAGES = [

    ("en", "English"),

    ("ne", "नेपाली"),

    ("ja", "日本語"),

    ("hi", "हिन्दी"),

    ("zh-hans", "简体中文"),

    ("zh-hant", "繁體中文"),

    ("ko", "한국어"),

    ("fr", "Français"),

    ("de", "Deutsch"),

    ("es", "Español"),

    ("pt", "Português"),

    ("ar", "العربية"),

    ("th", "ไทย"),

    ("vi", "Tiếng Việt"),

    ("id", "Bahasa Indonesia"),

    ("it", "Italiano"),

    ("ru", "Русский"),

    ("tr", "Türkçe"),

    ("bn", "বাংলা"),

    ("ur", "اردو"),

]


# TRANSLATION DIRECTORY
LOCALE_PATHS = [

    BASE_DIR / "locale",

]


# LANGUAGE COOKIE
LANGUAGE_COOKIE_NAME = "django_language"

LANGUAGE_COOKIE_AGE = 60 * 60 * 24 * 365

LANGUAGE_COOKIE_SAMESITE = "Lax"


# ==================================================
# TIME CONFIGURATION
# ==================================================

TIME_ZONE = "Asia/Tokyo"

USE_TZ = True


# ==================================================
# STATIC FILE CONFIGURATION
# ==================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [

    BASE_DIR / "static",

]

STATIC_ROOT = BASE_DIR / "staticfiles"


# ==================================================
# MEDIA FILE CONFIGURATION
# ==================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# ==================================================
# LOGIN AND LOGOUT
# ==================================================

LOGIN_URL = "login"

LOGIN_REDIRECT_URL = "home"

LOGOUT_REDIRECT_URL = "home"


# ==================================================
# EMAIL CONFIGURATION
# ==================================================

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

DEFAULT_FROM_EMAIL = "Food Link <noreply@foodlink.local>"


# ==================================================
# COOKIE AND BROWSER SECURITY
# ==================================================

CSRF_COOKIE_HTTPONLY = True

SESSION_COOKIE_HTTPONLY = True

SECURE_CONTENT_TYPE_NOSNIFF = True

X_FRAME_OPTIONS = "DENY"


# ==================================================
# PRODUCTION SECURITY
# ==================================================

if not DEBUG:

    if SECRET_KEY == "dev-only-change-me-before-deployment":

        raise RuntimeError(
            "Please set DJANGO_SECRET_KEY in your .env file."
        )

    SESSION_COOKIE_SECURE = True

    CSRF_COOKIE_SECURE = True

    SECURE_SSL_REDIRECT = True


# ==================================================
# DEFAULT PRIMARY KEY
# ==================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
