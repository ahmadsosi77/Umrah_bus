from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="api-docs"),
    path("api/users/", include("users.urls")),
    path("api/companies/", include("companies.urls")),
    path("api/contracts/", include("contracts.urls")),
    path("api/customers/", include("customers.urls")),
    path("api/travel-requests/", include("travel_requests.urls")),
    path("api/passports/", include("passports.urls")),
]
