import sqlite3


conn = sqlite3.connect("deals.db")
cursor = conn.cursor()


printcursor.execute("SELECT COUNT(*) FROM products WHERE rating = 5").fetchone()[0]



conn.close()