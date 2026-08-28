import sqlite3
from datetime import datetime, timedelta
import random

conn = sqlite3.connect('company.db')
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_name TEXT,
    product_name TEXT,
    quantity INTEGER,
    price REAL,
    order_date TEXT,
    status TEXT
)
''')

cursor.execute('DELETE FROM orders')

customers = ['Ravi Kumar', 'Priya Sharma', 'Arjun Patel', 'Sneha Reddy', 'Karthik Iyer',
             'Divya Nair', 'Vishali S', 'Manoj Singh', 'Anitha Rao', 'Suresh Babu']
products = ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones',
            'Webcam', 'Chair', 'Desk', 'Printer', 'Speaker']
statuses = ['Delivered', 'Pending', 'Cancelled', 'Shipped']

random.seed(42)

today = datetime.now()
rows = []
for i in range(300):
    days_ago = random.randint(0, 180)
    order_date = (today - timedelta(days=days_ago)).strftime('%Y-%m-%d')
    customer = random.choice(customers)
    product = random.choice(products)
    quantity = random.randint(1, 5)
    price = round(random.uniform(500, 50000), 2)
    status = random.choice(statuses)
    rows.append((customer, product, quantity, price, order_date, status))

cursor.executemany('''
INSERT INTO orders (customer_name, product_name, quantity, price, order_date, status)
VALUES (?, ?, ?, ?, ?, ?)
''', rows)

conn.commit()
conn.close()

print("Database created successfully! 300 sample orders added to company.db")