from abc import ABC, abstractmethod
from decimal import Decimal
from datetime import date

from entity import (
    Product,
    DarkStore,
    StockBatch,
    Customer,
    Rider, 
    Coupon,
    Order,
    OrderItem
)

class QuickCommerceService(ABC):

    # FR1: Product, store and inventory management

    @abstractmethod
    def add_product(self, product: Product) -> int:
        pass

    @abstractmethod
    def update_product(self, product: Product) -> bool:
        pass

    @abstractmethod
    def add_dark_store(self, store: DarkStore) -> int:
        pass

    @abstractmethod
    def add_stock_batch(self, batch: StockBatch) -> int:
        pass

    @abstractmethod
    def get_products(self) -> list[Product]:
        pass

    @abstractmethod
    def get_stores(self) -> list[DarkStore]:
        pass

    # FR2: Cart, coupon and order placement

    @abstractmethod
    def place_order (
        self,
        customer: Customer,
        store_id: int,
        card_items: list[OrderItem],
        coupon: Coupon | None = None
    ) -> Order:
        pass

    # FR3: Packing, rider assignment and delivery

    @abstractmethod
    def pack_order(self, order_id: int) -> bool:
        pass

    @abstractmethod
    def assign_rider(self, order_id: int, rider_id: int) -> bool:
        pass

    @abstractmethod
    def update_order_status(self, order_id: int, new_status: str) -> bool:
        pass

    # FR4: Cancellation and stock restoration

    @abstractmethod
    def cancel_order(self, order_id: int) -> bool:
        pass

    # FR5: Restocking suggestions

    @abstractmethod
    def get_restock_suggestions(
        self,
        store_id: int
    ) -> list[dict]:
        pass

    # R1-R3: Reports

    @abstractmethod
    def get_low_stock_report(self) -> list[dict]:
        pass

    @abstractmethod
    def get_expired_stock_report(self) -> list[dict]:
        pass

    @abstractmethod
    def get_best_selling_report(self) -> list[dict]:
        pass
    