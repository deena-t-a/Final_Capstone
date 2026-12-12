
USE QuickCommerceDB;
GO

SET NOCOUNT ON;

BEGIN TRY
    BEGIN TRANSACTION;

    /* =====================================
       1. PRODUCT
       ===================================== */

    INSERT INTO dbo.Product
        (product_name, sku, category, unit_price, reorder_level)
    VALUES
        ('Milk 500ml', 'QC-MILK-001', 'Dairy', 30.00, 20),
        ('Whole Wheat Bread', 'QC-BREAD-001', 'Bakery', 40.00, 15),
        ('Farm Eggs Pack', 'QC-EGGS-001', 'Dairy', 70.00, 20),
        ('Basmati Rice 1kg', 'QC-RICE-001', 'Groceries', 120.00, 10),
        ('Fresh Apples 1kg', 'QC-APPLE-001', 'Fruits', 150.00, 12);


    /* =====================================
       2. DARK STORE
       ===================================== */

    INSERT INTO dbo.DarkStore
        (store_name, address, city, pincode)
    VALUES
        ('Adyar Dark Store', '12 LB Road, Adyar', 'Chennai', '600020'),
        ('Velachery Dark Store', '45 Main Road, Velachery', 'Chennai', '600042'),
        ('Anna Nagar Dark Store', '20 Second Avenue, Anna Nagar', 'Chennai', '600040'),
        ('T Nagar Dark Store', '15 North Usman Road, T Nagar', 'Chennai', '600017'),
        ('Tambaram Dark Store', '8 GST Road, Tambaram', 'Chennai', '600045');


    /* =====================================
       3. CUSTOMER
       ===================================== */

    INSERT INTO dbo.Customer
        (customer_name, email, phone, address)
    VALUES
        ('Ananya Sharma', 'ananya@example.com', '9876500001', 'Adyar, Chennai'),
        ('Rahul Kumar', 'rahul@example.com', '9876500002', 'Velachery, Chennai'),
        ('Priya Nair', 'priya@example.com', '9876500003', 'Anna Nagar, Chennai'),
        ('Arjun Raj', 'arjun@example.com', '9876500004', 'T Nagar, Chennai'),
        ('Meera Joseph', 'meera@example.com', '9876500005', 'Tambaram, Chennai');


    /* =====================================
       4. RIDER
       ===================================== */

    INSERT INTO dbo.Rider
        (rider_name, phone, vehicle_number)
    VALUES
        ('Karthik', '9876510001', 'TN01AB1234'),
        ('Suresh', '9876510002', 'TN02CD2345'),
        ('Vijay', '9876510003', 'TN03EF3456'),
        ('Dinesh', '9876510004', 'TN04GH4567'),
        ('Manoj', '9876510005', 'TN05IJ5678');


    /* =====================================
       5. COUPON
       ===================================== */

    INSERT INTO dbo.Coupon
        (coupon_code, discount_type, discount_value,
         minimum_cart_value, maximum_discount,
         valid_from, valid_until)
    VALUES
        ('WELCOME10', 'PERCENT', 10, 100, 50,
         DATEADD(DAY, -30, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 30, CAST(GETDATE() AS DATE))),

        ('SAVE50', 'FIXED', 50, 300, NULL,
         DATEADD(DAY, -10, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 20, CAST(GETDATE() AS DATE))),

        ('FRESH15', 'PERCENT', 15, 200, 75,
         DATEADD(DAY, -5, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 15, CAST(GETDATE() AS DATE))),

        ('BIGDEAL20', 'PERCENT', 20, 500, 150,
         DATEADD(DAY, -15, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 45, CAST(GETDATE() AS DATE))),

        ('OLDDEAL', 'FIXED', 30, 100, NULL,
         DATEADD(DAY, -60, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -30, CAST(GETDATE() AS DATE)));


    /* =====================================
       6. STOCK BATCH
       Three batches per product.

       First batch for each product:
       Expired batch.

       Second and third:
       Valid batches with different
       expiry dates.
       ===================================== */

    INSERT INTO dbo.StockBatch
        (product_id, store_id, batch_code,
         quantity_received, quantity_available,
         unit_cost, received_date, expiry_date)
    VALUES
        -- Milk
        (1, 1, 'MILK-EXP-001', 100, 10, 22.00,
         DATEADD(DAY, -40, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -2, CAST(GETDATE() AS DATE))),

        (1, 1, 'MILK-B-002', 100, 80, 22.00,
         DATEADD(DAY, -5, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 5, CAST(GETDATE() AS DATE))),

        (1, 2, 'MILK-B-003', 100, 90, 23.00,
         CAST(GETDATE() AS DATE),
         DATEADD(DAY, 12, CAST(GETDATE() AS DATE))),

        -- Bread
        (2, 1, 'BREAD-EXP-001', 100, 5, 28.00,
         DATEADD(DAY, -10, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -1, CAST(GETDATE() AS DATE))),

        (2, 1, 'BREAD-B-002', 100, 75, 28.00,
         DATEADD(DAY, -2, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 3, CAST(GETDATE() AS DATE))),

        (2, 2, 'BREAD-B-003', 100, 90, 29.00,
         CAST(GETDATE() AS DATE),
         DATEADD(DAY, 8, CAST(GETDATE() AS DATE))),

        -- Eggs
        (3, 1, 'EGGS-EXP-001', 100, 0, 55.00,
         DATEADD(DAY, -25, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -3, CAST(GETDATE() AS DATE))),

        (3, 1, 'EGGS-B-002', 100, 85, 55.00,
         DATEADD(DAY, -3, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 10, CAST(GETDATE() AS DATE))),

        (3, 2, 'EGGS-B-003', 100, 95, 56.00,
         CAST(GETDATE() AS DATE),
         DATEADD(DAY, 20, CAST(GETDATE() AS DATE))),

        -- Rice
        (4, 1, 'RICE-EXP-001', 100, 0, 90.00,
         DATEADD(DAY, -200, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -5, CAST(GETDATE() AS DATE))),

        (4, 1, 'RICE-B-002', 100, 90, 90.00,
         DATEADD(DAY, -10, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 180, CAST(GETDATE() AS DATE))),

        (4, 2, 'RICE-B-003', 100, 95, 92.00,
         CAST(GETDATE() AS DATE),
         DATEADD(DAY, 250, CAST(GETDATE() AS DATE))),

        -- Apples
        (5, 1, 'APPLE-EXP-001', 100, 0, 110.00,
         DATEADD(DAY, -15, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, -1, CAST(GETDATE() AS DATE))),

        (5, 1, 'APPLE-B-002', 100, 70, 110.00,
         DATEADD(DAY, -3, CAST(GETDATE() AS DATE)),
         DATEADD(DAY, 4, CAST(GETDATE() AS DATE))),

        (5, 2, 'APPLE-B-003', 100, 85, 112.00,
         CAST(GETDATE() AS DATE),
         DATEADD(DAY, 9, CAST(GETDATE() AS DATE)));



/* =====================================
   7. ORDERS
   ===================================== */

INSERT INTO dbo.Orders
    (customer_id, store_id, rider_id, coupon_id,
     order_date, order_status, subtotal,
     discount_amount, delivery_fee, grand_total)
VALUES
    (1, 1, 1, NULL, DATEADD(DAY,-12,GETDATE()), 'Delivered', 90, 0, 10, 100),
    (2, 1, 2, NULL, DATEADD(DAY,-11,GETDATE()), 'Delivered', 120, 0, 10, 130),
    (3, 2, 3, NULL, DATEADD(DAY,-10,GETDATE()), 'Delivered', 150, 0, 10, 160),
    (4, 2, 4, NULL, DATEADD(DAY,-9,GETDATE()), 'Delivered', 240, 0, 10, 250),
    (5, 1, 5, NULL, DATEADD(DAY,-8,GETDATE()), 'Delivered', 300, 0, 10, 310),

    (1, 2, 1, NULL, DATEADD(DAY,-7,GETDATE()), 'Delivered', 140, 0, 10, 150),
    (2, 1, 2, NULL, DATEADD(DAY,-6,GETDATE()), 'Delivered', 240, 0, 10, 250),
    (3, 2, 3, NULL, DATEADD(DAY,-5,GETDATE()), 'Delivered', 450, 0, 10, 460),
    (4, 1, 4, NULL, DATEADD(DAY,-4,GETDATE()), 'Delivered', 140, 0, 10, 150),
    (5, 2, 5, NULL, DATEADD(DAY,-3,GETDATE()), 'Delivered', 600, 0, 10, 610),

    (1, 1, NULL, NULL, GETDATE(), 'Placed', 90, 0, 10, 100),
    (2, 2, NULL, NULL, GETDATE(), 'Packed', 120, 0, 10, 130),
    (3, 1, 1, NULL, GETDATE(), 'OutForDelivery', 150, 0, 10, 160),
    (4, 2, NULL, NULL, GETDATE(), 'Cancelled', 240, 0, 10, 250),
    (5, 1, NULL, NULL, GETDATE(), 'Placed', 300, 0, 10, 310);


/* =====================================
   8. ORDER ITEMS
   ===================================== */

INSERT INTO dbo.OrderItem
    (order_id, product_id, quantity, unit_price, line_total)
VALUES
    (1, 1, 3, 30, 90),
    (2, 4, 1, 120, 120),
    (3, 5, 1, 150, 150),
    (4, 4, 2, 120, 240),
    (5, 5, 2, 150, 300),

    (6, 3, 2, 70, 140),
    (7, 4, 2, 120, 240),
    (8, 5, 3, 150, 450),
    (9, 3, 2, 70, 140),
    (10, 4, 5, 120, 600),

    (11, 1, 3, 30, 90),
    (12, 4, 1, 120, 120),
    (13, 5, 1, 150, 150),
    (14, 4, 2, 120, 240),
    (15, 5, 2, 150, 300);


/* =====================================
   9. ORDER BATCH ALLOCATIONS
   ===================================== */

INSERT INTO dbo.OrderBatchAllocation
    (order_item_id, batch_id, quantity_allocated)
VALUES
    (1, 2, 3),
    (2, 11, 1),
    (3, 15, 1),
    (4, 12, 2),
    (5, 14, 2),

    (6, 9, 2),
    (7, 11, 2),
    (8, 15, 3),
    (9, 8, 2),
    (10, 12, 5),

    (11, 2, 3),
    (12, 12, 1),
    (13, 14, 1),
    (14, 12, 2),
    (15, 14, 2);


    COMMIT TRANSACTION;

    PRINT 'Sample data inserted successfully!';

END TRY
BEGIN CATCH

    IF @@TRANCOUNT > 0
        ROLLBACK TRANSACTION;

    THROW;

END CATCH;
GO

