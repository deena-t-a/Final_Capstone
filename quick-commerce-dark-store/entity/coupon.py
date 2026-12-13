from datetime import date
from decimal import Decimal

class Coupon:
    def __init__(
        self,
        coupon_id=None,
        coupon_code="",
        discount_type="PERCENT",
        discount_value=Decimal("0.00"),
        minimum_cart_value=Decimal("0.00"),
        maximum_discount=None,
        valid_from=None,
        valid_until=None,
        is_active=True
    ):
        self._coupon_id = coupon_id
        self._coupon_code = coupon_code   
        self._discount_type = discount_type
        self._discount_value = discount_value
        self._minimum_cart_value = minimum_cart_value
        self._maximum_discount = maximum_discount
        self._valid_from = valid_from
        self._valid_until = valid_until
        self._is_active = is_active

    @property
    def coupon_id(self):
        return self._coupon_id

    @coupon_id.setter
    def coupon_id(self, value):
        self._coupon_id = value

    @property
    def coupon_code(self):
        return self._coupon_code

    @coupon_code.setter
    def coupon_code(self, value):
        self._coupon_code = value

    @property
    def discount_type(self):
        return self._discount_type

    @discount_type.setter
    def discount_type(self, value):
        self._discount_type = value

    @property
    def discount_value(self):
        return self._discount_value

    @discount_value.setter
    def discount_value(self, value):
        self._discount_value = value

    @property
    def minimum_cart_value(self):
        return self._minimum_cart_value

    @minimum_cart_value.setter
    def minimum_cart_value(self, value):
        self._minimum_cart_value = value

    @property
    def maximum_discount(self):
        return self._maximum_discount

    @maximum_discount.setter
    def maximum_discount(self, value):
        self._maximum_discount = value

    @property
    def valid_from(self):
        return self._valid_from

    @valid_from.setter
    def valid_from(self, value):
        self._valid_from = value

    @property
    def valid_until(self):
        return self._valid_until

    @valid_until.setter
    def valid_until(self, value):
        self._valid_until = value

    @property
    def is_active(self):
        return self._is_active

    @is_active.setter
    def is_active(self, value):
        self._is_active = value
   