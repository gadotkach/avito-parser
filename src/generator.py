import re

from lxml import etree


class AvitoGenerator:
    def __init__(self):
        try:
            from config import MARKUP, CITY, ADDRESS, CATEGORY
            self.markup = MARKUP
            self.city = CITY
            self.address = ADDRESS
            self.category = CATEGORY
        except ImportError:
            print("Ошибка: создайте config.py на основе config.example.py")
            raise

    @staticmethod
    def make_title(name):
        """Короткий заголовок до 50 символов, без обрыва посреди слова."""
        title = re.sub(r"\s*\([^)]*\)", "", name or "")
        title = title.replace("*", "x")
        title = re.sub(r"древесностружечная", "", title, flags=re.IGNORECASE)
        title = re.sub(r"\s+", " ", title).strip(" -–—,.;")
        if len(title) > 50:
            title = title[:50]
            if " " in title:
                title = title.rsplit(" ", 1)[0]
            title = title.strip(" -–—,.;")
        return title or (name or "")[:50]

    def full_address(self):
        address = (self.address or "").strip()
        city = (self.city or "").strip()
        if city and city.lower() not in address.lower():
            return (city + ", " + address).strip(", ")
        return address or city

    def generate(self, products, output_path="avito_feed.xml"):
        root = etree.Element("Ads", formatVersion="3", target="Avito.ru")

        for product in products:
            price = product.get("price") or 0
            if price <= 0:
                continue

            ad = etree.SubElement(root, "Ad")

            etree.SubElement(ad, "Id").text = str(product["id"])
            etree.SubElement(ad, "Title").text = self.make_title(product.get("name"))

            description = (product.get("description") or product.get("name") or "").strip()
            description = description.replace("]]>", "]] >")
            desc = etree.SubElement(ad, "Description")
            desc.text = etree.CDATA(description)

            final_price = int(round(price * self.markup))
            etree.SubElement(ad, "Price").text = str(final_price)
            etree.SubElement(ad, "Category").text = self.category
            etree.SubElement(ad, "Address").text = self.full_address()

            images = etree.SubElement(ad, "Images")
            for image_url in (product.get("images") or [])[:10]:
                etree.SubElement(images, "Image", url=image_url)

        tree = etree.ElementTree(root)
        tree.write(
            output_path,
            encoding="utf-8",
            xml_declaration=True,
            pretty_print=True,
        )
        return output_path
