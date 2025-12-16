import sqlite3
import random
from datetime import date, timedelta

# ------------------------
# DB CONNECTION
# ------------------------
conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

# ------------------------
# CLEAN OLD DATA (OPTIONAL BUT RECOMMENDED)
# ------------------------
cursor.execute("DELETE FROM orders")
cursor.execute("DELETE FROM customers")
cursor.execute("DELETE FROM products")

# ------------------------
# INSERT 30 UNIQUE CUSTOMERS
# ------------------------
customers = [
    ("Amit Shah", "9876543210", "amit@gmail.com", "Satellite", "Ahmedabad", "Gujarat"),
    ("Neha Patel", "9823456789", "neha@gmail.com", "Maninagar", "Ahmedabad", "Gujarat"),
    ("Ravi Kumar", "9898989898", "ravi@gmail.com", "Indiranagar", "Bangalore", "Karnataka"),
    ("Pooja Sharma", "9811111111", "pooja@gmail.com", "Sector 18", "Noida", "UP"),
    ("Rahul Verma", "9797979797", "rahul@gmail.com", "Rajouri Garden", "Delhi", "Delhi"),
    ("Anjali Mehta", "9666666666", "anjali@gmail.com", "Alkapuri", "Vadodara", "Gujarat"),
    ("Suresh Reddy", "9555555555", "suresh@gmail.com", "Banjara Hills", "Hyderabad", "Telangana"),
    ("Kiran Joshi", "9444444444", "kiran@gmail.com", "Kothrud", "Pune", "Maharashtra"),
    ("Vikas Singh", "9333333333", "vikas@gmail.com", "Gomti Nagar", "Lucknow", "UP"),
    ("Mehul Jain", "9222222222", "mehul@gmail.com", "Palasia", "Indore", "MP"),
    ("Arjun Malhotra", "9111111111", "arjun@gmail.com", "Defence Colony", "Delhi", "Delhi"),
    ("Sneha Iyer", "9223334444", "sneha@gmail.com", "Adyar", "Chennai", "Tamil Nadu"),
    ("Rohit Kulkarni", "9334445555", "rohit@gmail.com", "Shivaji Nagar", "Pune", "Maharashtra"),
    ("Nikita Desai", "9445556666", "nikita@gmail.com", "Navrangpura", "Ahmedabad", "Gujarat"),
    ("Sanjay Gupta", "9556667777", "sanjay@gmail.com", "Civil Lines", "Jaipur", "Rajasthan"),
    ("Ayesha Khan", "9667778888", "ayesha@gmail.com", "Malad West", "Mumbai", "Maharashtra"),
    ("Manish Yadav", "9778889999", "manish@gmail.com", "Sector 62", "Gurgaon", "Haryana"),
    ("Ritu Agarwal", "9889990000", "ritu@gmail.com", "Model Town", "Ludhiana", "Punjab"),
    ("Deepak Chauhan", "9001112222", "deepak@gmail.com", "Raj Nagar", "Ghaziabad", "UP"),
    ("Komal Shah", "9112223333", "komal@gmail.com", "Ellis Bridge", "Ahmedabad", "Gujarat"),
    ("Harsh Vora", "9223334445", "harsh@gmail.com", "Vesu", "Surat", "Gujarat"),
    ("Priya Nair", "9334445556", "priya@gmail.com", "Kakkanad", "Kochi", "Kerala"),
    ("Akash Mishra", "9445556667", "akash@gmail.com", "Ashok Nagar", "Bhopal", "MP"),
    ("Ramesh Patil", "9556667778", "ramesh@gmail.com", "Satara Road", "Kolhapur", "Maharashtra"),
    ("Isha Arora", "9667778889", "isha@gmail.com", "Sector 15", "Faridabad", "Haryana"),
    ("Nitin Soni", "9778889991", "nitin@gmail.com", "C Scheme", "Jaipur", "Rajasthan"),
    ("Shalini Kapoor", "9889990002", "shalini@gmail.com", "Pitampura", "Delhi", "Delhi"),
    ("Yash Thakkar", "9001112223", "yash@gmail.com", "Bodakdev", "Ahmedabad", "Gujarat"),
    ("Mohit Bansal", "9112223334", "mohit@gmail.com", "Sector 50", "Noida", "UP"),
    ("Tanvi Kulkarni", "9223334446", "tanvi@gmail.com", "Aundh", "Pune", "Maharashtra"),
]

cursor.executemany("""
INSERT INTO customers (name, mobile, email, address, city, state)
VALUES (?, ?, ?, ?, ?, ?)
""", customers)

print("✅ Inserted 30 unique customers")

# ------------------------
# INSERT 20 PRODUCTS (WIDE RANGE)
# ------------------------
products = [
    ("Laptop", 60000),
    ("Mobile Phone", 25000),
    ("Tablet", 18000),
    ("Smart Watch", 8000),
    ("Headphones", 3000),
    ("Bluetooth Speaker", 4500),
    ("Keyboard", 1500),
    ("Mouse", 800),
    ("Monitor", 12000),
    ("Printer", 9000),
    ("Power Bank", 2000),
    ("Router", 3500),
    ("External HDD", 7000),
    ("SSD", 9500),
    ("Webcam", 2500),
    ("Microphone", 4000),
    ("UPS", 6500),
    ("Projector", 28000),
    ("Graphics Card", 45000),
    ("Gaming Chair", 22000),
]

cursor.executemany("""
INSERT INTO products (product_name, price)
VALUES (?, ?)
""", products)

print("✅ Inserted 20 products")

# ------------------------
# INSERT 40 ORDERS
# ------------------------
payment_methods = ["UPI", "Credit Card", "Debit Card", "Cash", "Net Banking"]

cursor.execute("SELECT customer_id FROM customers")
customer_ids = [row[0] for row in cursor.fetchall()]

cursor.execute("SELECT product_id, price FROM products")
products_data = cursor.fetchall()

orders = []
start_date = date.today() - timedelta(days=30)

for _ in range(40):
    customer_id = random.choice(customer_ids)
    product_id, price = random.choice(products_data)
    quantity = random.randint(1, 4)
    total_amount = quantity * price
    order_date = start_date + timedelta(days=random.randint(0, 30))
    payment_method = random.choice(payment_methods)

    orders.append((
        customer_id,
        product_id,
        quantity,
        total_amount,
        order_date.isoformat(),
        payment_method
    ))

cursor.executemany("""
INSERT INTO orders (
    customer_id,
    product_id,
    quantity,
    total_amount,
    order_date,
    payment_method
)
VALUES (?, ?, ?, ?, ?, ?)
""", orders)

print("✅ Inserted 40 orders")

# ------------------------
# COMMIT & CLOSE
# ------------------------
conn.commit()
conn.close()

print("🎉 SALES DATABASE SEEDED SUCCESSFULLY")
