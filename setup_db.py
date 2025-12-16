import sqlite3
from datetime import date, timedelta
import random

def setup_database():
    conn = sqlite3.connect("sales.db")
    cursor = conn.cursor()

    # 1. Clean Slate
    cursor.executescript("""
    DROP TABLE IF EXISTS customers;
    DROP TABLE IF EXISTS products;
    DROP TABLE IF EXISTS orders;

    CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        mobile TEXT,
        email TEXT,
        address TEXT,
        city TEXT,
        state TEXT
    );

    CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        product_name TEXT,
        price REAL
    );

    CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        total_amount REAL,
        order_date DATE,
        payment_method TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    );
    """)

    # 2. Insert Customers (Official-sounding names)
    customers = [
        (1, "Acme Corp Ltd", "9876543210", "procurement@acme.com", "Business Park, Sector 5", "Mumbai", "Maharashtra"),
        (2, "Global Tech Solutions", "9123456789", "admin@globaltech.com", "Tech Hub, Hinjewadi", "Pune", "Maharashtra"),
        (3, "Apex Industries", "9988776655", "orders@apexind.com", "Industrial Estate", "Delhi", "Delhi"),
        (4, "Zenith Logistics", "8877665544", "ops@zenith.com", "Cargo Complex", "Chennai", "Tamil Nadu"),
        (5, "Pioneer EduSystems", "7766554433", "info@pioneeredu.com", "Knowledge City", "Bangalore", "Karnataka"),
    ]
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?, ?, ?, ?)", customers)

    # 3. Insert Products (Business oriented)
    products = [
        (101, "Enterprise CRM License", 25000.0),
        (102, "Server Rack Unit 42U", 45000.0),
        (103, "Cloud Storage Plan (10TB)", 12000.0),
        (104, "Network Switch 24-Port", 8500.0),
        (105, "Industrial UPS 5kVA", 35000.0),
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?)", products)

    # 4. Insert Orders
    # We need specific dates:
    # - 14 Nov 2024
    # - Today
    # - Random past dates

    orders = []
    order_id_counter = 1000

    # > SALES FOR 14 NOV 2024
    date_14_nov = "2024-11-14"
    nov_14_sales = [
        (1, 101, 2, "Credit Card"), # Acme bought 2 CRM
        (2, 103, 1, "Net Banking"), # Global Tech bought Storage
        (3, 105, 1, "UPI"),         # Apex bought UPS
    ]
    for cust_id, prod_id, qty, pay_method in nov_14_sales:
        price = next(p[2] for p in products if p[0] == prod_id)
        total = price * qty
        orders.append((order_id_counter, cust_id, prod_id, qty, total, date_14_nov, pay_method))
        order_id_counter += 1

    # > SALES FOR TODAY
    today = date.today().strftime("%Y-%m-%d")
    today_sales = [
        (4, 102, 5, "Bank Transfer"), # Zenith bought 5 Server Racks (Big sale!)
        (5, 104, 10, "Cheque"),       # Pioneer bought 10 Switches
        (1, 103, 1, "Credit Card"),   # Acme bought Storage again
    ]
    for cust_id, prod_id, qty, pay_method in today_sales:
        price = next(p[2] for p in products if p[0] == prod_id)
        total = price * qty
        orders.append((order_id_counter, cust_id, prod_id, qty, total, today, pay_method))
        order_id_counter += 1

    # > SALES FOR OTHER RANDOM DATES
    # Just a couple to fill DB
    other_sales = [
        (2, 101, 1, "2024-11-01", "Credit Card"),
        (3, 102, 1, "2024-11-20", "Net Banking"),
    ]
    for cust_id, prod_id, qty, order_date, pay_method in other_sales:
        price = next(p[2] for p in products if p[0] == prod_id)
        total = price * qty
        orders.append((order_id_counter, cust_id, prod_id, qty, total, order_date, pay_method))
        order_id_counter += 1

    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)", orders)

    conn.commit()
    conn.close()
    print("✅ Database setup complete with robust mock data.")

if __name__ == "__main__":
    setup_database()
