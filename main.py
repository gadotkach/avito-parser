import sys
import json
from src.parser import MidilParser
from src.generator import AvitoGenerator

def main():
    print("Начинаем парсинг...")
    parser = MidilParser()
    
    # Ссылка на категорию (список товаров). Если товаров не найдется, мы поправим ссылку.
    test_catalog_url = "https://midiltd.ru/catalog/drevesno_plitnyy_material/osb_3/"
    
    products = parser.parse_catalog_page(test_catalog_url)
    
    if not products:
        print("Товары не найдены. Проверьте селекторы или ссылку.")
        sys.exit(1)
    
    with open('parsed_data.json', 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"Спарсено товаров: {len(products)}")
    
    print("Генерируем XML для Авито...")
    generator = AvitoGenerator()
    generator.generate(products)
    print("Готово! Файл avito_feed.xml создан.")

if __name__ == "__main__":
    main()
