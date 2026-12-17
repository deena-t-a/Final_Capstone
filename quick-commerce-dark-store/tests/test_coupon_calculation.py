import unittest
from decimal import Decimal
from unittest.mock import MagicMock, patch
from datetime import date, timedelta

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from exception.custom_exceptions import InvalidCouponException


class TestCouponCalculation(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_mongo):
        self.service = QuickCommerceServiceImpl()
        self.cursor = MagicMock()

    def test_percentage_coupon(self):
        today = date.today()

        self.cursor.fetchone.return_value = (
            "SAVE10",
            "PERCENT",
            Decimal("10.00"),
            Decimal("500.00"),
            Decimal("100.00"),
            today - timedelta(days=1),
            today + timedelta(days=10),
            True
        )

        discount = self.service._calculate_coupon_discount(
            self.cursor,
            1,
            Decimal("1000.00")
        )

        self.assertEqual(discount, Decimal("100.00"))

    def test_coupon_rejected_below_minimum(self):
        today = date.today()

        self.cursor.fetchone.return_value = (
            "SAVE10",
            "PERCENT",
            Decimal("10.00"),
            Decimal("500.00"),
            Decimal("100.00"),
            today - timedelta(days=1),
            today + timedelta(days=10),
            True
        )

        with self.assertRaises(InvalidCouponException):
            self.service._calculate_coupon_discount(
                self.cursor,
                1,
                Decimal("400.00")
            )

    def test_no_coupon(self):
        discount = self.service._calculate_coupon_discount(
            self.cursor,
            None,
            Decimal("250.00")
        )

        self.assertEqual(discount, Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
