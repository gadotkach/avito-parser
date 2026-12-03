import xml.etree.ElementTree as ET
from xml.dom import minidom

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

    def generate(self, products):
        root = ET.Element("Ads", formatVersion="3", target="Avito.ru")
        
        for product in products:
            if product["price"] == 0:
                continue

            ad = ET.SubElement(root, "Ad")
            ET.SubElement(ad, "Id").text = product["id"]
            ET.SubElement(ad, "Title").text = product["name"][:50]
            ET.SubElement(ad, "Description").text = product["description"]
            
            price = int(product["price"] * self.markup)
            ET.SubElement(ad, "Price").text = str(price)
            
            ET.SubElement(ad, "Category").text = self.category
            ET.SubElement(ad, "Address").text = self.address
            ET.SubElement(ad, "City").text = self.city
            
            images = ET.SubElement(ad, "Images")
            for img_url in product["images"][:10]:
                ET.SubElement(images, "Image").text = img_url
        
        xml_str = minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")
        with open("avito_feed.xml", "w", encoding="utf-8") as f:
            f.write(xml_str)
