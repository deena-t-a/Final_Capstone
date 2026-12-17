import unittest
from decimal import Decimal
from unittest.mock import patch, MagicMock

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from entity.product import Product
from exception.custom_exceptions import ValidationException


class TestProductService(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    @patch("dao.quick_commerce_service_impl.SQLServerConnection")
    def setUp(self, mock_sql, mock_mongo):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = MagicMock()

        mock_sql.get_connection.return_value = self.connection
        self.connection.cursor.return_value = self.cursor

        self.service._get_connection = lambda: self.connection

    def test_add_product(self):
        self.cursor.fetchone.return_value = (101,)

        product = Product(
            product_name="Orange Juice",
            sku="OJ101",
            category="Beverages",
            unit_price=Decimal("80.00"),
            reorder_level=10,
            is_active=True
        )

        product_id = self.service.add_product(product)

        self.assertEqual(product_id, 101)
        self.assertEqual(product.product_id, 101)
        self.connection.commit.assert_called_once()

    def test_add_product_rejects_empty_name(self):
        product = Product(
            product_name="",
            sku="OJ102",
            category="Beverages",
            unit_price=Decimal("80.00")
        )

        with self.assertRaises(ValidationException):
            self.service.add_product(product)

    def test_update_product(self):
        self.cursor.rowcount = 1

        product = Product(
            product_id=101,
            product_name="Orange Juice",
            sku="OJ101",
            category="Beverages",
            unit_price=Decimal("85.00"),
            reorder_level=10,
            is_active=True
        )

        result = self.service.update_product(product)

        self.assertTrue(result)
        self.connection.commit.assert_called_once()

    def test_get_products(self):
        self.cursor.fetchall.return_value = [
            (101, "Orange Juice", "OJ101", "Beverages",
             Decimal("80.00"), 10, True)
        ]

        products = self.service.get_products()

        self.assertEqual(len(products), 1)
        self.assertIsInstance(products[0], Product)
        self.assertEqual(products[0].product_name, "Orange Juice")


if __name__ == "__main__":
    unittest.main()
