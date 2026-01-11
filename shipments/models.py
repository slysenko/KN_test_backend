from django.db import models
from django.core.validators import MinValueValidator

class Shipment(models.Model):
    tracking_number = models.CharField(max_length=20, unique=True)
    origin = models.CharField(max_length=256)
    destination = models.CharField(max_length=256)
    weight_kg = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(0.01, message="Weight must be greater than zero.")],
    )

    PENDING ="PENDING"
    IN_TRANSIT = "IN_TRANSIT"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"

    STATUSES = {
        PENDING: "Pending",
        IN_TRANSIT: "In Transit",
        DELIVERED: "Delivered",
        CANCELLED: "Cancelled",
    }
    status = models.CharField(
        max_length=20,
        choices=STATUSES,
        default=PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.tracking_number} - {self.origin} → {self.destination}"
