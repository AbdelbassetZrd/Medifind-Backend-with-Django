from django.urls import path , include
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
     path("doctor/", include("mysite.doc_urls")),
     path("medicines/", include("mysite.medicines_urls")),
     path("user/", include("mysite.user_urls")),
     path("pharmacy/", include("mysite.pharmacy_urls")),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)