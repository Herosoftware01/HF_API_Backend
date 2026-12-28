import json

from django.test import TestCase

from .models import Out_Supplier


LIST_URL = "/production_master/out_supplier/"


def detail_url(pk):
    return f"{LIST_URL}{pk}/"


class OutSupplierAPITests(TestCase):

    def post(self, payload):
        return self.client.post(LIST_URL, data=json.dumps(payload), content_type="application/json")

    def put(self, pk, payload):
        return self.client.put(detail_url(pk), data=json.dumps(payload), content_type="application/json")

    def make(self, name="ABC Prints", **extra):
        return Out_Supplier.objects.create(
            supplier_name=name,
            supplier_address=extra.get("supplier_address", "12 Main Road, Tiruppur"),
            supplier_contact=extra.get("supplier_contact"),
            supplier_email=extra.get("supplier_email"),
        )

    # ---- list ------------------------------------------------------------

    def test_empty_list(self):
        res = self.client.get(LIST_URL)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json(), [])

    def test_list_returns_all_fields_newest_first(self):
        older = self.make("Older Supplier")
        newer = self.make("Newer Supplier", supplier_contact="9876543210", supplier_email="new@example.com")

        res = self.client.get(LIST_URL)

        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual([row["id"] for row in data], [newer.id, older.id])
        self.assertEqual(
            set(data[0].keys()),
            {"id", "supplier_name", "supplier_address", "supplier_contact", "supplier_email", "created_at"},
        )
        self.assertEqual(data[0]["supplier_email"], "new@example.com")

    # ---- create ----------------------------------------------------------

    def test_create_valid_supplier(self):
        res = self.post({
            "supplier_name": "ABC Prints",
            "supplier_address": "12 Main Road",
            "supplier_contact": "9876543210",
            "supplier_email": "abc@example.com",
        })

        self.assertEqual(res.status_code, 201)
        body = res.json()
        self.assertEqual(body["message"], "Created Successfully")
        obj = Out_Supplier.objects.get(id=body["id"])
        self.assertEqual(obj.supplier_contact, "9876543210")
        self.assertIsNotNone(obj.created_at)

    def test_create_with_optional_fields_empty(self):
        res = self.post({"supplier_name": "  Only Required  ", "supplier_address": "Somewhere",
                         "supplier_contact": "", "supplier_email": ""})

        self.assertEqual(res.status_code, 201)
        obj = Out_Supplier.objects.get(id=res.json()["id"])
        self.assertEqual(obj.supplier_name, "Only Required")
        self.assertIsNone(obj.supplier_contact)
        self.assertIsNone(obj.supplier_email)

    # ---- validation ------------------------------------------------------

    def test_blank_name_rejected(self):
        res = self.post({"supplier_name": "   ", "supplier_address": "Somewhere"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("name", res.json()["message"].lower())
        self.assertEqual(Out_Supplier.objects.count(), 0)

    def test_blank_address_rejected(self):
        res = self.post({"supplier_name": "ABC", "supplier_address": ""})
        self.assertEqual(res.status_code, 400)
        self.assertIn("address", res.json()["message"].lower())
        self.assertEqual(Out_Supplier.objects.count(), 0)

    def test_invalid_email_rejected(self):
        res = self.post({"supplier_name": "ABC", "supplier_address": "X", "supplier_email": "abc@"})
        self.assertEqual(res.status_code, 400)
        self.assertIn("email", res.json()["message"].lower())
        self.assertEqual(Out_Supplier.objects.count(), 0)

    def test_too_long_name_rejected(self):
        res = self.post({"supplier_name": "A" * 101, "supplier_address": "X"})
        self.assertEqual(res.status_code, 400)
        self.assertEqual(Out_Supplier.objects.count(), 0)

    def test_invalid_json_rejected(self):
        res = self.client.post(LIST_URL, data="not json", content_type="application/json")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["message"], "Invalid request body")

    def test_duplicate_name_on_create_rejected(self):
        self.make("ABC Prints")
        res = self.post({"supplier_name": " abc prints ", "supplier_address": "X"})
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["message"], "Supplier already exists")
        self.assertEqual(Out_Supplier.objects.count(), 1)

    def test_duplicate_name_on_update_rejected(self):
        self.make("ABC Prints")
        other = self.make("XYZ Traders")
        res = self.put(other.id, {"supplier_name": "ABC PRINTS", "supplier_address": "X"})
        self.assertEqual(res.status_code, 400)
        other.refresh_from_db()
        self.assertEqual(other.supplier_name, "XYZ Traders")

    # ---- read / update ---------------------------------------------------

    def test_get_single_supplier(self):
        obj = self.make()
        res = self.client.get(detail_url(obj.id))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["supplier_name"], "ABC Prints")

    def test_update_keeping_own_name(self):
        obj = self.make("ABC Prints")
        created_at = obj.created_at

        res = self.put(obj.id, {"supplier_name": "ABC Prints", "supplier_address": "New address",
                                "supplier_contact": "9000000000"})

        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["message"], "Updated Successfully")
        obj.refresh_from_db()
        self.assertEqual(obj.supplier_contact, "9000000000")
        self.assertEqual(obj.supplier_address, "New address")
        self.assertEqual(obj.created_at, created_at)

    def test_update_validation_applies(self):
        obj = self.make()
        res = self.put(obj.id, {"supplier_name": "ABC Prints", "supplier_address": "X", "supplier_email": "bad"})
        self.assertEqual(res.status_code, 400)

    def test_update_unknown_supplier(self):
        res = self.put(99999, {"supplier_name": "ABC", "supplier_address": "X"})
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json()["message"], "Supplier not found")

    # ---- delete ----------------------------------------------------------

    def test_delete_supplier(self):
        obj = self.make()
        res = self.client.delete(detail_url(obj.id))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["message"], "Deleted Successfully")
        self.assertEqual(self.client.get(LIST_URL).json(), [])

    def test_delete_unknown_supplier(self):
        res = self.client.delete(detail_url(99999))
        self.assertEqual(res.status_code, 404)
        self.assertEqual(res.json()["message"], "Supplier not found")
