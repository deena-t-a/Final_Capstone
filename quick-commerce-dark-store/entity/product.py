from decimal import Decimal

class Product:
    def __init__(
            self, 
            product_id=None,
            product_name="",
            sku="",
            category="",
            unit_price=Decimal("0.00"),
            reorder_level=10,
            is_active=True
    ):
        self._product_id = product_id
        self._product_name = product_name
        self._sku = sku
        self._category = category
        self._unit_price = unit_price
        self._reorder_level = reorder_level
        self._is_active = is_active

    @property
    def product_id(self):
        return self._product_id

    @product_id.setter
    def product_id(self, value):
        self._product_id = value

    @property
    def product_name(self):
        return self._product_name

    @product_name.setter
    def product_name(self, value):
        self._product_name = value

    @property
    def sku(self):
        return self._sku

    @sku.setter
    def sku(self, value):
        self._sku = value

    @property
    def category(self):
        return self._category

    @category.setter
    def category(self, value):
        self._category = value

    @property
    def unit_price(self):
        return self._unit_price

    @unit_price.setter
    def unit_price(self, value):
        self._unit_price = value

    @property
    def reorder_level(self):
        return self._reorder_level

    @reorder_level.setter
    def reorder_level(self, value):
        self._reorder_level = value

    @property
    def is_active(self):
        return self._is_active

    @is_active.setter
    def is_active(self, value):
        self._is_active = value