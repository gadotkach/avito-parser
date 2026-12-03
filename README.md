# avito-parser

Парсер каталога midiltd.ru и генератор XML-фида для автозагрузки Авито.

## Что делает

1. Собирает карточки товаров с сайта поставщика.
2. Считает цену с наценкой из `config.py`.
3. Формирует `avito_feed.xml` по формату Avito Autoload.
4. GitHub Actions запускает это по расписанию и публикует фид на GitHub Pages.

## Быстрый старт локально

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp config.example.py config.py   # и заполнить своими значениями
python3 main.py
```

`config.py`, `parsed_data.json` и `avito_feed.xml` не коммитятся.

## GitHub Actions

Секреты репозитория (Settings → Secrets and variables → Actions):

- `MARKUP` — коэффициент наценки, например `1.3`
- `CITY` — город, например `Саратов`
- `ADDRESS` — реальный адрес склада/офиса
- `CATEGORY` — категория Авито, например `Ремонт и строительство`

Workflow `.github/workflows/daily_parse.yml`:

- запускается по cron `0 3 * * *` (06:00 МСК);
- скачивает исходники архивом ветки (без git checkout);
- создаёт `config.py` из секретов;
- запускает парсер;
- публикует `docs/avito_feed.xml` через GitHub API (`publish_feed.py`);
- отдаёт XML как artifact.

## Публикация фида

Один раз включите GitHub Pages:

Settings → Pages → Build and deployment → Source: `Deploy from a branch`
→ Branch: `main`, folder: `/docs`.

После первого запуска фид будет доступен по адресу:

```
https://gadotkach.github.io/avito-parser/avito_feed.xml
```

Этот URL можно указать в Авито → Автозагрузка → «Загружать по ссылке».

## Важно

- Не коммитьте `config.py` и токены.
- Фотографии и описания с сайта поставщика могут быть объектами авторского
  права. Для стабильной работы Авито лучше использовать свои фото или
  письменное разрешение поставщика.
- Перед загрузкой проверяйте XML официальным валидатором Авито.
