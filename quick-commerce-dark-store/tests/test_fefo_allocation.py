import unittest
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from exception.custom_exceptions import (
    InsufficientStockException,
    ExpiredStockException
)


class TestFEFOAllocation(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_mongo):
        self.service = QuickCommerceServiceImpl()
        self.cursor = MagicMock()

    def test_fefo_allocates_earliest_expiry_first(self):
        self.cursor.fetchall.return_value = [
            (2, 15, None),
            (3, 30, None)
        ]
        self.cursor.rowcount = 1

        allocations = self.service._allocate_stock(
            self.cursor,
            product_id=1,
            store_id=1,
            requested_quantity=25
        )

        self.assertEqual(
            allocations,
            [(2, 15), (3, 10)]
        )

        self.assertEqual(
            self.cursor.execute.call_count,
            3
        )

    def test_insufficient_stock_is_rejected(self):
        self.cursor.fetchall.return_value = [
            (2, 5, None)
        ]

        self.cursor.fetchone.return_value = (0,)

        with self.assertRaises(InsufficientStockException):
            self.service._allocate_stock(
                self.cursor,
                product_id=1,
                store_id=1,
                requested_quantity=10
            )

    def test_expired_stock_is_not_used(self):
        self.cursor.fetchall.return_value = []

        self.cursor.fetchone.return_value = (20,)

        with self.assertRaises(ExpiredStockException):
            self.service._allocate_stock(
                self.cursor,
                product_id=1,
                store_id=1,
                requested_quantity=10
            )


if __name__ == "__main__":
    unittest.main()
