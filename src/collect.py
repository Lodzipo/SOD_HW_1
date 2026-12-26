
# ДЗ 2. Сбор данных и сохранение сырого снимка.

import requests
import time
import json
from datetime import datetime
from pathlib import Path


# Настройки сбора данных
URL = "https://dummyjson.com/products"
LIMIT = 50
TIMEOUT = 15
PAUSE = 1
MAX_PAGES = 20

# Путь к папке для сохранения данных
RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


def get_json(url, params=None):
    """Отправляет запрос к API и возвращает JSON."""
    response = requests.get(
        url,
        params=params,
        timeout=TIMEOUT
    )
    response.raise_for_status()
    return response.json()


def collect_products():
    """Собирает товары постранично."""
    products = []
    skip = 0

    for page in range(MAX_PAGES):
        params = {
            "limit": LIMIT,
            "skip": skip,
            "select": "id,title,price,rating,category,discountPercentage,stock,brand"
        }

        data = get_json(URL, params)
        batch = data["products"]
        total = data["total"]

        products.extend(batch)

        print(
            f"Страница {page + 1}: "
            f"получено {len(batch)} товаров. "
            f"Всего: {len(products)} из {total}"
        )

        skip += len(batch)

        # Проверяем, все ли товары получены
        if skip >= total:
            return products

        if not batch:
            raise ValueError("API вернул пустую страницу")

        # Пауза между запросами
        if page + 1 < MAX_PAGES:
            time.sleep(PAUSE)

    raise ValueError("Достигнут лимит страниц, сбор не завершён")


def save_raw(products):
    """Сохраняет сырой снимок в формате JSON."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    filename = RAW_DIR / f"products_{timestamp}.json"

    with filename.open("x", encoding="utf-8") as file:
        json.dump(
            products,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nСнимок сохранён: {filename}")
    print(f"Количество записей: {len(products)}")

    return filename


def main():
    """Запускает сбор и сохранение данных."""
    try:
        products = collect_products()
        save_raw(products)

    except requests.exceptions.Timeout:
        print("Ошибка: превышено время ожидания ответа.")
        raise SystemExit(1)

    except requests.exceptions.HTTPError as error:
        print(f"Ошибка HTTP: {error}")
        raise SystemExit(1)

    except requests.exceptions.ConnectionError:
        print("Ошибка подключения к API.")
        raise SystemExit(1)

    except requests.exceptions.RequestException as error:
        print(f"Ошибка запроса: {error}")
        raise SystemExit(1)

    except (ValueError, KeyError, OSError) as error:
        print(f"Ошибка сбора или сохранения: {error}")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
