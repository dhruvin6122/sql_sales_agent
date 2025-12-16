import sqlite3
import datetime

# Inserting data explicitly for 2025-12-16 (Today in user metadata)
target_date = "2025-12-16"

conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

print(f"Adding order for {target_date}...")

cursor.execute("""
    INSERT INTO orders (customer_id, product_id, quantity, total_amount, order_date, payment_method)
    VALUES (?, ?, ?, ?, ?, ?)
""", (1, 101, 46, 1150000.0, target_date, "Credit Card"))

conn.commit()
print("✅ Data added successfully for 2025-12-16.")
conn.close()
