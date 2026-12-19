import sqlite3

conn = sqlite3.connect("deals.db")
cur = conn.cursor()

print("Всього книжок: ", cur.execute("SELECT COUNT(*) FROM products").fetchone()[0])
print("Середня ціна: ", cur.execute("SELECT ROUND(AVG(price), 2) FROM products").fetchone()[0])

print("Кількість книжок кожного рейтингу: ")
for row in cur.execute("SELECT rating, COUNT(*) FROM products WHERE source='books' GROUP BY rating ORDER BY rating"):
    print('    ', row)


conn.close()
