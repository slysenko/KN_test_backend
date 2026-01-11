from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from shipments.models import Shipment


class ShipmentAPITestCase(APITestCase):

    def setUp(self):
        self.shipment = Shipment.objects.create(
            tracking_number="TRACK001",
            origin="New York",
            destination="Los Angeles",
            weight_kg=Decimal("10.50"),
            status=Shipment.PENDING,
        )
        self.list_url = reverse("shipment-list")
        self.detail_url = reverse("shipment-detail", kwargs={"pk": self.shipment.pk})

    def test_list_shipments(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["tracking_number"], "TRACK001")

    def test_list_shipments_empty(self):
        Shipment.objects.all().delete()

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 0)

    def test_list_shipments_multiple(self):
        Shipment.objects.create(
            tracking_number="TRACK002",
            origin="Chicago",
            destination="Miami",
            weight_kg=Decimal("5.00"),
        )

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 2)

    def test_create_shipment(self):
        data = {
            "tracking_number": "TRACK002",
            "origin": "Seattle",
            "destination": "Denver",
            "weight_kg": "25.75",
            "status": Shipment.IN_TRANSIT,
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Shipment.objects.count(), 2)
        shipment = Shipment.objects.get(tracking_number="TRACK002")
        self.assertEqual(shipment.origin, "Seattle")
        self.assertEqual(shipment.destination, "Denver")
        self.assertEqual(shipment.weight_kg, Decimal("25.75"))
        self.assertEqual(shipment.status, Shipment.IN_TRANSIT)

    def test_create_shipment_with_default_status(self):
        data = {
            "tracking_number": "TRACK003",
            "origin": "Boston",
            "destination": "Atlanta",
            "weight_kg": "15.00",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        shipment = Shipment.objects.get(tracking_number="TRACK003")
        self.assertEqual(shipment.status, Shipment.PENDING)

    def test_create_shipment_missing_required_fields(self):
        data = {
            "tracking_number": "TRACK004",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("origin", response.data)
        self.assertIn("destination", response.data)
        self.assertIn("weight_kg", response.data)

    def test_create_shipment_invalid_weight(self):
        data = {
            "tracking_number": "TRACK005",
            "origin": "Portland",
            "destination": "Phoenix",
            "weight_kg": "not_a_number",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("weight_kg", response.data)

    def test_create_shipment_invalid_status(self):
        data = {
            "tracking_number": "TRACK006",
            "origin": "Dallas",
            "destination": "Houston",
            "weight_kg": "10.00",
            "status": "INVALID_STATUS",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("status", response.data)

    def test_create_shipment_tracking_number_too_long(self):
        data = {
            "tracking_number": "X" * 21,
            "origin": "San Diego",
            "destination": "Sacramento",
            "weight_kg": "8.00",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("tracking_number", response.data)

    def test_create_shipment_read_only_fields_ignored(self):
        data = {
            "id": 9999,
            "tracking_number": "TRACK007",
            "origin": "Las Vegas",
            "destination": "Salt Lake City",
            "weight_kg": "12.00",
            "created_at": "2020-01-01T00:00:00Z",
            "updated_at": "2020-01-01T00:00:00Z",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.assertNotEqual(response.data["id"], 9999)
        self.assertNotEqual(response.data["created_at"], "2020-01-01T00:00:00Z")

    def test_retrieve_shipment(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["tracking_number"], "TRACK001")
        self.assertEqual(response.data["origin"], "New York")
        self.assertEqual(response.data["destination"], "Los Angeles")
        self.assertEqual(response.data["weight_kg"], "10.50")
        self.assertEqual(response.data["status"], Shipment.PENDING)

    def test_retrieve_shipment_not_found(self):
        url = reverse("shipment-detail", kwargs={"pk": 99999})

        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_shipment_full(self):
        data = {
            "tracking_number": "TRACK001-UPDATED",
            "origin": "San Francisco",
            "destination": "Seattle",
            "weight_kg": "20.00",
            "status": Shipment.DELIVERED,
        }

        response = self.client.put(self.detail_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.tracking_number, "TRACK001-UPDATED")
        self.assertEqual(self.shipment.origin, "San Francisco")
        self.assertEqual(self.shipment.destination, "Seattle")
        self.assertEqual(self.shipment.weight_kg, Decimal("20.00"))
        self.assertEqual(self.shipment.status, Shipment.DELIVERED)

    def test_update_shipment_not_found(self):
        url = reverse("shipment-detail", kwargs={"pk": 99999})
        data = {
            "tracking_number": "TRACK999",
            "origin": "A",
            "destination": "B",
            "weight_kg": "1.00",
        }

        response = self.client.put(url, data)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_update_shipment_missing_fields(self):
        data = {
            "tracking_number": "TRACK001-UPDATED",
        }

        response = self.client.put(self.detail_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_partial_update_shipment(self):
        data = {"status": Shipment.IN_TRANSIT}

        response = self.client.patch(self.detail_url, data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.shipment.refresh_from_db()
        self.assertEqual(self.shipment.status, Shipment.IN_TRANSIT)
        self.assertEqual(self.shipment.tracking_number, "TRACK001")  # unchanged

    def test_partial_update_shipment_not_found(self):
        url = reverse("shipment-detail", kwargs={"pk": 99999})
        data = {"status": Shipment.CANCELLED}

        response = self.client.patch(url, data)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_shipment(self):
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Shipment.objects.count(), 0)

    def test_delete_shipment_not_found(self):
        url = reverse("shipment-detail", kwargs={"pk": 99999})

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_filter_by_tracking_number(self):
        Shipment.objects.create(
            tracking_number="TRACK002",
            origin="Chicago",
            destination="Miami",
            weight_kg=Decimal("5.00"),
        )

        response = self.client.get(self.list_url, {"tracking_number": "TRACK001"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["tracking_number"], "TRACK001")

    def test_filter_by_status(self):
        Shipment.objects.create(
            tracking_number="TRACK002",
            origin="Chicago",
            destination="Miami",
            weight_kg=Decimal("5.00"),
            status=Shipment.DELIVERED,
        )

        response = self.client.get(self.list_url, {"status": Shipment.DELIVERED})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["tracking_number"], "TRACK002")

    def test_filter_by_origin(self):
        response = self.client.get(self.list_url, {"origin": "New York"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_filter_by_destination(self):
        response = self.client.get(self.list_url, {"destination": "Los Angeles"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)

    def test_create_shipment_empty_body(self):
        response = self.client.post(self.list_url, {})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_shipment_same_tracking_number(self):
        data = {
            "tracking_number": "TRACK001",
            "origin": "A",
            "destination": "B",
            "weight_kg": "0.01",
        }

        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_create_shipment_negative_weight(self):
        data = {
            "tracking_number": "TRACK008",
            "origin": "A",
            "destination": "B",
            "weight_kg": "-5.00",
        }

        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


    def test_create_shipment_zero_weight(self):
        data = {
            "tracking_number": "TRACK009",
            "origin": "A",
            "destination": "B",
            "weight_kg": "0.00",
        }

        response = self.client.post(self.list_url, data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_shipment_weight_exceeds_max_digits(self):
        data = {
            "tracking_number": "TRACK010",
            "origin": "A",
            "destination": "B",
            "weight_kg": "12345678901234.00",
        }

        response = self.client.post(self.list_url, data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_all_status_values_valid(self):
        statuses = [
            Shipment.PENDING,
            Shipment.IN_TRANSIT,
            Shipment.DELIVERED,
            Shipment.CANCELLED,
        ]

        for i, status_value in enumerate(statuses):
            data = {
                "tracking_number": f"STATUS{i}",
                "origin": "Origin",
                "destination": "Destination",
                "weight_kg": "1.00",
                "status": status_value,
            }
            response = self.client.post(self.list_url, data)
            self.assertEqual(
                response.status_code,
                status.HTTP_201_CREATED,
                f"Failed for status: {status_value}",
            )
