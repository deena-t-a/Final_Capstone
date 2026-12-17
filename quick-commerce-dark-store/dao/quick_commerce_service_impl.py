from dao.quick_commerce_service import QuickCommerceService
from dao.mongo_activity_logger import MongoActivityLogger
from util.sql_server_connection import SQLServerConnection

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from entity.product import Product
from entity.dark_store import DarkStore
from entity.stock_batch import StockBatch
from entity.customer import Customer
from entity.order import Order
from entity.order_item import OrderItem
from entity.coupon import Coupon

from exception.custom_exceptions import (
    ValidationException,
    RecordNotFoundException,
    InsufficientStockException,
    ExpiredStockException,
    InvalidCouponException,
    InvalidOrderStateException
)

class QuickCommerceServiceImpl(QuickCommerceService):

    DELIVERY_FEE = Decimal("10.00")

    def __init__(self):
        self.connection_manager = SQLServerConnection
        self.activity_logger = MongoActivityLogger()

    def _get_connection(self):
        return self.connection_manager.get_connection()

    def _log_activity(self, operation, record_id, details, actor="admin"):
        try:
            self.activity_logger.log_activity(
                operation=operation,
                record_id=record_id,
                actor=actor,
                details=details
            )
        except Exception as e:
            print(f"WARNING: Activity logging failed: {error}")

    @staticmethod
    def _rollback(connection):
        try:
            connection.rollback()
        except Exception:
            pass

    # FR1 - PRODUCT, STORE AND STOCK MANAGEMENT

    def add_product(self, product: Product) -> int:
        if not product.product_name.strip():
            raise ValidationException("Product name cannot be empty.")

        if not product.sku.strip():
            raise ValidationException("Product SKU cannot be empty.")

        if not product.category.strip():
            raise ValidationException("Product category cannot be empty.")

        price = Decimal(str(product.unit_price))

        if price < Decimal("0.00"):
            raise ValidationException("Product price cannot be negative.")

        if product.reorder_level < 0:
            raise ValidationException("Reorder level cannot be negative.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO dbo.Product (product_name, sku, category, unit_price, reorder_level, is_active)
                OUTPUT INSERTED.product_id
                VALUES (?, ?, ?, ?, ?, ?)
                """
            cursor.execute(
                query,
                product.product_name,
                product.sku,
                product.category,
                price,
                product.reorder_level,
                product.is_active
            )
            product_id = cursor.fetchone()[0]

            connection.commit()

            product.product_id = product_id

            self._log_activity(
                operation="ADD_PRODUCT",
                record_id=product_id,
                details={
                    "product_name": product.product_name,
                    "sku": product.sku,
                    "category": product.category
                }
            )
            return product_id

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    def update_product(self, product: Product) -> bool:
        """
        Update an existing product.
        Returns True when the product is updated.
        """

        if product.product_id is None:
            raise ValidationException("Product ID is required.")

        if not product.product_name.strip():
            raise ValidationException("Product name cannot be empty.")

        if not product.sku.strip():
            raise ValidationException("Product SKU cannot be empty.")

        if not product.category.strip():
            raise ValidationException("Product category cannot be empty.")

        price = Decimal(str(product.unit_price))

        if price < Decimal("0.00"):
            raise ValidationException("Product price cannot be negative.")

        if product.reorder_level < 0:
            raise ValidationException("Reorder level cannot be negative.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                UPDATE dbo.Product
                SET product_name = ?,
                    sku = ?,
                    category = ?,
                    unit_price = ?,
                    reorder_level = ?,
                    is_active = ?
                WHERE product_id = ?
            """

            cursor.execute(
                query,
                product.product_name,
                product.sku,
                product.category,
                price,
                product.reorder_level,
                product.is_active,
                product.product_id
            )

            if cursor.rowcount == 0:
                raise RecordNotFoundException(
                    f"Product ID {product.product_id} was not found."
                )

            connection.commit()

            self._log_activity(
                operation="UPDATE_PRODUCT",
                record_id=product.product_id,
                details={
                    "product_name": product.product_name,
                    "unit_price": str(price)
                }
            )

            return True

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()
 


    def add_dark_store(self, store: DarkStore) -> int:
        """
        Insert a new dark store and return its generated ID.
        """

        if not store.store_name.strip():
            raise ValidationException("Store name cannot be empty.")

        if not store.address.strip():
            raise ValidationException("Store address cannot be empty.")

        if not store.city.strip():
            raise ValidationException("City cannot be empty.")

        if not store.pincode.strip():
            raise ValidationException("Pincode cannot be empty.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                INSERT INTO dbo.DarkStore
                    (store_name, address, city, pincode, is_active)
                OUTPUT INSERTED.store_id
                VALUES (?, ?, ?, ?, ?)
            """

            cursor.execute(
                query,
                store.store_name,
                store.address,
                store.city,
                store.pincode,
                store.is_active
            )

            store_id = cursor.fetchone()[0]

            connection.commit()

            store.store_id = store_id

            self._log_activity(
                operation="ADD_DARK_STORE",
                record_id=store_id,
                details={
                    "store_name": store.store_name,
                    "city": store.city,
                    "pincode": store.pincode
                }
            )

            return store_id

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    def add_stock_batch(self, batch: StockBatch) -> int:
        """
        Insert a stock batch for an existing product and store.
        """

        if batch.product_id is None or batch.store_id is None:
            raise ValidationException(
                "Both product ID and store ID are required."
            )

        if not batch.batch_code.strip():
            raise ValidationException("Batch code cannot be empty.")

        if batch.quantity_received <= 0:
            raise ValidationException(
                "Received quantity must be greater than zero."
            )

        if not 0 <= batch.quantity_available <= batch.quantity_received:
            raise ValidationException(
                "Available quantity must be between zero and received quantity."
            )

        unit_cost = Decimal(str(batch.unit_cost))

        if unit_cost < Decimal("0.00"):
            raise ValidationException("Unit cost cannot be negative.")

        if batch.received_date is None or batch.expiry_date is None:
            raise ValidationException(
                "Received date and expiry date are required."
            )

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            # Validate that the product exists.
            cursor.execute(
                """
                SELECT product_id
                FROM dbo.Product
                WHERE product_id = ?
                """,
                batch.product_id
            )

            if cursor.fetchone() is None:
                raise RecordNotFoundException(
                    f"Product ID {batch.product_id} does not exist."
                )

            # Validate that the store exists.
            cursor.execute(
                """
                SELECT store_id
                FROM dbo.DarkStore
                WHERE store_id = ?
                """,
                batch.store_id
            )

            if cursor.fetchone() is None:
                raise RecordNotFoundException(
                    f"Store ID {batch.store_id} does not exist."
                )

            query = """
                INSERT INTO dbo.StockBatch
                    (
                        product_id,
                        store_id,
                        batch_code,
                        quantity_received,
                        quantity_available,
                        unit_cost,
                        received_date,
                        expiry_date
                    )
                OUTPUT INSERTED.batch_id
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(
                query,
                batch.product_id,
                batch.store_id,
                batch.batch_code,
                batch.quantity_received,
                batch.quantity_available,
                unit_cost,
                batch.received_date,
                batch.expiry_date
            )

            batch_id = cursor.fetchone()[0]

            connection.commit()

            batch.batch_id = batch_id

            self._log_activity(
                operation="ADD_STOCK_BATCH",
                record_id=batch_id,
                details={
                    "product_id": batch.product_id,
                    "store_id": batch.store_id,
                    "batch_code": batch.batch_code,
                    "quantity_received": batch.quantity_received,
                    "quantity_available": batch.quantity_available
                }
            )

            return batch_id

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    def get_products(self) -> list[Product]:
        """
        Retrieve all products and convert database rows
        into Product entity objects.
        """

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                SELECT
                    product_id,
                    product_name,
                    sku,
                    category,
                    unit_price,
                    reorder_level,
                    is_active
                FROM dbo.Product
                ORDER BY product_id
            """

            cursor.execute(query)
            rows = cursor.fetchall()

            products = []

            for row in rows:
                product = Product(
                    product_id=row[0],
                    product_name=row[1],
                    sku=row[2],
                    category=row[3],
                    unit_price=Decimal(str(row[4])),
                    reorder_level=row[5],
                    is_active=bool(row[6])
                )

                products.append(product)

            return products

        finally:
            cursor.close()


    def get_stores(self) -> list[DarkStore]:
        """
        Retrieve all dark stores as DarkStore entities.
        """

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            query = """
                SELECT
                    store_id,
                    store_name,
                    address,
                    city,
                    pincode,
                    is_active
                FROM dbo.DarkStore
                ORDER BY store_id
            """

            cursor.execute(query)
            rows = cursor.fetchall()

            stores = []

            for row in rows:
                store = DarkStore(
                    store_id=row[0],
                    store_name=row[1],
                    address=row[2],
                    city=row[3],
                    pincode=row[4],
                    is_active=bool(row[5])
                )

                stores.append(store)

            return stores

        finally:
            cursor.close()


    # FR2 - CART, COUPON AND ORDER PLACEMENT

    def _validate_cart(self, cart_items: list[OrderItem]) -> None:
        """Validate cart contents before accessing inventory."""

        if not cart_items:
            raise ValidationException("Cart cannot be empty.")

        seen_products = set()

        for item in cart_items:
            if item.product_id is None:
                raise ValidationException("Product ID is required.")

            if item.quantity <= 0:
                raise ValidationException(
                    "Cart item quantity must be greater than zero."
                )

            if item.product_id in seen_products:
                raise ValidationException(
                    "A product must appear only once in the cart."
                )

            seen_products.add(item.product_id)


    def _calculate_coupon_discount(
        self,
        cursor,
        coupon_id: int | None,
        subtotal: Decimal
    ) -> Decimal:
        """
        Validate a coupon against SQL Server and calculate its discount.
        Returns Decimal('0.00') when no coupon is supplied.
        """

        if coupon_id is None:
            return Decimal("0.00")

        cursor.execute(
            """
            SELECT
                coupon_code,
                discount_type,
                discount_value,
                minimum_cart_value,
                maximum_discount,
                valid_from,
                valid_until,
                is_active
            FROM dbo.Coupon
            WHERE coupon_id = ?
            """,
            coupon_id
        )

        coupon = cursor.fetchone()

        if coupon is None:
            raise InvalidCouponException("Coupon does not exist.")

        (
            coupon_code,
            discount_type,
            discount_value,
            minimum_cart_value,
            maximum_discount,
            valid_from,
            valid_until,
            is_active
        ) = coupon

        today = date.today()

        if not is_active:
            raise InvalidCouponException("Coupon is inactive.")

        if today < valid_from or today > valid_until:
            raise InvalidCouponException(
                "Coupon is outside its validity period."
            )

        if subtotal < Decimal(str(minimum_cart_value)):
            raise InvalidCouponException(
                "Cart value does not meet the coupon minimum."
            )

        discount_value = Decimal(str(discount_value))
        minimum_cart_value = Decimal(str(minimum_cart_value))

        if discount_type.upper() == "PERCENT":
            discount = subtotal * discount_value / Decimal("100")

            if maximum_discount is not None:
                discount = min(
                    discount,
                    Decimal(str(maximum_discount))
                )

        elif discount_type.upper() == "FIXED":
            discount = min(discount_value, subtotal)

        else:
            raise InvalidCouponException(
                f"Unsupported coupon type: {discount_type}"
            )

        discount = discount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP
        )

        return min(discount, subtotal)


    def _allocate_stock(
        self,
        cursor,
        product_id: int,
        store_id: int,
        requested_quantity: int
    ) -> list[tuple[int, int]]:
        """
        Allocate inventory using FEFO.

        Returns:
            List of (batch_id, allocated_quantity) tuples.
        """

        # Lock eligible rows until the surrounding transaction finishes.
        cursor.execute(
            """
            SELECT
                batch_id,
                quantity_available,
                expiry_date
            FROM dbo.StockBatch WITH (UPDLOCK, ROWLOCK)
            WHERE product_id = ?
            AND store_id = ?
            AND quantity_available > 0
            AND expiry_date >= CAST(GETDATE() AS DATE)
            ORDER BY expiry_date ASC, received_date ASC, batch_id ASC
            """,
            product_id,
            store_id
        )

        batches = cursor.fetchall()

        total_valid_stock = sum(
            row[1] for row in batches
        )

        # Reject before changing any batch quantities.
        if total_valid_stock < requested_quantity:

            cursor.execute(
                """
                SELECT COALESCE(SUM(quantity_available), 0)
                FROM dbo.StockBatch
                WHERE product_id = ?
                AND store_id = ?
                AND quantity_available > 0
                AND expiry_date < CAST(GETDATE() AS DATE)
                """,
                product_id,
                store_id
            )

            expired_stock = cursor.fetchone()[0]

            if total_valid_stock + expired_stock >= requested_quantity:
                raise ExpiredStockException(
                    "The requested quantity cannot be fulfilled "
                    "without using expired stock."
                )

            raise InsufficientStockException(
                f"Insufficient valid stock for product {product_id}. "
                f"Requested: {requested_quantity}, "
                f"Available: {total_valid_stock}."
            )

        remaining_quantity = requested_quantity
        allocations = []

        for batch in batches:

            if remaining_quantity == 0:
                break

            batch_id = batch[0]
            available_quantity = batch[1]

            allocated_quantity = min(
                available_quantity,
                remaining_quantity
            )

            # Deduct the allocated quantity from this batch.
            cursor.execute(
                """
                UPDATE dbo.StockBatch
                SET quantity_available = quantity_available - ?
                WHERE batch_id = ?
                AND quantity_available >= ?
                AND expiry_date >= CAST(GETDATE() AS DATE)
                """,
                allocated_quantity,
                batch_id,
                allocated_quantity
            )

            if cursor.rowcount != 1:
                raise InsufficientStockException(
                    f"Stock changed while allocating batch {batch_id}."
                )

            allocations.append(
                (batch_id, allocated_quantity)
            )

            remaining_quantity -= allocated_quantity

        if remaining_quantity > 0:
            raise InsufficientStockException(
                "Unable to allocate the requested stock."
            )

        return allocations



    def place_order(
        self,
        customer: Customer,
        store_id: int,
        cart_items: list[OrderItem],
        coupon: Coupon | None = None
    ) -> Order:
        """
        Place an order, validate coupons, allocate stock using FEFO,
        and save all related records in one SQL transaction.
        """

        self._validate_cart(cart_items)

        if customer.customer_id is None:
            raise ValidationException("Customer ID is required.")

        if store_id is None:
            raise ValidationException("Store ID is required.")

        coupon_id = coupon.coupon_id if coupon else None

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            # 1. Validate customer.
            cursor.execute(
                """
                SELECT customer_id
                FROM dbo.Customer
                WHERE customer_id = ?
                """,
                customer.customer_id
            )

            if cursor.fetchone() is None:
                raise RecordNotFoundException(
                    f"Customer {customer.customer_id} was not found."
                )

            # 2. Validate store.
            cursor.execute(
                """
                SELECT store_id
                FROM dbo.DarkStore
                WHERE store_id = ? AND is_active = 1
                """,
                store_id
            )

            if cursor.fetchone() is None:
                raise RecordNotFoundException(
                    f"Active store {store_id} was not found."
                )

            # 3. Retrieve authoritative product prices.
            subtotal = Decimal("0.00")
            validated_items = []

            for item in cart_items:
                cursor.execute(
                    """
                    SELECT product_id, product_name, unit_price
                    FROM dbo.Product
                    WHERE product_id = ? AND is_active = 1
                    """,
                    item.product_id
                )

                product = cursor.fetchone()

                if product is None:
                    raise RecordNotFoundException(
                        f"Active product {item.product_id} was not found."
                    )

                unit_price = Decimal(str(product[2]))

                line_total = (
                    unit_price * item.quantity
                ).quantize(
                    Decimal("0.01"),
                    rounding=ROUND_HALF_UP
                )

                subtotal += line_total

                validated_items.append({
                    "product_id": product[0],
                    "product_name": product[1],
                    "quantity": item.quantity,
                    "unit_price": unit_price,
                    "line_total": line_total
                })

            subtotal = subtotal.quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            # 4. Validate coupon and calculate discount.
            discount = self._calculate_coupon_discount(
                cursor,
                coupon_id,
                subtotal
            )

            delivery_fee = self.DELIVERY_FEE

            grand_total = (
                subtotal - discount + delivery_fee
            ).quantize(
                Decimal("0.01"),
                rounding=ROUND_HALF_UP
            )

            # 5. Create the order.
            cursor.execute(
                """
                INSERT INTO dbo.Orders
                    (
                        customer_id,
                        store_id,
                        rider_id,
                        coupon_id,
                        order_date,
                        order_status,
                        subtotal,
                        discount_amount,
                        delivery_fee,
                        grand_total
                    )
                OUTPUT INSERTED.order_id
                VALUES (
                    ?, ?, NULL, ?, GETDATE(), 'Placed',
                    ?, ?, ?, ?
                )
                """,
                customer.customer_id,
                store_id,
                coupon_id,
                subtotal,
                discount,
                delivery_fee,
                grand_total
            )

            order_id = cursor.fetchone()[0]

            # 6. Create order items and allocate stock.
            for item in validated_items:

                allocations = self._allocate_stock(
                    cursor,
                    item["product_id"],
                    store_id,
                    item["quantity"]
                )

                cursor.execute(
                    """
                    INSERT INTO dbo.OrderItem
                        (
                            order_id,
                            product_id,
                            quantity,
                            unit_price,
                            line_total
                        )
                    OUTPUT INSERTED.order_item_id
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    order_id,
                    item["product_id"],
                    item["quantity"],
                    item["unit_price"],
                    item["line_total"]
                )

                order_item_id = cursor.fetchone()[0]

                # 7. Record exactly which batches supplied the order.
                for batch_id, allocated_quantity in allocations:
                    cursor.execute(
                        """
                        INSERT INTO dbo.OrderBatchAllocation
                            (
                                order_item_id,
                                batch_id,
                                quantity_allocated
                            )
                        VALUES (?, ?, ?)
                        """,
                        order_item_id,
                        batch_id,
                        allocated_quantity
                    )

            # 8. Commit the entire SQL transaction.
            connection.commit()

            # 9. Log the successfully placed order in MongoDB.
            self._log_activity(
                operation="PLACE_ORDER",
                record_id=order_id,
                details={
                    "customer_id": customer.customer_id,
                    "store_id": store_id,
                    "subtotal": str(subtotal),
                    "discount": str(discount),
                    "delivery_fee": str(delivery_fee),
                    "grand_total": str(grand_total),
                    "items": len(validated_items)
                }
            )

            # 10. Return an Order entity.
            return Order(
                order_id=order_id,
                customer_id=customer.customer_id,
                store_id=store_id,
                rider_id=None,
                coupon_id=coupon_id,
                order_status="Placed",
                subtotal=subtotal,
                discount_amount=discount,
                delivery_fee=delivery_fee,
                grand_total=grand_total
            )

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    # FR3 - PACKING, RIDER AND DELIVERY

    def pack_order(self, order_id: int) -> bool:
        if not order_id or order_id <= 0:
            raise ValidationException("A valid order ID is required.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT order_status
                FROM dbo.Orders
                WHERE order_id = ?
                """,
                order_id
            )

            row = cursor.fetchone()

            if row is None:
                raise RecordNotFoundException(
                    f"Order {order_id} was not found."
                )

            current_status = row[0]

            if current_status != "Placed":
                raise InvalidOrderStateException(
                    f"Only Placed orders can be packed. "
                    f"Current status: {current_status}"
                )

            cursor.execute(
                """
                UPDATE dbo.Orders
                SET order_status = 'Packed'
                WHERE order_id = ?
                AND order_status = 'Placed'
                """,
                order_id
            )

            if cursor.rowcount != 1:
                raise InvalidOrderStateException(
                    "Order status changed. Packing was not completed."
                )

            connection.commit()

            self._log_activity(
                operation="PACK_ORDER",
                record_id=order_id,
                details={"previous_status": "Placed",
                        "new_status": "Packed"}
            )

            return True

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    def assign_rider(self, order_id: int, rider_id: int) -> bool:
        if not order_id or order_id <= 0:
            raise ValidationException("A valid order ID is required.")

        if not rider_id or rider_id <= 0:
            raise ValidationException("A valid rider ID is required.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT order_status, rider_id
                FROM dbo.Orders
                WHERE order_id = ?
                """,
                order_id
            )

            order = cursor.fetchone()

            if order is None:
                raise RecordNotFoundException(
                    f"Order {order_id} was not found."
                )

            current_status = order[0]

            if current_status != "Packed":
                raise InvalidOrderStateException(
                    "A rider can only be assigned to a Packed order."
                )

            if order[1] is not None:
                raise InvalidOrderStateException(
                    "A rider is already assigned to this order."
                )

            cursor.execute(
                """
                SELECT rider_id
                FROM dbo.Rider
                WHERE rider_id = ?
                """,
                rider_id
            )

            rider = cursor.fetchone()

            if rider is None:
                raise RecordNotFoundException(
                    f"Rider {rider_id} was not found."
                )

            cursor.execute(
                """
                UPDATE dbo.Orders
                SET rider_id = ?,
                    order_status = 'OutForDelivery'
                WHERE order_id = ?
                AND order_status = 'Packed'
                AND rider_id IS NULL
                """,
                rider_id,
                order_id
            )

            if cursor.rowcount != 1:
                raise InvalidOrderStateException(
                    "Rider assignment could not be completed."
                )

            connection.commit()

            self._log_activity(
                operation="ASSIGN_RIDER",
                record_id=order_id,
                details={
                    "rider_id": rider_id,
                    "previous_status": "Packed",
                    "new_status": "OutForDelivery"
                }
            )

            return True

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()


    def update_order_status(self, order_id: int, new_status: str) -> bool:
        allowed_transitions = {
            "OutForDelivery": "Delivered"
        }

        if not order_id or order_id <= 0:
            raise ValidationException("A valid order ID is required.")

        if not new_status:
            raise ValidationException("Order status cannot be empty.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT order_status
                FROM dbo.Orders
                WHERE order_id = ?
                """,
                order_id
            )

            row = cursor.fetchone()

            if row is None:
                raise RecordNotFoundException(
                    f"Order {order_id} was not found."
                )

            current_status = row[0]

            expected_status = allowed_transitions.get(current_status)

            if expected_status != new_status:
                raise InvalidOrderStateException(
                    f"Cannot change order status from "
                    f"{current_status} to {new_status}."
                )

            cursor.execute(
                """
                UPDATE dbo.Orders
                SET order_status = ?
                WHERE order_id = ?
                AND order_status = ?
                """,
                new_status,
                order_id,
                current_status
            )

            if cursor.rowcount != 1:
                raise InvalidOrderStateException(
                    "Order status could not be updated."
                )

            connection.commit()

            self._log_activity(
                operation="UPDATE_ORDER_STATUS",
                record_id=order_id,
                details={
                    "previous_status": current_status,
                    "new_status": new_status
                }
            )

            return True

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()

    # FR4 - ORDER CANCELLATION


    def cancel_order(self, order_id: int) -> bool:
        if not order_id or order_id <= 0:
            raise ValidationException("A valid order ID is required.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            # Step 1: Lock and retrieve the order.
            cursor.execute(
                """
                SELECT order_status
                FROM dbo.Orders WITH (UPDLOCK, ROWLOCK)
                WHERE order_id = ?
                """,
                order_id
            )

            order = cursor.fetchone()

            if order is None:
                raise RecordNotFoundException(
                    f"Order {order_id} was not found."
                )

            current_status = order[0]

            # Step 2: Validate whether cancellation is allowed.
            if current_status not in ("Placed", "Packed"):
                raise InvalidOrderStateException(
                    f"Cannot cancel an order with status "
                    f"{current_status}."
                )

            # Step 3: Retrieve the original stock allocations.
            cursor.execute(
                """
                SELECT oba.batch_id, oba.quantity_allocated
                FROM dbo.OrderBatchAllocation AS oba
                INNER JOIN dbo.OrderItem AS oi
                    ON oi.order_item_id = oba.order_item_id
                WHERE oi.order_id = ?
                """,
                order_id
            )

            allocations = cursor.fetchall()

            if not allocations:
                raise InvalidOrderStateException(
                    "No stock allocations were found for this order."
                )

            # Step 4: Restore each allocated quantity to its batch.
            for batch_id, allocated_quantity in allocations:
                cursor.execute(
                    """
                    UPDATE dbo.StockBatch
                    SET quantity_available =
                        quantity_available + ?
                    WHERE batch_id = ?
                    """,
                    allocated_quantity,
                    batch_id
                )

                if cursor.rowcount != 1:
                    raise RecordNotFoundException(
                        f"Stock batch {batch_id} was not found."
                    )

            # Step 5: Mark the order as cancelled.
            cursor.execute(
                """
                UPDATE dbo.Orders
                SET order_status = 'Cancelled'
                WHERE order_id = ?
                AND order_status = ?
                """,
                order_id,
                current_status
            )

            if cursor.rowcount != 1:
                raise InvalidOrderStateException(
                    "Order cancellation could not be completed."
                )

            # Step 6: Commit all changes together.
            connection.commit()

            self._log_activity(
                operation="CANCEL_ORDER",
                record_id=order_id,
                details={
                    "previous_status": current_status,
                    "new_status": "Cancelled",
                    "restored_batches": [
                        {
                            "batch_id": batch_id,
                            "quantity": quantity
                        }
                        for batch_id, quantity in allocations
                    ]
                }
            )

            return True

        except Exception:
            self._rollback(connection)
            raise

        finally:
            cursor.close()

    # FR5 - RESTOCKING SUGGESTIONS


    def get_restock_suggestions(self, store_id: int) -> list[dict]:
        if not store_id or store_id <= 0:
            raise ValidationException("A valid store ID is required.")

        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            # Step 1: Verify that the store exists.
            cursor.execute(
                """
                SELECT store_id
                FROM dbo.DarkStore
                WHERE store_id = ?
                AND is_active = 1
                """,
                store_id
            )

            if cursor.fetchone() is None:
                raise RecordNotFoundException(
                    f"Active store {store_id} was not found."
                )

            # Step 2: Find products whose usable stock is below
            # their configured reorder level.
            cursor.execute(
                """
                SELECT
                    p.product_id,
                    p.product_name,
                    p.sku,
                    p.reorder_level,
                    v.usable_stock,
                    (p.reorder_level - v.usable_stock)
                        AS suggested_reorder_quantity
                FROM dbo.Product AS p
                INNER JOIN dbo.vw_StoreProductInventory AS v
                    ON v.product_id = p.product_id
                WHERE v.store_id = ?
                AND p.is_active = 1
                AND v.usable_stock < p.reorder_level
                ORDER BY suggested_reorder_quantity DESC,
                        p.product_name ASC
                """,
                store_id
            )

            rows = cursor.fetchall()

            # Step 3: Convert database rows into dictionaries.
            suggestions = []

            for row in rows:
                suggestions.append({
                    "product_id": row[0],
                    "product_name": row[1],
                    "sku": row[2],
                    "reorder_level": row[3],
                    "usable_stock": row[4],
                    "suggested_reorder_quantity": row[5]
                })

            return suggestions

        finally:
            cursor.close()

    # REPORTS


    def get_low_stock_report(self) -> list[dict]:
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    ds.store_id,
                    ds.store_name,
                    p.product_id,
                    p.product_name,
                    p.reorder_level,
                    v.usable_stock,
                    (p.reorder_level - v.usable_stock)
                        AS shortage_quantity
                FROM dbo.vw_StoreProductInventory AS v
                INNER JOIN dbo.DarkStore AS ds
                    ON ds.store_id = v.store_id
                INNER JOIN dbo.Product AS p
                    ON p.product_id = v.product_id
                WHERE p.is_active = 1
                AND ds.is_active = 1
                AND v.usable_stock < p.reorder_level
                ORDER BY ds.store_name, shortage_quantity DESC
                """
            )

            rows = cursor.fetchall()

            return [
                {
                    "store_id": row[0],
                    "store_name": row[1],
                    "product_id": row[2],
                    "product_name": row[3],
                    "reorder_level": row[4],
                    "usable_stock": row[5],
                    "shortage_quantity": row[6]
                }
                for row in rows
            ]

        finally:
            cursor.close()



    def get_expired_stock_report(self) -> list[dict]:
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    ds.store_id,
                    ds.store_name,
                    p.product_id,
                    p.product_name,
                    v.expired_stock,
                    v.expired_stock_value
                FROM dbo.vw_StoreProductInventory AS v
                INNER JOIN dbo.DarkStore AS ds
                    ON ds.store_id = v.store_id
                INNER JOIN dbo.Product AS p
                    ON p.product_id = v.product_id
                WHERE v.expired_stock > 0
                ORDER BY ds.store_name, v.expired_stock_value DESC
                """
            )

            rows = cursor.fetchall()

            return [
                {
                    "store_id": row[0],
                    "store_name": row[1],
                    "product_id": row[2],
                    "product_name": row[3],
                    "expired_stock": row[4],
                    "expired_stock_value": row[5]
                }
                for row in rows
            ]

        finally:
            cursor.close()



    def get_best_selling_report(self) -> list[dict]:
        connection = self._get_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                """
                WITH ProductSales AS (
                    SELECT
                        ds.store_id,
                        ds.store_name,
                        p.product_id,
                        p.product_name,
                        SUM(oi.quantity) AS total_quantity_sold,
                        SUM(oi.line_total) AS total_sales_value
                    FROM dbo.Orders AS o
                    INNER JOIN dbo.OrderItem AS oi
                        ON oi.order_id = o.order_id
                    INNER JOIN dbo.Product AS p
                        ON p.product_id = oi.product_id
                    INNER JOIN dbo.DarkStore AS ds
                        ON ds.store_id = o.store_id
                    WHERE o.order_status = 'Delivered'
                    GROUP BY
                        ds.store_id,
                        ds.store_name,
                        p.product_id,
                        p.product_name
                ),
                RankedProducts AS (
                    SELECT *,
                        DENSE_RANK() OVER (
                            PARTITION BY store_id
                            ORDER BY total_quantity_sold DESC
                        ) AS sales_rank
                    FROM ProductSales
                )
                SELECT
                    store_id,
                    store_name,
                    product_id,
                    product_name,
                    total_quantity_sold,
                    total_sales_value,
                    sales_rank
                FROM RankedProducts
                ORDER BY store_name, sales_rank, product_name;
                """
            )

            rows = cursor.fetchall()

            return [
                {
                    "store_id": row[0],
                    "store_name": row[1],
                    "product_id": row[2],
                    "product_name": row[3],
                    "total_quantity_sold": row[4],
                    "total_sales_value": row[5],
                    "sales_rank": row[6]
                }
                for row in rows
            ]

        finally:
            cursor.close()


    