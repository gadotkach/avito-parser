import re

file_path = "src/parser.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Ищем блок с фильтрацией ссылок и заменяем его на новый
old_block = """            for link in links:
                href = link.get("href")
                if href and href.startswith("/catalog/") and href.count("/") >= 3:
                    full_url = self.base_url + href
                    if full_url not in unique_urls and "?" not in full_url:
                        unique_urls.add(full_url)"""

new_block = """            for link in links:
                href = link.get("href")
                # Фильтруем ссылки: отсекаем категории, пагинацию и служебные страницы
                if not href or not href.startswith("/catalog/"):
                    continue
                # Пропускаем служебные пути (фильтры, сортировки)
                if any(x in href for x in ["/filter/", "/apply/", "?PAGEN", "/compare/"]):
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
                    unique_urls.add(full_url)"""

# Добавляем import re, если его нет
if "import re" not in content:
    content = "import re\n" + content

if old_block in content:
    content = content.replace(old_block, new_block)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Патч успешно применен!")
else:
    print("Не удалось найти блок для замены. Проверьте файл вручную.")
