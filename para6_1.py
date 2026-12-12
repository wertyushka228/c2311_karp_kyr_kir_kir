PAGE_URL = "https://books.toscrape.com/catalogue/category/books_1/page-{}.html"
for i in range(2, 51):
    print(PAGE_URL.format(i))