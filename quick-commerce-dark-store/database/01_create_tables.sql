CREATE DATABASE QuickCommerceDB;
GO

USE QuickCommerceDB;
GO

/* =====================================================
   TABLE 1: PRODUCT
   Stores the product catalogue.
   ===================================================== */

CREATE TABLE dbo.Product (
	product_id INT IDENTITY(1,1) PRIMARY KEY,
	product_name VARCHAR(100) NOT NULL,
	sku VARCHAR(50) UNIQUE NOT NULL,
	category VARCHAR(50) NOT NULL,
	unit_price DECIMAL(10, 2) NOT NULL,
	reorder_level INT NOT NULL DEFAULT 10,
	is_active BIT NOT NULL DEFAULT 1,

	CONSTRAINT CK_Product_price CHECK (unit_price >= 0),
	CONSTRAINT CK_Product_Reorder CHECK (reorder_level >= 0)
);
GO

/* =====================================================
   TABLE 2: DARK STORE
   Stores dark store information.
   ===================================================== */

CREATE TABLE dbo.DarkStore (
	store_id INT IDENTITY(1,1) PRIMARY KEY,
	store_name VARCHAR(100) NOT NULL,
	address VARCHAR(225) NOT NULL,
	city VARCHAR(50) NOT NULL,
	pincode VARCHAR(10) NOT NULL,
	is_active BIT NOT NULL DEFAULT 1
);
GO

/* =====================================================
   TABLE 3: CUSTOMER
   Stores customer information.
   ===================================================== */

CREATE TABLE dbo.Customer (
	customer_id INT IDENTITY(1,1) PRIMARY KEY,
	customer_name VARCHAR(100) NOT NULL,
	email VARCHAR(150) UNIQUE,
	phone VARCHAR(15) NOT NULL UNIQUE,
	address VARCHAR(255) NOT NULL
);
GO

/* =====================================================
   TABLE 4: RIDER
   Stores delivery personnel information.
   ===================================================== */

CREATE TABLE dbo.Rider (
    rider_id INT IDENTITY(1,1) PRIMARY KEY,
    rider_name VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL UNIQUE,
    vehicle_number VARCHAR(20) UNIQUE,
    is_available BIT NOT NULL DEFAULT 1
);
GO

/* =====================================================
   TABLE 5: COUPON
   Stores discount coupon information.
   ===================================================== */

CREATE TABLE dbo.Coupon (
	coupon_id INT IDENTITY(1,1) PRIMARY KEY,
	coupon_code VARCHAR(30) NOT NULL UNIQUE,
    discount_type VARCHAR(10) NOT NULL,
    discount_value DECIMAL(10,2) NOT NULL,
    minimum_cart_value DECIMAL(10,2) NOT NULL DEFAULT 0,
    maximum_discount DECIMAL(10,2) NULL,
    valid_from DATE NOT NULL,
    valid_until DATE NOT NULL,
    is_active BIT NOT NULL DEFAULT 1,

	CONSTRAINT CK_Coupon_Type CHECK (discount_type IN ('PERCENT', 'FIXED')),

	CONSTRAINT CK_Coupon_Discount
		CHECK(
			discount_value > 0
			AND (
				(discount_type = 'PERCENT' AND discount_value <= 100)
				OR discount_type = 'FIXED'
			)
		),

	CONSTRAINT CK_Coupon_Minimum CHECK (minimum_cart_value >= 0),
	CONSTRAINT CK_Coupon_Maximum CHECK (maximum_discount IS NULL OR maximum_discount > 0),
	CONSTRAINT CK_Coupon_Dates CHECK (valid_until >= valid_from)
);
GO

/* =====================================================
   TABLE 6: STOCK BATCH
   Tracks product quantities and expiry dates
   separately for each dark store.
   ===================================================== */

CREATE TABLE dbo.StockBatch (
    batch_id INT IDENTITY(1,1) PRIMARY KEY,
    product_id INT NOT NULL,
    store_id INT NOT NULL,
    batch_code VARCHAR(50) NOT NULL,
    quantity_received INT NOT NULL,
    quantity_available INT NOT NULL,
    unit_cost DECIMAL(10,2) NOT NULL,
    received_date DATE NOT NULL,
    expiry_date DATE NOT NULL,

	CONSTRAINT FK_StockBatch_Product
		FOREIGN KEY (product_id)
		REFERENCES dbo.Product(product_id),

    CONSTRAINT UQ_StockBatch_Store_Batch
        UNIQUE (store_id, batch_code),

	CONSTRAINT CK_StockBatch_Received
		CHECK (quantity_received > 0),

    CONSTRAINT CK_StockBatch_Available
        CHECK (
            quantity_available >= 0
            AND quantity_available <= quantity_received
        ),

    CONSTRAINT CK_StockBatch_Cost
        CHECK (unit_cost >= 0),

    CONSTRAINT CK_StockBatch_Dates
        CHECK (expiry_date >= received_date)
);
GO

/* =====================================================
   TABLE 7: ORDERS
   Stores order header information.
   ===================================================== */

CREATE TABLE dbo.Orders (
    order_id INT IDENTITY(1,1) PRIMARY KEY,
    customer_id INT NOT NULL,
    store_id INT NOT NULL,
    rider_id INT NULL,
    coupon_id INT NULL,
    order_date DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    order_status VARCHAR(25) NOT NULL DEFAULT 'Placed',
    subtotal DECIMAL(12,2) NOT NULL,
    discount_amount DECIMAL(12,2) NOT NULL DEFAULT 0,
    delivery_fee DECIMAL(10,2) NOT NULL DEFAULT 0,
    grand_total DECIMAL(12,2) NOT NULL,

    CONSTRAINT FK_Orders_Customer
        FOREIGN KEY (customer_id)
        REFERENCES dbo.Customer(customer_id),

    CONSTRAINT FK_Orders_Store
        FOREIGN KEY (store_id)
        REFERENCES dbo.DarkStore(store_id),

    CONSTRAINT FK_Orders_Rider
        FOREIGN KEY (rider_id)
        REFERENCES dbo.Rider(rider_id),

    CONSTRAINT FK_Orders_Coupon
        FOREIGN KEY (coupon_id)
        REFERENCES dbo.Coupon(coupon_id),

    CONSTRAINT CK_Orders_Status
        CHECK (
            order_status IN (
                'Placed',
                'Packed',
                'OutForDelivery',
                'Delivered',
                'Cancelled'
            )
        ),

    CONSTRAINT CK_Orders_Subtotal
        CHECK (subtotal >= 0),

    CONSTRAINT CK_Orders_Discount
        CHECK (discount_amount >= 0),

    CONSTRAINT CK_Orders_Delivery
        CHECK (delivery_fee >= 0),

    CONSTRAINT CK_Orders_Total
        CHECK (grand_total >= 0)
);
GO

/* =====================================================
   TABLE 8: ORDER ITEM
   Junction table connecting Orders and Products.
   ===================================================== */

CREATE TABLE dbo.OrderItem (
    order_item_id INT IDENTITY(1,1) PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,

    CONSTRAINT FK_OrderItem_Order
        FOREIGN KEY (order_id)
        REFERENCES dbo.Orders(order_id),

    CONSTRAINT FK_OrderItem_Product
        FOREIGN KEY (product_id)
        REFERENCES dbo.Product(product_id),

    CONSTRAINT UQ_OrderItem_Order_Product
        UNIQUE (order_id, product_id),

    CONSTRAINT CK_OrderItem_Quantity
        CHECK (quantity > 0),

    CONSTRAINT CK_OrderItem_Price
        CHECK (unit_price >= 0 AND line_total >= 0),

    CONSTRAINT CK_OrderItem_LineTotal
        CHECK (line_total = quantity * unit_price)
);
GO

/* =====================================================
   ADDITIONAL TABLE: ORDER BATCH ALLOCATION
   Records which stock batches fulfilled each item.
   ===================================================== */

CREATE TABLE dbo.OrderBatchAllocation (
    allocation_id INT IDENTITY(1,1) PRIMARY KEY,
    order_item_id INT NOT NULL,
    batch_id INT NOT NULL,
    quantity_allocated INT NOT NULL,
    allocated_at DATETIME2 NOT NULL DEFAULT SYSDATETIME(),

    CONSTRAINT FK_Allocation_OrderItem
        FOREIGN KEY (order_item_id)
        REFERENCES dbo.OrderItem(order_item_id),

    CONSTRAINT FK_Allocation_StockBatch
        FOREIGN KEY (batch_id)
        REFERENCES dbo.StockBatch(batch_id),

    CONSTRAINT UQ_Allocation_Item_Batch
        UNIQUE (order_item_id, batch_id),

    CONSTRAINT CK_Allocation_Quantity
        CHECK (quantity_allocated > 0)
);
GO

/* =====================================================
   INDEXES FOR COMMON LOOKUPS
   ===================================================== */

CREATE INDEX IX_StockBatch_Product_Store_Expiry
ON dbo.StockBatch(product_id, store_id, expiry_date)
INCLUDE (quantity_available, unit_cost);
GO

CREATE INDEX IX_Orders_Customer
ON dbo.Orders(customer_id, order_date);
GO

CREATE INDEX IX_Orders_Store_Status
ON dbo.Orders(store_id, order_status);
GO

CREATE INDEX IX_OrderItem_Product
ON dbo.OrderItem(product_id);
GO

CREATE INDEX IX_Allocation_Batch
ON dbo.OrderBatchAllocation(batch_id);
GO


PRINT 'QuickCommerceDB schema created successfully!';
GO
