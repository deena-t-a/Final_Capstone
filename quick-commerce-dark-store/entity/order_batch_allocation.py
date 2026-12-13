from datetime import datetime

class OrderBatchAllocation:

    def __init__(
        self,
        allocation_id=None,
        order_item_id=None,
        batch_id=None,
        quantity_allocated=0,
        allocated_at=None
    ):
        self._allocation_id = allocation_id
        self._order_item_id = order_item_id
        self._batch_id = batch_id
        self._quantity_allocated = quantity_allocated
        self._allocated_at = allocated_at

    @property
    def allocation_id(self):
        return self._allocation_id

    @allocation_id.setter
    def allocation_id(self, value):
        self._allocation_id = value

    @property
    def order_item_id(self):
        return self._order_item_id

    @order_item_id.setter
    def order_item_id(self, value):
        self._order_item_id = value

    @property
    def batch_id(self):
        return self._batch_id

    @batch_id.setter
    def batch_id(self, value):
        self._batch_id = value

    @property
    def quantity_allocated(self):
        return self._quantity_allocated

    @quantity_allocated.setter
    def quantity_allocated(self, value):
        self._quantity_allocated = value

    @property
    def allocated_at(self):
        return self._allocated_at

    @allocated_at.setter
    def allocated_at(self, value):
        self._allocated_at = value
