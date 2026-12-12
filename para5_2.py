import requests

URL = "https://books.toscrape.com/"

response = requests.get(URL)
print("Адреса: ", response.url)
print("Код відповіді: ", response.status_code)
print("Розмір сторінки: ", len(response.text), "символів")
print("Початок HTML: ")
print(response.text[:120])