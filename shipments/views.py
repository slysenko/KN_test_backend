from rest_framework import permissions, viewsets, filters

from shipments.models import Shipment
from shipments.serializers import ShipmentSerializer

class ShipmentViewSet(viewsets.ModelViewSet):
    queryset = Shipment.objects.all().order_by("created_at")
    serializer_class = ShipmentSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ["tracking_number", "status", "origin", "destination"]
    search_fields = ["tracking_number", "origin", "destination"]
