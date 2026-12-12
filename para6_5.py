import time
import requests
from bs4 import BeautifulSoup
from requests.utils import resolve_proxies

from para6_4 import Product

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}



class BaseScraper:
    name = "base"

    def __init__(self, delay=0.5):
        self.delay = delay


    def get_page(self, url, **params):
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
        for page in range(self.pages):
            response = self.PAGE_URL.format(page)
            if response is None:
                break
            soup = BeautifulSoup(response.text, "html.parser")
            for card in soup.select("article.product_pod"):
                Product.append({
                    "title": card.select("h3.title"),
                    "price": (card.select_one("p.price_color").get_text()),
                    "rating": RATINGS[card.select_one("p.star-rating")["class"][1]]
                })
        return products