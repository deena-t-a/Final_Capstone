import unittest
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from exception.custom_exceptions import (
    ValidationException,
    RecordNotFoundException
)


class TestRestockSuggestions(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_logger):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value

        self.service._get_connection = MagicMock(
            return_value=self.connection
        )

    def test_restock_suggestions_returned(self):
        self.cursor.fetchone.return_value = (1,)
        self.cursor.fetchall.return_value = [
            (101, "Milk", "MILK01", 20, 5, 15),
            (102, "Bread", "BRD01", 15, 10, 5)
        ]

        result = self.service.get_restock_suggestions(1)

        self.assertEqual(len(result), 2)
        self.assertEqual(
            result[0]["suggested_reorder_quantity"], 15
        )
        self.assertEqual(result[1]["usable_stock"], 10)

    def test_no_restock_suggestions(self):
        self.cursor.fetchone.return_value = (1,)
        self.cursor.fetchall.return_value = []

        result = self.service.get_restock_suggestions(1)

        self.assertEqual(result, [])

    def test_invalid_store_id(self):
        with self.assertRaises(ValidationException):
            self.service.get_restock_suggestions(0)

        self.service._get_connection.assert_not_called()

    def test_store_not_found(self):
        self.cursor.fetchone.return_value = None

        with self.assertRaises(RecordNotFoundException):
            self.service.get_restock_suggestions(999)

    def test_database_cursor_is_closed(self):
        self.cursor.fetchone.return_value = (1,)
        self.cursor.fetchall.return_value = []

        self.service.get_restock_suggestions(1)

        self.cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
