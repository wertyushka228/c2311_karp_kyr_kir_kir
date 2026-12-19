from db import connect, create_table, save_products
from scrapers import BookScraper

products = []
for scraper in [BookScraper(pages=5)]:
    found = scraper.fetch()
    print(f"[{scraper.name}] зібрано {len(found)}")
    products.extend(found)


conn = connect()
create_table(conn)
count = save_products(conn, products)
conn.close()
print(f"У базу записано: {count} товарів")