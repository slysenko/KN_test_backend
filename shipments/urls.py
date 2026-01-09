from django.urls import include, path
from rest_framework import routers
from shipments import views

router = routers.DefaultRouter()
router.register(r"shipments", views.ShipmentViewSet)

urlpatterns = [
    path("api/", include(router.urls)),
]
