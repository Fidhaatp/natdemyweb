from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("web.urls", namespace="web")),  # Include web app's URLs here
    path('accounts/', include('django.contrib.auth.urls')),
    path("sitemap.xml", TemplateView.as_view(template_name="web/sitemap.xml", content_type="text/xml")),
    path("robots.txt", TemplateView.as_view(template_name="web/robots.txt", content_type="text/plain")),

] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT) + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    