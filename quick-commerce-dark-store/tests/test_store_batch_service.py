import unittest
from decimal import Decimal
from datetime import date
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from entity.dark_store import DarkStore
from entity.stock_batch import StockBatch
from exception.custom_exceptions import (
    ValidationException,
    RecordNotFoundException
)


class TestStoreBatchService(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_mongo):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = MagicMock()

        self.service._get_connection = lambda: self.connection
        self.connection.cursor.return_value = self.cursor

    def test_add_dark_store(self):
        self.cursor.fetchone.return_value = (10,)

        store = DarkStore(
            store_name="Chennai Central",
            address="Anna Salai",
            city="Chennai",
            pincode="600002",
            is_active=True
        )

        store_id = self.service.add_dark_store(store)

        self.assertEqual(store_id, 10)
        self.assertEqual(store.store_id, 10)
        self.connection.commit.assert_called_once()

    def test_add_dark_store_rejects_empty_name(self):
        store = DarkStore(
            store_name="",
            address="Anna Salai",
            city="Chennai",
            pincode="600002"
        )

        with self.assertRaises(ValidationException):
            self.service.add_dark_store(store)

    def test_get_stores(self):
        self.cursor.fetchall.return_value = [
            (10, "Chennai Central", "Anna Salai",
             "Chennai", "600002", True)
        ]

        stores = self.service.get_stores()

        self.assertEqual(len(stores), 1)
        self.assertIsInstance(stores[0], DarkStore)

    def test_add_stock_batch(self):
        self.cursor.fetchone.side_effect = [
            (1,),       # Product exists
            (10,),      # Store exists
            (50,)       # Generated batch ID
        ]

        batch = StockBatch(
            product_id=1,
            store_id=10,
            batch_code="MILK-BATCH-01",
            quantity_received=100,
            quantity_available=100,
            unit_cost=Decimal("25.00"),
            received_date=date.today(),
            expiry_date=date(2027, 1, 15)
        )

        batch_id = self.service.add_stock_batch(batch)

        self.assertEqual(batch_id, 50)
        self.assertEqual(batch.batch_id, 50)
        self.connection.commit.assert_called_once()

    def test_stock_batch_rejects_invalid_quantity(self):
        batch = StockBatch(
            product_id=1,
            store_id=10,
            batch_code="MILK-BATCH-02",
            quantity_received=100,
            quantity_available=120,
            unit_cost=Decimal("25.00"),
            received_date=date.today(),
            expiry_date=date(2027, 1, 15)
        )

        with self.assertRaises(ValidationException):
            self.service.add_stock_batch(batch)


if __name__ == "__main__":
    unittest.main()
