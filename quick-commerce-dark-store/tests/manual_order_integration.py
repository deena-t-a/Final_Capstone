from dao.quick_commerce_service_impl import QuickCommerceServiceImpl
from util.sql_server_connection import SQLServerConnection
from util.mongo_connection import MongoConnection
from entity.customer import Customer
from entity.order_item import OrderItem


def main():
    connection = SQLServerConnection.get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT TOP 1
                c.customer_id,
                s.store_id,
                p.product_id
            FROM dbo.Customer c
            CROSS JOIN dbo.DarkStore s
            CROSS JOIN dbo.Product p
            WHERE s.is_active = 1
              AND p.is_active = 1
              AND EXISTS (
                  SELECT 1
                  FROM dbo.StockBatch b
                  WHERE b.product_id = p.product_id
                    AND b.store_id = s.store_id
                    AND b.quantity_available >= 2
                    AND b.expiry_date >= CAST(GETDATE() AS DATE)
              )
            ORDER BY c.customer_id, s.store_id, p.product_id
        """)

        selected = cursor.fetchone()

        if selected is None:
            print("No suitable test data found.")
            return

        customer_id, store_id, product_id = selected

        cursor.execute("""
            SELECT SUM(quantity_available)
            FROM dbo.StockBatch
            WHERE product_id = ?
              AND store_id = ?
              AND expiry_date >= CAST(GETDATE() AS DATE)
        """, product_id, store_id)

        stock_before = cursor.fetchone()[0]

        # Release the cursor before using the service connection.
        cursor.close()

        service = QuickCommerceServiceImpl()

        order = service.place_order(
            customer=Customer(customer_id=customer_id),
            store_id=store_id,
            cart_items=[
                OrderItem(product_id=product_id, quantity=2)
            ],
            coupon=None
        )

        print("\nORDER CREATED SUCCESSFULLY")
        print("Order ID:", order.order_id)
        print("Customer ID:", customer_id)
        print("Store ID:", store_id)
        print("Product ID:", product_id)
        print("Order status:", order.order_status)
        print("Subtotal:", order.subtotal)
        print("Delivery fee:", order.delivery_fee)
        print("Grand total:", order.grand_total)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT SUM(quantity_available)
            FROM dbo.StockBatch
            WHERE product_id = ?
              AND store_id = ?
              AND expiry_date >= CAST(GETDATE() AS DATE)
        """, product_id, store_id)

        stock_after = cursor.fetchone()[0]

        print("\nSTOCK VERIFICATION")
        print("Stock before:", stock_before)
        print("Stock after:", stock_after)
        print("Quantity deducted:", stock_before - stock_after)

        database = MongoConnection.get_database()

        activity = database["activity_log"].find_one({
            "operation": "PLACE_ORDER",
            "record_id": str(order.order_id)
        })

        print("\nMONGODB ACTIVITY VERIFICATION")
        if activity:
            print("Activity recorded successfully!")
            print("Operation:", activity["operation"])
            print("Record ID:", activity["record_id"])
            print("Actor:", activity["actor"])
        else:
            print("WARNING: Activity record not found.")

    finally:
        cursor.close()
        SQLServerConnection.close_connection()


if __name__ == "__main__":
    main()
