from datetime import datetime
from decimal import Decimal


class Order:

    def __init__(
        self,
        order_id=None,
        customer_id=None,
        store_id=None,
        rider_id=None,
        coupon_id=None,
        order_date=None,
        order_status="Placed",
        subtotal=Decimal("0.00"),
        discount_amount=Decimal("0.00"),
        delivery_fee=Decimal("0.00"),
        grand_total=Decimal("0.00")
    ):
        self._order_id = order_id
        self._customer_id = customer_id
        self._store_id = store_id
        self._rider_id = rider_id
        self._coupon_id = coupon_id
        self._order_date = order_date
        self._order_status = order_status
        self._subtotal = subtotal
        self._discount_amount = discount_amount
        self._delivery_fee = delivery_fee
        self._grand_total = grand_total

    @property
    def order_id(self):
        return self._order_id

    @order_id.setter
    def order_id(self, value):
        self._order_id = value

    @property
    def customer_id(self):
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value):
        self._customer_id = value

    @property
    def store_id(self):
        return self._store_id

    @store_id.setter
    def store_id(self, value):
        self._store_id = value

    @property
    def rider_id(self):
        return self._rider_id

    @rider_id.setter
    def rider_id(self, value):
        self._rider_id = value

    @property
    def coupon_id(self):
        return self._coupon_id

    @coupon_id.setter
    def coupon_id(self, value):
        self._coupon_id = value

    @property
    def order_date(self):
        return self._order_date

    @order_date.setter
    def order_date(self, value):
        self._order_date = value

    @property
    def order_status(self):
        return self._order_status

    @order_status.setter
    def order_status(self, value):
        self._order_status = value

    @property
    def subtotal(self):
        return self._subtotal

    @subtotal.setter
    def subtotal(self, value):
        self._subtotal = value

    @property
    def discount_amount(self):
        return self._discount_amount

    @discount_amount.setter
    def discount_amount(self, value):
        self._discount_amount = value

    @property
    def delivery_fee(self):
        return self._delivery_fee

    @delivery_fee.setter
    def delivery_fee(self, value):
        self._delivery_fee = value

    @property
    def grand_total(self):
        return self._grand_total

    @grand_total.setter
    def grand_total(self, value):
        self._grand_total = value
