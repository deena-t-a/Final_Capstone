import unittest
from datetime import date, datetime
from decimal import Decimal

from entity import (
    Product,
    DarkStore,
    StockBatch,
    Customer,
    Rider,
    Coupon,
    Order,
    OrderItem,
    OrderBatchAllocation
)

class TestEntities(unittest.TestCase):

    def test_product(self):
        product = Product(product_name="Milk")
        self.assertEqual(product.product_name, "Milk")

    def test_dark_store(self):
        store = DarkStore(store_name="Chennai Store")
        self.assertEqual(store.store_name, "Chennai Store")

    def test_stock_batch(self):
        batch = StockBatch(
            batch_code="MILK001",
            expiry_date=date(2026, 12, 31)
        )
        self.assertEqual(batch.batch_code, "MILK001")
        self.assertEqual(batch.expiry_date, date(2026, 12, 31))

    def test_customer(self):
        customer = Customer(customer_name="Arun")
        self.assertEqual(customer.customer_name, "Arun")

    def test_rider(self):
        rider = Rider(rider_name="Kumar")
        self.assertEqual(rider.rider_name, "Kumar")

    def test_coupon(self):
        coupon = Coupon(
            coupon_code="SAVE10",
            discount_value=Decimal("10.00")
        )
        self.assertEqual(coupon.coupon_code, "SAVE10")
        self.assertEqual(coupon.discount_value, Decimal("10.00"))

    def test_order(self):
        order = Order(
            order_status="Placed",
            grand_total=Decimal("150.00")
        )
        self.assertEqual(order.order_status, "Placed")
        self.assertEqual(order.grand_total, Decimal("150.00"))

    def test_order_item(self):
        item = OrderItem(
            quantity=3,
            unit_price=Decimal("30.00"),
            line_total=Decimal("90.00")
        )
        self.assertEqual(item.quantity, 3)
        self.assertEqual(item.line_total, Decimal("90.00"))

    def test_order_batch_allocation(self):
        allocation = OrderBatchAllocation(
            batch_id=5,
            quantity_allocated=3,
            allocated_at=datetime.now()
        )
        self.assertEqual(allocation.batch_id, 5)
        self.assertEqual(allocation.quantity_allocated, 3)

if __name__ == "__main__":
    unittest.main()


