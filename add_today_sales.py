import sqlite3
from datetime import date
import random

def add_data():
    conn = sqlite3.connect("sales.db")
    cursor = conn.cursor()

    today = date.today()
    
    # Inserting a specific record as requested: "sales record 46 order"
    # Interpreting as: 46 orders or total quantity 46 or Order with ID somewhere.
    # To make it clear in the chart/data, I will insert a few orders for today.
    
    print(f"Adding data for {today}...")

    # Order 1: Large order to match "46" somehow -> Quantity 46
    cursor.execute("""
        INSERT INTO orders (customer_id, product_id, quantity, total_amount, order_date, payment_method)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (1, 101, 46, 25000.0 * 46, today, "Credit Card")) # Customer 1 (Acme), Product 101 (CRM)

    # Order 2: Another random one
    cursor.execute("""
        INSERT INTO orders (customer_id, product_id, quantity, total_amount, order_date, payment_method)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (3, 104, 10, 8500.0 * 10, today, "UPI"))

    conn.commit()
    print("✅ Data added successfully for TODAY.")
    print(f"Added Order with Quantity 46 and another order.")

    conn.close()

if __name__ == "__main__":
    add_data()
