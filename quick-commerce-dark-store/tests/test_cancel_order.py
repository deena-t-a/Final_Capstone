import unittest
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from exception.custom_exceptions import (
    InvalidOrderStateException,
    RecordNotFoundException
)


class TestCancelOrder(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_logger):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value

        self.service._get_connection = MagicMock(
            return_value=self.connection
        )

    def test_cancel_placed_order(self):
        self.cursor.fetchone.return_value = ("Placed",)
        self.cursor.fetchall.return_value = [
            (10, 3),
            (12, 2)
        ]
        self.cursor.rowcount = 1

        result = self.service.cancel_order(101)

        self.assertTrue(result)
        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()

        # SELECT order, SELECT allocations, two batch restorations, one order update.
        self.assertEqual(self.cursor.execute.call_count, 5)

    def test_cancel_packed_order(self):
        self.cursor.fetchone.return_value = ("Packed",)
        self.cursor.fetchall.return_value = [(10, 2)]
        self.cursor.rowcount = 1

        result = self.service.cancel_order(101)

        self.assertTrue(result)
        self.connection.commit.assert_called_once()

    def test_cancel_delivered_order_rejected(self):
        self.cursor.fetchone.return_value = ("Delivered",)

        with self.assertRaises(InvalidOrderStateException):
            self.service.cancel_order(101)

        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()

    def test_order_not_found(self):
        self.cursor.fetchone.return_value = None

        with self.assertRaises(RecordNotFoundException):
            self.service.cancel_order(999)

        self.connection.rollback.assert_called_once()

    def test_missing_allocations_rejected(self):
        self.cursor.fetchone.return_value = ("Placed",)
        self.cursor.fetchall.return_value = []

        with self.assertRaises(InvalidOrderStateException):
            self.service.cancel_order(101)

        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
