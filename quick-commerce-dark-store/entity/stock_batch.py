from datetime import date
from decimal import Decimal

class StockBatch:
    def __init__(
            self,
            batch_id=None,
            product_id=None,
            store_id=None,
            batch_code="",
            quantity_received=0,
            quantity_available=0,
            unit_cost=Decimal("0.00"),
            received_date=None,
            expiry_date=None
    ):
        self._batch_id = batch_id
        self._product_id = product_id
        self._store_id = store_id
        self._batch_code = batch_code
        self._quantity_received = quantity_received
        self._quantity_available = quantity_available
        self._unit_cost = unit_cost
        self._received_date = received_date 
        self._expiry_date = expiry_date 

    @property
    def batch_id(self):
        return self._batch_id

    @batch_id.setter
    def batch_id(self, value):
        self._batch_id = value

    @property
    def product_id(self):
        return self._product_id

    @product_id.setter
    def product_id(self, value):
        self._product_id = value

    @property
    def store_id(self):
        return self._store_id

    @store_id.setter
    def store_id(self, value):
        self._store_id = value

    @property
    def batch_code(self):
        return self._batch_code

    @batch_code.setter
    def batch_code(self, value):
        self._batch_code = value

    @property
    def quantity_received(self):
        return self._quantity_received

    @quantity_received.setter
    def quantity_received(self, value):
        self._quantity_received = value

    @property
    def quantity_available(self):
        return self._quantity_available

    @quantity_available.setter
    def quantity_available(self, value):
        self._quantity_available = value

    @property
    def unit_cost(self):
        return self._unit_cost

    @unit_cost.setter
    def unit_cost(self, value):
        self._unit_cost = value

    @property
    def received_date(self):
        return self._received_date

    @received_date.setter
    def received_date(self, value):
        self._received_date = value

    @property
    def expiry_date(self):
        return self._expiry_date

    @expiry_date.setter
    def expiry_date(self, value):
        self._expiry_date = value