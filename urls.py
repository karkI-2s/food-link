
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static


# ==================================================
# MAIN URL CONFIGURATION
# ==================================================

urlpatterns = [

    # DJANGO ADMIN
    path("admin/", admin.site.urls),

    # LANGUAGE SWITCHING
    path("i18n/", include("django.conf.urls.i18n")),

    # FOOD LINK WEBSITE
    path("", include("store.urls")),

]


# ==================================================
# MEDIA FILE CONFIGURATION
# ==================================================

if settings.DEBUG:

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
