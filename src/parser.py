import hashlib
import re
import time

import requests
from bs4 import BeautifulSoup


class MidilParser:
    def __init__(self):
        self.base_url = "https://midiltd.ru"
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            )
        }

    @staticmethod
    def _clean_text(value):
        if not value:
            return ""
        value = value.replace("\xa0", " ")
        value = re.sub(r"[ \t]+", " ", value)
        value = re.sub(r"\n{3,}", "\n\n", value)
        return value.strip()

    def parse_product_page(self, url):
        """Парсит одну карточку товара.

        Возвращает None, если страница не является карточкой товара
        (например, это раздел каталога).
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")

            # Надёжный признак карточки товара у Битрикса: блок catalog-detail
            # и микроразметка sku. У страниц-разделов их нет.
            sku_meta = soup.find("meta", attrs={"itemprop": "sku"})
            if not sku_meta or not soup.select_one("div.catalog-detail"):
                print(f"Пропуск (не карточка товара): {url}")
                return None

            name_meta = soup.find("meta", attrs={"itemprop": "name"})
            name = self._clean_text(name_meta.get("content")) if name_meta else "Без названия"

            desc_meta = soup.find("meta", attrs={"itemprop": "description"})
            description = self._clean_text(desc_meta.get("content")) if desc_meta else ""
            if not description or description == name:
                description = name

            cat_meta = soup.find("meta", attrs={"itemprop": "category"})
            category = self._clean_text(cat_meta.get("content")) if cat_meta else "Стройматериалы"

            # Цена: сначала микроразметка, потом типовые классы Битрикса.
            price = 0
            price_meta = soup.find("meta", attrs={"itemprop": "price"})
            if price_meta:
                price_str = re.sub(r"\D", "", price_meta.get("content", ""))
                price = int(price_str) if price_str else 0
            if price == 0:
                price_tag = (
                    soup.find(class_="price")
                    or soup.find(class_="product-price")
                    or soup.find(class_="basket-price")
                )
                if price_tag:
                    price_str = re.sub(r"\D", "", price_tag.get_text())
                    price = int(price_str) if price_str else 0

            # Изображения: микроразметка + галерея, без дублей.
            images = []
            for meta in soup.find_all("meta", attrs={"itemprop": "image"}):
                src = (meta.get("content") or "").strip()
                if src and src not in images:
                    images.append(src)

            gallery = soup.select_one(".detail-gallery")
            if gallery:
                for img in gallery.find_all("img"):
                    src = (img.get("src") or "").strip()
                    if not src:
                        continue
                    if src.startswith("/"):
                        src = self.base_url + src
                    if src not in images:
                        images.append(src)

            if not images:
                og_img = soup.find("meta", property="og:image")
                if og_img and og_img.get("content"):
                    images.append(og_img["content"])

            sku = self._clean_text(sku_meta.get("content"))
            if sku:
                product_id = "midil-" + sku
            else:
                product_id = "midil-" + hashlib.md5(url.encode("utf-8")).hexdigest()[:10]

            return {
                "id": product_id,
                "url": url,
                "name": name,
                "description": description,
                "category": category,
                "price": price,
                "images": images,
            }
        except Exception as exc:
            print(f"Ошибка при парсинге {url}: {exc}")
            return None

    def parse_catalog_page(self, catalog_url, limit=5):
        """Парсит страницу категории и находит ссылки на товары."""
        products = []
        try:
            response = requests.get(catalog_url, headers=self.headers, timeout=30)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "lxml")

            links = soup.select('a[href*="/catalog/"]')
            unique_urls = set()

            for link in links:
                href = link.get("href")
                if not href or not href.startswith("/catalog/"):
                    continue
                if any(x in href for x in ["/filter/", "/apply/", "/compare/"]):
                    continue
                if "?" in href:
                    continue
                # Отсекаем короткие ссылки-разделы; точную проверку делает
                # parse_product_page по catalog-detail и sku.
                if len(href) <= 40:
                    continue
                if not re.search(r"[0-9_]", href):
                    continue
                full_url = self.base_url + href
                if full_url not in unique_urls:
                    unique_urls.add(full_url)

            print(f"Найдено потенциальных товаров на странице: {len(unique_urls)}")

            for i, url in enumerate(list(unique_urls)[:limit]):
                print(f"Парсим товар {i + 1}/{limit}: {url}")
                product = self.parse_product_page(url)
                if product:
                    products.append(product)
                time.sleep(1)

        except Exception as exc:
            print(f"Ошибка при парсинге каталога {catalog_url}: {exc}")

        return products
