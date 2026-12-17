# Quick-Commerce Dark Store Inventory and Fulfilment System

A console-based Python application for managing dark-store inventory,
customer orders, stock allocation, delivery fulfilment and reporting.

## 1. Technology Stack

- Python 3.13
- SQL Server 2025
- MongoDB 8.0
- pyodbc
- pymongo
- unittest

## 2. Features

### FR1 – Product and Inventory Management
- Add and update products.
- Manage dark stores.
- Add stock batches with expiry dates.
- View products and stores.

### FR2 – Order Management
- Place customer orders with multiple products.
- Apply valid coupons.
- Calculate order totals.
- Allocate stock using FEFO.

### FR3 – Order Fulfilment
- Pack orders.
- Assign riders.
- Track delivery status.

### FR4 – Order Cancellation
- Cancel eligible orders.
- Restore allocated stock to original batches.
- Use SQL transactions to maintain consistency.

### FR5 – Restock Suggestions
- Identify products below reorder levels.
- Calculate suggested replenishment quantities.

### Reports
- R1: Low-stock products per store.
- R2: Value of expired stock.
- R3: Best-selling products per store.

### MongoDB Activity Logging
- Record successful business operations.
- Search activities by record ID.
- Search activities by date range.
- Aggregate operation counts.

## 3. Architecture

The application follows a layered architecture:

- entity/: Domain entity classes.
- dao/: Service interface, service implementation and MongoDB logger.
- exception/: Custom exceptions.
- util/: Database connections and configuration reader.
- main/: Console application.
- database/: SQL schema, sample data and report scripts.
- tests/: Unit and integration tests.
- docs/: ER diagram and project documentation.

## 4. Setup Instructions

### Prerequisites
- Python 3.13
- SQL Server
- MongoDB
- ODBC Driver 18 for SQL Server

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure databases

1. Create the SQL Server database `QuickCommerceDB`.
2. Execute the SQL scripts in the database folder.
3. Copy `config.example.ini` to `config.ini`.
4. Update the SQL Server and MongoDB connection settings.
5. Ensure SQL Server and MongoDB services are running.

Never commit config.ini or real credentials.

## 5. Run the Application

From the project root:

```bash
python -m main.main_module
```

## 6. Run Unit Tests

```bash
python -m unittest discover -s tests -v
```

Run database integration tests separately:

```bash
python -m unittest tests.test_database_integration -v
```

## 7. Business Rules

- BR1: Stock is allocated from the batch with the earliest expiry first.
- BR2: Expired batches cannot be sold.
- BR3: Orders are rejected when stock is insufficient.
- BR4: Coupons must be within their validity dates and meet the minimum cart value.

## 8. Order Lifecycle

Placed → Packed → OutForDelivery → Delivered

Eligible orders can also be cancelled, with stock restoration.

## 9. Assumptions

- Delivery fee is configured as a fixed amount in the service implementation.
- Order cancellation is permitted before the order enters OutForDelivery.
- The application uses a console-based single-user workflow.
- MongoDB stores operational activity logs; SQL Server stores relational business data.

## 10. AI Assistance

AI assistance was used during development for learning, implementation guidance,
debugging and documentation. The developer reviewed and tested the application
and is responsible for understanding its implementation.
