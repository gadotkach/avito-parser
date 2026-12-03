import re
import requests
from bs4 import BeautifulSoup
import time
import hashlib

class MidilParser:
    def __init__(self):
        self.base_url = "https://midiltd.ru"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def parse_product_page(self, url):
        """Парсит одну карточку товара"""
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'lxml')

            name_meta = soup.find("meta", attrs={"itemprop": "name"})
            name = name_meta["content"] if name_meta else "Без названия"

            desc_meta = soup.find("meta", attrs={"itemprop": "description"})
            description = desc_meta["content"] if desc_meta else ""

            cat_meta = soup.find("meta", attrs={"itemprop": "category"})
            category = cat_meta["content"] if cat_meta else "Стройматериалы"

            price_tag = soup.find(class_="price") or soup.find(class_="product-price") or soup.find(class_="basket-price")
            price = 0
            if price_tag:
                price_str = "".join(filter(str.isdigit, price_tag.text))
                price = int(price_str) if price_str else 0

            images = []
            gallery = soup.find(class_="detail-gallery")
            if gallery:
                for img in gallery.find_all("img"):
                    src = img.get("src")
                    if src:
                        if src.startswith("/"):
                            src = self.base_url + src
                        images.append(src)
            
            if not images:
                og_img = soup.find("meta", property="og:image")
                if og_img:
                    images.append(og_img["content"])

            product_id = hashlib.md5(url.encode()).hexdigest()[:10]

            return {
                "id": product_id,
                "url": url,
                "name": name,
                "description": description,
                "category": category,
                "price": price,
                "images": images
            }
        except Exception as e:
            print(f"Ошибка при парсинге {url}: {e}")
            return None

    def parse_catalog_page(self, catalog_url):
        """Парсит страницу категории и находит ссылки на товары"""
        products = []
        try:
            response = requests.get(catalog_url, headers=self.headers, timeout=10)
            soup = BeautifulSoup(response.text, 'lxml')
            
            links = soup.select('a[href*="/catalog/"]')
            unique_urls = set()
            
            for link in links:
                href = link.get("href")
                # Фильтруем ссылки: отсекаем категории, пагинацию и служебные страницы
                if not href or not href.startswith("/catalog/"):
                    continue
                # Пропускаем служебные пути и любые параметры (сортировки, пагинация)
                if any(x in href for x in ["/filter/", "/apply/", "/compare/"]):
                    continue
                if "?" in href:
                    continue
                # Категории обычно короткие (менее 40 символов), товары — длинные
                if len(href) <= 40:
                    continue
                # Товары обычно не заканчиваются на слеш (но бывают), 
                # а категории заканчиваются. Поэтому проверяем, что в пути есть подчеркивания или цифры
                if not re.search(r'[0-9_]', href):
                    continue
                full_url = self.base_url + href
                if full_url not in unique_urls:
                    unique_urls.add(full_url)

            print(f"Найдено потенциальных товаров на странице: {len(unique_urls)}")
            
            for i, url in enumerate(list(unique_urls)[:5]):
                print(f"Парсим товар {i+1}/5: {url}")
                product = self.parse_product_page(url)
                if product:
                    products.append(product)
                time.sleep(1) 

        except Exception as e:
            print(f"Ошибка при парсинге каталога {catalog_url}: {e}")
        
        return products
