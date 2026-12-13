import unittest
from decimal import Decimal

from entity.product import Product

class TestProduct(unittest.TestCase):

    def test_product_creation(self):
        product = Product(
            product_id=1,
            product_name="Milk",
            sku="MILK001",
            category="Dairy",
            unit_price=Decimal("30.00"),
            reorder_level=10,
            is_active=True
        )

        self.assertEqual(product.product_id, 1)
        self.assertEqual(product.product_name, "Milk")
        self.assertEqual(product.sku, "MILK001")
        self.assertEqual(product.unit_price, Decimal("30.00"))

    def test_property_update(self):
        product = Product(product_name="Milk")

        product.product_name = "Fresh Milk"

        self.assertEqual(product.product_name, "Fresh Milk")

    def test_default_values(self):
        product = Product()

        self.assertEqual(product.product_name, "")
        self.assertEqual(product.reorder_level, 10)
        self.assertTrue(product.is_active)

if __name__ == "__main__":
    unittest.main()