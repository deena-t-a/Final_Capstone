import unittest
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from exception.custom_exceptions import (
    InvalidOrderStateException,
    RecordNotFoundException
)


class TestOrderLifecycle(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_logger):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value

        self.service._get_connection = MagicMock(
            return_value=self.connection
        )

    def test_pack_order_success(self):
        self.cursor.fetchone.return_value = ("Placed",)
        self.cursor.rowcount = 1

        result = self.service.pack_order(101)

        self.assertTrue(result)
        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()

    def test_pack_order_invalid_status(self):
        self.cursor.fetchone.return_value = ("Delivered",)

        with self.assertRaises(InvalidOrderStateException):
            self.service.pack_order(101)

        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()

    def test_pack_order_not_found(self):
        self.cursor.fetchone.return_value = None

        with self.assertRaises(RecordNotFoundException):
            self.service.pack_order(999)

        self.connection.rollback.assert_called_once()

    def test_assign_rider_success(self):
        self.cursor.fetchone.side_effect = [
            ("Packed", None),
            (5,)
        ]
        self.cursor.rowcount = 1

        result = self.service.assign_rider(101, 5)

        self.assertTrue(result)
        self.connection.commit.assert_called_once()

    def test_assign_rider_rejects_unpacked_order(self):
        self.cursor.fetchone.return_value = ("Placed", None)

        with self.assertRaises(InvalidOrderStateException):
            self.service.assign_rider(101, 5)

        self.connection.rollback.assert_called_once()

    def test_deliver_order_success(self):
        self.cursor.fetchone.return_value = ("OutForDelivery",)
        self.cursor.rowcount = 1

        result = self.service.update_order_status(
            101,
            "Delivered"
        )

        self.assertTrue(result)
        self.connection.commit.assert_called_once()

    def test_invalid_delivery_transition(self):
        self.cursor.fetchone.return_value = ("Placed",)

        with self.assertRaises(InvalidOrderStateException):
            self.service.update_order_status(
                101,
                "Delivered"
            )

        self.connection.rollback.assert_called_once()


if __name__ == "__main__":
    unittest.main()
