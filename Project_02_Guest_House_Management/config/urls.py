from django.conf import settings
from django.conf.urls.static import static
from django.urls import include, path

urlpatterns = [
    path('', include('guesthouse.urls')),
]

# Lets the development server show uploaded photographs.
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
