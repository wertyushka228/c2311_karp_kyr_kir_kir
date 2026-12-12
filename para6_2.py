raw_price = ["£47.82", "£54.23", "£33.34"]

def clean_price(text):
    return float(text.strip().replace("£", ""))

prices = [clean_price(p) for p in raw_price]
print("Сумма: ", round(sum(prices), 2))
print("Найдешевша: ", min(prices))
