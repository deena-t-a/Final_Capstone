from decimal import Decimal

class OrderItem:
    def __init__(
        self,
        order_item_id=None,
        order_id=None,
        product_id=None,
        quantity=1,
        unit_price=Decimal("0.00"),
        total_price=Decimal("0.00"),
        line_total=Decimal("0.00")
    ):
        self._order_item_id = order_item_id
        self._order_id = order_id
        self._product_id = product_id
        self._quantity = quantity
        self._unit_price = unit_price
        self._total_price = total_price
        self._line_total = line_total

    @property
    def order_item_id(self):
        return self._order_item_id

    @order_item_id.setter
    def order_item_id(self, value):
        self._order_item_id = value

    @property
    def order_id(self):
        return self._order_id

    @order_id.setter
    def order_id(self, value):
        self._order_id = value

    @property
    def product_id(self):
        return self._product_id

    @product_id.setter
    def product_id(self, value):
        self._product_id = value

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        self._quantity = value

    @property
    def unit_price(self):
        return self._unit_price

    @unit_price.setter
    def unit_price(self, value):
        self._unit_price = value

    @property
    def total_price(self):
        return self._total_price

    @total_price.setter
    def total_price(self, value):
        self._total_price = value

    @property
    def line_total(self):
        return self._line_total

    @line_total.setter
    def line_total(self, value):
        self._line_total = value