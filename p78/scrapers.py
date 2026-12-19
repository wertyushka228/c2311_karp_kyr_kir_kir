import time
import requests
from bs4 import BeautifulSoup
from product import Product

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

def clean_price(text):
    return float(text.strip().replace("£", ""))

class BaseScraper:
    name = "base"

    def __init__(self, delay=0.5):
        self.delay = delay


    def get(self, url, **params):
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
        except requests.exceptions.RequestException as error:
            print(f"[{self.name}] помилка запиту: {error}")
        response.encoding = "utf-8"
        time.sleep(self.delay)
        return response


    def fetch(self):
        raise NotImplementedError("Кожен збирач має свій метод fetch()")


class BookScraper(BaseScraper):
    name = "book"
    PAGE_URL = "https://books.toscrape.com/catalogue/category/books_1/page-{}.html"

    def __init__(self, pages=5, delay=0.5):
        super().__init__(delay)
        self.pages = pages

    def fetch(self):
        products = []
        for page in range(1, self.pages + 1):
            response = self.get(self.PAGE_URL.format(page))
            if response is None:
                break
            soup = BeautifulSoup(response.text, "html.parser")
            for card in soup.select("article.product_pod"):
                price = float(card.select_one("p.price_color").get_text().strip().replace("£", ""))
                rating = RATINGS[card.select_one("p.star-rating")["class"][1]]
                products.append(Product(card.h3.a["title"],price,self.name, rating=rating, currency="£"))
        return products