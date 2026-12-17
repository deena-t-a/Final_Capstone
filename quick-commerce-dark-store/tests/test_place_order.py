import unittest
from unittest.mock import patch, MagicMock
from datetime import date, timedelta
from decimal import Decimal

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from entity.customer import Customer
from entity.order_item import OrderItem
from exception.custom_exceptions import (
    ValidationException,
    InsufficientStockException,
    RecordNotFoundException
)


class TestPlaceOrder(unittest.TestCase):

    @patch("dao.quick_commerce_service_impl.MongoActivityLogger")
    def setUp(self, mock_logger):
        self.service = QuickCommerceServiceImpl()

        self.connection = MagicMock()
        self.cursor = self.connection.cursor.return_value

        self.service._get_connection = MagicMock(
            return_value=self.connection
        )

        self.customer = Customer(customer_id=1)

        self.cart = [
            OrderItem(product_id=1, quantity=2)
        ]

    def test_empty_cart_is_rejected(self):
        with self.assertRaises(ValidationException):
            self.service.place_order(
                self.customer,
                1,
                []
            )

        self.service._get_connection.assert_not_called()

    def test_customer_not_found(self):
        self.cursor.fetchone.return_value = None

        with self.assertRaises(RecordNotFoundException):
            self.service.place_order(
                self.customer,
                1,
                self.cart
            )

        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()

    def test_successful_order(self):
        # Customer, store, product, order ID, order item ID
        self.cursor.fetchone.side_effect = [
            (1,),
            (1,),
            (1, "Milk", Decimal("30.00")),
            (101,),
            (201,)
        ]

        # One valid batch with sufficient stock
        self.cursor.fetchall.return_value = [
            (10, 10, date.today() + timedelta(days=5))
        ]

        self.cursor.rowcount = 1

        order = self.service.place_order(
            self.customer,
            1,
            self.cart
        )

        self.assertEqual(order.order_id, 101)
        self.assertEqual(order.order_status, "Placed")
        self.assertEqual(order.subtotal, Decimal("60.00"))
        self.assertEqual(order.delivery_fee, Decimal("10.00"))
        self.assertEqual(order.grand_total, Decimal("70.00"))

        self.connection.commit.assert_called_once()
        self.connection.rollback.assert_not_called()

        self.cursor.close.assert_called_once()

    def test_insufficient_stock_rolls_back(self):
        self.cursor.fetchone.side_effect = [
            (1,),
            (1,),
            (1, "Milk", Decimal("30.00")),
        ]

        # Only one valid unit, but the cart requests two.
        self.cursor.fetchall.return_value = [
            (10, 1, date.today() + timedelta(days=5))
        ]

        self.cursor.fetchone.side_effect = [
            (1,),                              # customer check
            (1,),                              # store check
            (1, "Milk", Decimal("30.00")),     # product price
            (101,),                            # order INSERT → order_id
            (0,)                               # expired stock quantity
        ]

        with self.assertRaises(InsufficientStockException):
            self.service.place_order(
                self.customer,
                1,
                self.cart
            )

        self.connection.rollback.assert_called_once()
        self.connection.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
