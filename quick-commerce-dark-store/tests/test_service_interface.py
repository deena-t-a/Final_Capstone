import unittest

from dao.quick_commerce_service import QuickCommerceService


class TestQuickCommerceService(unittest.TestCase):

    def test_abstract_service_cannot_be_instantiated(self):

        with self.assertRaises(TypeError):
            QuickCommerceService()

    def test_service_defines_required_operations(self):

        required_methods = {
            "add_product",
            "update_product",
            "add_dark_store",
            "add_stock_batch",
            "get_products",
            "get_stores",
            "place_order",
            "pack_order",
            "assign_rider",
            "update_order_status",
            "cancel_order",
            "get_restock_suggestions",
            "get_low_stock_report",
            "get_expired_stock_report",
            "get_best_selling_report"
        }

        self.assertTrue(
            required_methods.issubset(
                QuickCommerceService.__abstractmethods__
            )
        )


if __name__ == "__main__":
    unittest.main()
