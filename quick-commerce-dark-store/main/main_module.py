
from datetime import datetime, date, time, timedelta
from decimal import Decimal, InvalidOperation

from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from dao.mongo_activity_logger import MongoActivityLogger

from entity.product import Product
from entity.dark_store import DarkStore
from entity.stock_batch import StockBatch
from entity.customer import Customer
from entity.order_item import OrderItem
from entity.coupon import Coupon

from exception.custom_exceptions import QuickCommerceException


class MainModule:

    def __init__(self):
        self.service = QuickCommerceServiceImpl()
        self.activity_logger = MongoActivityLogger()

    # =========================================================
    # COMMON INPUT HELPERS
    # =========================================================

    @staticmethod
    def read_integer(prompt, minimum=None):
        while True:
            try:
                value = int(input(prompt).strip())

                if minimum is not None and value < minimum:
                    print(f"Please enter a number greater than or equal to {minimum}.")
                    continue

                return value

            except ValueError:
                print("Invalid input. Enter a whole number.")

    @staticmethod
    def read_decimal(prompt, minimum=None):
        while True:
            try:
                value = Decimal(input(prompt).strip())

                if not value.is_finite():
                    print("Enter a finite numeric value.")
                    continue

                if minimum is not None and value < minimum:
                    print(f"Value must be at least {minimum}.")
                    continue

                return value.quantize(Decimal("0.01"))

            except InvalidOperation:
                print("Invalid amount. Enter a valid decimal number.")

    @staticmethod
    def read_text(prompt):
        while True:
            value = input(prompt).strip()

            if value:
                return value

            print("This field cannot be empty.")

    @staticmethod
    def read_date(prompt):
        while True:
            try:
                return datetime.strptime(
                    input(prompt).strip(),
                    "%Y-%m-%d"
                ).date()

            except ValueError:
                print("Invalid date. Use YYYY-MM-DD format.")

    @staticmethod
    def confirm(prompt="Are you sure? (y/n): "):
        return input(prompt).strip().lower() in ("y", "yes")

    @staticmethod
    def display_rows(rows, title):
        print("\n" + "=" * 75)
        print(title.center(75))
        print("=" * 75)

        if not rows:
            print("No records found.")
            return

        for index, row in enumerate(rows, start=1):
            print(f"\nRecord {index}")
            for key, value in row.items():
                print(f"  {key.replace('_', ' ').title()}: {value}")

        print("=" * 75)

    # =========================================================
    # MAIN MENU
    # =========================================================

    def display_main_menu(self):
        print("\n" + "=" * 65)
        print("          QUICK COMMERCE INVENTORY & FULFILMENT")
        print("=" * 65)
        print("1. Product and Inventory Management (FR1)")
        print("2. Place Customer Order (FR2)")
        print("3. Order Packing and Delivery (FR3)")
        print("4. Cancel Order (FR4)")
        print("5. Restock Suggestions (FR5)")
        print("6. Reports (R1 - R3)")
        print("7. MongoDB Activity Logs")
        print("0. Exit")
        print("-" * 65)

    def main(self):
        print("\nWelcome to Quick Commerce!")

        while True:
            try:
                self.display_main_menu()
                choice = self.read_integer("Enter your choice: ", 0)

                if choice == 1:
                    self.product_inventory_menu()

                elif choice == 2:
                    self.place_order_menu()

                elif choice == 3:
                    self.delivery_menu()

                elif choice == 4:
                    self.cancel_order_menu()

                elif choice == 5:
                    self.restock_menu()

                elif choice == 6:
                    self.reports_menu()

                elif choice == 7:
                    self.activity_log_menu()

                elif choice == 0:
                    print("\nThank you for using Quick Commerce!")
                    break

                else:
                    print("Invalid choice. Select an option from 0 to 7.")

            except QuickCommerceException as error:
                print(f"\nOperation failed: {error}")

            except KeyboardInterrupt:
                print("\nApplication interrupted. Goodbye!")
                break

            except Exception as error:
                print(f"\nUnexpected error: {error}")

    # =========================================================
    # FR1 - PRODUCT AND INVENTORY MANAGEMENT
    # =========================================================

    def product_inventory_menu(self):

        while True:
            print("\n--- PRODUCT AND INVENTORY MANAGEMENT ---")
            print("1. Add Product")
            print("2. Update Product")
            print("3. View All Products")
            print("4. Add Dark Store")
            print("5. View All Stores")
            print("6. Add Stock Batch")
            print("0. Back to Main Menu")

            choice = self.read_integer("Enter choice: ", 0)

            try:
                if choice == 1:
                    self.add_product_menu()

                elif choice == 2:
                    self.update_product_menu()

                elif choice == 3:
                    products = self.service.get_products()

                    rows = [
                        {
                            "Product ID": p.product_id,
                            "Name": p.product_name,
                            "SKU": p.sku,
                            "Category": p.category,
                            "Price": p.unit_price,
                            "Reorder Level": p.reorder_level,
                            "Active": p.is_active
                        }
                        for p in products
                    ]

                    self.display_rows(rows, "PRODUCT LIST")

                elif choice == 4:
                    self.add_store_menu()

                elif choice == 5:
                    stores = self.service.get_stores()

                    rows = [
                        {
                            "Store ID": s.store_id,
                            "Store Name": s.store_name,
                            "Address": s.address,
                            "City": s.city,
                            "Pincode": s.pincode,
                            "Active": s.is_active
                        }
                        for s in stores
                    ]

                    self.display_rows(rows, "DARK STORE LIST")

                elif choice == 6:
                    self.add_stock_batch_menu()

                elif choice == 0:
                    break

                else:
                    print("Invalid choice.")

            except QuickCommerceException as error:
                print(f"Operation failed: {error}")

            except Exception as error:
                print(f"Error: {error}")

    def add_product_menu(self):
        print("\n--- ADD PRODUCT ---")

        product = Product(
            product_name=self.read_text("Product name: "),
            sku=self.read_text("SKU: "),
            category=self.read_text("Category: "),
            unit_price=self.read_decimal("Unit price: ", Decimal("0")),
            reorder_level=self.read_integer("Reorder level: ", 0),
            is_active=True
        )

        product_id = self.service.add_product(product)

        print(f"Product added successfully! Product ID: {product_id}")

    def update_product_menu(self):
        print("\n--- UPDATE PRODUCT ---")

        product_id = self.read_integer("Product ID: ", 1)

        product = Product(
            product_id=product_id,
            product_name=self.read_text("New product name: "),
            sku=self.read_text("New SKU: "),
            category=self.read_text("New category: "),
            unit_price=self.read_decimal("New unit price: ", Decimal("0")),
            reorder_level=self.read_integer("New reorder level: ", 0),
            is_active=True
        )

        if self.service.update_product(product):
            print("Product updated successfully.")
        else:
            print("Product could not be updated.")

    def add_store_menu(self):
        print("\n--- ADD DARK STORE ---")

        store = DarkStore(
            store_name=self.read_text("Store name: "),
            address=self.read_text("Address: "),
            city=self.read_text("City: "),
            pincode=self.read_text("Pincode: "),
            is_active=True
        )

        store_id = self.service.add_dark_store(store)

        print(f"Store added successfully! Store ID: {store_id}")

    def add_stock_batch_menu(self):
        print("\n--- ADD STOCK BATCH ---")

        product_id = self.read_integer("Product ID: ", 1)
        store_id = self.read_integer("Store ID: ", 1)
        batch_code = self.read_text("Batch code: ")

        quantity_received = self.read_integer(
            "Quantity received: ", 1
        )

        quantity_available = self.read_integer(
            "Quantity currently available: ", 0
        )

        unit_cost = self.read_decimal(
            "Unit cost: ", Decimal("0")
        )

        received_date = self.read_date(
            "Received date (YYYY-MM-DD): "
        )

        expiry_date = self.read_date(
            "Expiry date (YYYY-MM-DD): "
        )

        batch = StockBatch(
            product_id=product_id,
            store_id=store_id,
            batch_code=batch_code,
            quantity_received=quantity_received,
            quantity_available=quantity_available,
            unit_cost=unit_cost,
            received_date=received_date,
            expiry_date=expiry_date
        )

        batch_id = self.service.add_stock_batch(batch)

        print(f"Stock batch added successfully! Batch ID: {batch_id}")

    # =========================================================
    # FR2 - PLACE CUSTOMER ORDER
    # =========================================================

    def place_order_menu(self):
        print("\n--- PLACE CUSTOMER ORDER ---")

        customer_id = self.read_integer("Customer ID: ", 1)
        store_id = self.read_integer("Store ID: ", 1)

        cart_items = []

        while True:
            product_id = self.read_integer("Product ID: ", 1)
            quantity = self.read_integer("Quantity: ", 1)

            cart_items.append(
                OrderItem(
                    product_id=product_id,
                    quantity=quantity
                )
            )

            if not self.confirm("Add another product? (y/n): "):
                break

        coupon = None

        if self.confirm("Apply a coupon? (y/n): "):
            coupon_id = self.read_integer("Coupon ID: ", 1)
            coupon = Coupon(coupon_id=coupon_id)

        if not self.confirm("Confirm order placement? (y/n): "):
            print("Order placement cancelled.")
            return

        order = self.service.place_order(
            customer=Customer(customer_id=customer_id),
            store_id=store_id,
            cart_items=cart_items,
            coupon=coupon
        )

        print("\nORDER PLACED SUCCESSFULLY!")
        print("-" * 45)
        print("Order ID:", order.order_id)
        print("Order Status:", order.order_status)
        print("Subtotal:", order.subtotal)
        print("Discount:", order.discount_amount)
        print("Delivery Fee:", order.delivery_fee)
        print("Grand Total:", order.grand_total)

    # =========================================================
    # FR3 - PACKING, RIDER ASSIGNMENT AND DELIVERY
    # =========================================================

    def delivery_menu(self):

        while True:
            print("\n--- ORDER PACKING AND DELIVERY ---")
            print("1. Pack Order")
            print("2. Assign Rider")
            print("3. Mark Order as Delivered")
            print("0. Back")

            choice = self.read_integer("Enter choice: ", 0)

            try:
                if choice == 1:
                    order_id = self.read_integer("Order ID: ", 1)

                    if self.service.pack_order(order_id):
                        print("Order packed successfully.")

                elif choice == 2:
                    order_id = self.read_integer("Order ID: ", 1)
                    rider_id = self.read_integer("Rider ID: ", 1)

                    if self.service.assign_rider(order_id, rider_id):
                        print("Rider assigned successfully.")
                        print("Order is now OutForDelivery.")

                elif choice == 3:
                    order_id = self.read_integer("Order ID: ", 1)

                    if self.service.update_order_status(
                        order_id,
                        "Delivered"
                    ):
                        print("Order marked as Delivered.")

                elif choice == 0:
                    break

                else:
                    print("Invalid choice.")

            except QuickCommerceException as error:
                print(f"Operation failed: {error}")

            except Exception as error:
                print(f"Error: {error}")

    # =========================================================
    # FR4 - CANCEL ORDER
    # =========================================================

    def cancel_order_menu(self):
        print("\n--- CANCEL ORDER ---")

        order_id = self.read_integer("Enter Order ID: ", 1)

        if not self.confirm(
            f"Confirm cancellation of order {order_id}? (y/n): "
        ):
            print("Cancellation aborted.")
            return

        if self.service.cancel_order(order_id):
            print("Order cancelled successfully.")
            print("Allocated stock has been restored.")

    # =========================================================
    # FR5 - RESTOCK SUGGESTIONS
    # =========================================================

    def restock_menu(self):
        print("\n--- RESTOCK SUGGESTIONS ---")

        store_id = self.read_integer("Enter Store ID: ", 1)

        suggestions = self.service.get_restock_suggestions(store_id)

        rows = [
            {
                "Product ID": item["product_id"],
                "Product": item["product_name"],
                "SKU": item["sku"],
                "Reorder Level": item["reorder_level"],
                "Usable Stock": item["usable_stock"],
                "Suggested Quantity":
                    item["suggested_reorder_quantity"]
            }
            for item in suggestions
        ]

        self.display_rows(rows, "RESTOCK SUGGESTIONS")

    # =========================================================
    # REPORTS - R1, R2, R3
    # =========================================================

    def reports_menu(self):

        while True:
            print("\n--- REPORTS ---")
            print("1. Low Stock Products per Store (R1)")
            print("2. Value of Expired Stock (R2)")
            print("3. Best Selling Products per Store (R3)")
            print("0. Back")

            choice = self.read_integer("Enter choice: ", 0)

            try:
                if choice == 1:
                    rows = self.service.get_low_stock_report()
                    self.display_rows(rows, "LOW STOCK REPORT")

                elif choice == 2:
                    rows = self.service.get_expired_stock_report()
                    self.display_rows(rows, "EXPIRED STOCK REPORT")

                elif choice == 3:
                    rows = self.service.get_best_selling_report()
                    self.display_rows(rows, "BEST SELLING PRODUCTS")

                elif choice == 0:
                    break

                else:
                    print("Invalid choice.")

            except QuickCommerceException as error:
                print(f"Report failed: {error}")

            except Exception as error:
                print(f"Error: {error}")

    # =========================================================
    # MONGODB ACTIVITY LOGS
    # =========================================================

    def activity_log_menu(self):

        while True:
            print("\n--- MONGODB ACTIVITY LOGS ---")
            print("1. Search Activities by Record ID")
            print("2. Search Activities by Date Range")
            print("3. Count Operations by Type")
            print("0. Back")

            choice = self.read_integer("Enter choice: ", 0)

            try:
                if choice == 1:
                    record_id = self.read_integer("Record ID: ", 1)

                    activities = self.activity_logger.find_by_record_id(
                        record_id
                    )

                    self.display_rows(
                        activities,
                        "ACTIVITY HISTORY"
                    )

                elif choice == 2:
                    start_date = self.read_date(
                        "Start date (YYYY-MM-DD): "
                    )

                    end_date = self.read_date(
                        "End date (YYYY-MM-DD): "
                    )

                    if end_date < start_date:
                        print("End date cannot be before start date.")
                        continue

                    start_datetime = datetime.combine(
                        start_date,
                        time.min
                    )

                    # Exclusive upper bound includes the whole end date.
                    end_datetime = datetime.combine(
                        end_date + timedelta(days=1),
                        time.min
                    )

                    activities = self.activity_logger.find_by_date_range(
                        start_datetime,
                        end_datetime
                    )

                    self.display_rows(
                        activities,
                        "ACTIVITIES BY DATE RANGE"
                    )

                elif choice == 3:
                    counts = self.activity_logger.count_by_operation()

                    rows = [
                        {
                            "Operation": item["_id"],
                            "Total Operations": item["total_operations"]
                        }
                        for item in counts
                    ]

                    self.display_rows(
                        rows,
                        "OPERATION COUNTS"
                    )

                elif choice == 0:
                    break

                else:
                    print("Invalid choice.")

            except Exception as error:
                print(f"Activity log error: {error}")


# =============================================================
# APPLICATION ENTRY POINT
# =============================================================

if __name__ == "__main__":
    application = MainModule()
    application.main()
