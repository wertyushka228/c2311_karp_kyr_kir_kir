import requests

for site in ["https://books.toscrape.com/", "https://python.org/"]:
    response = requests.get(site + "/robots.txt")
    print(f"---{site}/robots.txt: код {response.status_code}")
    if response.status_code == 200:
        for line in response.text.splitlines()[:6]:
            print("   ", line)
        else:
            print("   правил немає: сайт створений для навчання")