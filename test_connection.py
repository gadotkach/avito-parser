import requests
import time

url = "https://midiltd.ru/catalog/drevesno_plitnyy_material/osb_3/"
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "ru-RU,ru;q=0.8,en-US;q=0.5,en;q=0.3",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1"
}

print("Пробуем подключиться...")
time.sleep(2) # Пауза, чтобы не выглядеть как бот

try:
    response = requests.get(url, headers=headers, timeout=30)
    print(f"Статус код: {response.status_code}")
    print(f"Размер ответа: {len(response.text)} символов")
    print(f"Первые 500 символов:\n{response.text[:500]}")
except Exception as e:
    print(f"Ошибка: {e}")
