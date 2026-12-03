file_path = "src/parser.py"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# Заменяем блок с фильтрацией
old_filter = """                # Пропускаем служебные пути (фильтры, сортировки)
                if any(x in href for x in ["/filter/", "/apply/", "?PAGEN", "/compare/"]):
                    continue"""
new_filter = """                # Пропускаем служебные пути и любые параметры (сортировки, пагинация)
                if any(x in href for x in ["/filter/", "/apply/", "/compare/"]):
                    continue
                if "?" in href:
                    continue"""

if old_filter in content:
    content = content.replace(old_filter, new_filter)
    
    # Увеличиваем лимит с 3 до 5 товаров
    content = content.replace("[:3]", "[:5]")
    content = content.replace("i+1}/3", "i+1}/5")
    content = content.replace("min(5, len(unique_urls))", "min(5, len(unique_urls))")
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Патч применен!")
else:
    print("Блок не найден. Проверьте файл.")
