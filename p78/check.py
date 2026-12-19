import sqlite3

conn = sqlite3.connect('deals.db')
cursor = conn.cursor()

cursor.execute("SELECT * FROM products")

rows = cursor.fetchall()
print(len(rows))

for row in rows:
    print(row)

conn.close()