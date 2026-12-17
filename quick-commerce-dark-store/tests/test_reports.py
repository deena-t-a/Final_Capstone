import unittest
from unittest.mock import MagicMock, patch

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl


class TestReports(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_logger):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value

        self.service._get_connection = MagicMock(
            return_value=self.connection
        )

    def test_low_stock_report(self):
        self.cursor.fetchall.return_value = [
            (1, "Store A", 101, "Milk", 20, 5, 15)
        ]

        result = self.service.get_low_stock_report()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["shortage_quantity"], 15)

    def test_expired_stock_report(self):
        self.cursor.fetchall.return_value = [
            (1, "Store A", 101, "Milk", 5, 150)
        ]

        result = self.service.get_expired_stock_report()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["expired_stock"], 5)
        self.assertEqual(result[0]["expired_stock_value"], 150)

    def test_best_selling_report(self):
        self.cursor.fetchall.return_value = [
            (1, "Store A", 101, "Milk", 50, 1500, 1),
            (1, "Store A", 102, "Bread", 30, 900, 2)
        ]

        result = self.service.get_best_selling_report()

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["sales_rank"], 1)
        self.assertEqual(result[1]["sales_rank"], 2)

    def test_empty_report(self):
        self.cursor.fetchall.return_value = []

        self.assertEqual(self.service.get_low_stock_report(), [])

    def test_report_cursor_closed(self):
        self.cursor.fetchall.return_value = []

        self.service.get_expired_stock_report()

        self.cursor.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()
