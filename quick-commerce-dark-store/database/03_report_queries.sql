USE QuickCommerceDB;
GO

/* =====================================================
   VIEW: STORE PRODUCT INVENTORY

   Calculates inventory quantities and expired stock
   value for every product-store combination.
   ===================================================== */

   CREATE OR ALTER VIEW dbo.vw_StoreProductInventory
   AS
   SELECT 
	ds.store_id,
	ds.store_name,
	p.product_id,
	p.product_name,
	p.reorder_level,

	COALESCE(SUM(sb.quantity_available), 0) 
		AS total_available_stock,

	COALESCE(SUM(
		CASE
			WHEN sb.expiry_date >= CAST(GETDATE() AS DATE)
			THEN sb.quantity_available
			ELSE 0
		END
	), 0) AS usable_stock,

	COALESCE(SUM(
		CASE
			WHEN sb.expiry_date < CAST(GETDATE() AS DATE)
			THEN sb.quantity_available
			ELSE 0
		END
	), 0) AS expired_stock,

	COALESCE(SUM(
        CASE
            WHEN sb.expiry_date < CAST(GETDATE() AS DATE)
            THEN sb.quantity_available * sb.unit_cost
            ELSE 0
        END
    ), 0) AS expired_stock_value

FROM dbo.DarkStore ds
CROSS JOIN dbo.Product p

LEFT JOIN dbo.StockBatch sb
	ON sb.store_id = ds.store_id
	AND sb.product_id = p.product_id

GROUP BY
	ds.store_id,
	ds.store_name,
	p.product_id,
	p.product_name,
	p.reorder_level;
GO

/* =====================================================
   R1: LOW-STOCK PRODUCTS PER STORE
   ===================================================== */

SELECT
    store_id,
    store_name,
    product_id,
    product_name,
    usable_stock,
    reorder_level,
    reorder_level - usable_stock AS shortage_quantity

FROM dbo.vw_StoreProductInventory

WHERE usable_stock < reorder_level

ORDER BY
    store_name,
    shortage_quantity DESC;
GO

/* =====================================================
   R2: VALUE OF EXPIRED STOCK
   ===================================================== */

SELECT
    store_id,
    store_name,
    product_id,
    product_name,
    expired_stock,
    expired_stock_value

FROM dbo.vw_StoreProductInventory

WHERE expired_stock > 0

ORDER BY
    expired_stock_value DESC;
GO

/* =====================================================
   R3: BEST-SELLING PRODUCTS PER STORE

   Only delivered orders are considered.
   ===================================================== */

WITH ProductSales AS
(
    SELECT
        o.store_id,
        ds.store_name,
        p.product_id,
        p.product_name,

        SUM(oi.quantity) AS total_units_sold,

        SUM(oi.line_total) AS total_sales_value

    FROM dbo.Orders o

    INNER JOIN dbo.DarkStore ds
        ON o.store_id = ds.store_id

    INNER JOIN dbo.OrderItem oi
        ON o.order_id = oi.order_id

    INNER JOIN dbo.Product p
        ON oi.product_id = p.product_id

    WHERE o.order_status = 'Delivered'

    GROUP BY
        o.store_id,
        ds.store_name,
        p.product_id,
        p.product_name
),

RankedProducts AS
(
    SELECT
        *,
        DENSE_RANK() OVER
        (
            PARTITION BY store_id
            ORDER BY total_units_sold DESC
        ) AS sales_rank

    FROM ProductSales
)

SELECT
    store_id,
    store_name,
    product_id,
    product_name,
    total_units_sold,
    total_sales_value,
    sales_rank

FROM RankedProducts

ORDER BY
    store_id,
    sales_rank,
    product_name;
GO

SELECT *
FROM dbo.vw_StoreProductInventory
ORDER BY store_name, product_name;

SELECT *
FROM dbo.vw_StoreProductInventory
WHERE usable_stock < reorder_level;

SELECT *
FROM dbo.vw_StoreProductInventory
WHERE usable_stock < reorder_level;

SELECT
    SUM(expired_stock_value) AS TotalExpiredInventoryValue
FROM dbo.vw_StoreProductInventory;