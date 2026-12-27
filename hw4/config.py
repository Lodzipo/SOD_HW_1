
"""Настройки проекта DummyJSON.

Анализ связи цены и рейтинга товаров по категориям.
Используется готовый Flask-шаблон преподавателя.
"""

import os

# 1. Источник данных
CSV_PATH = os.getenv("DATA_FILE", "data/products_clean.csv")

# 2. Столбцы для графика
X_COLUMN = "price"
Y_COLUMN = "rating"
FILTER_COLUMN = "category"

# 3. Категории товаров и кнопки фильтра
FILTER_OPTIONS = {
    "beauty": "Косметика",
    "fragrances": "Парфюмерия",
    "furniture": "Мебель",
    "groceries": "Продукты питания",
    "home-decoration": "Декор для дома",
    "kitchen-accessories": "Кухонные принадлежности",
    "laptops": "Ноутбуки",
    "mens-shirts": "Мужские рубашки",
    "mens-shoes": "Мужская обувь",
    "mens-watches": "Мужские часы",
    "mobile-accessories": "Мобильные аксессуары",
    "motorcycle": "Мотоциклы",
    "skin-care": "Уход за кожей",
    "smartphones": "Смартфоны",
    "sports-accessories": "Спортивные принадлежности",
    "sunglasses": "Солнцезащитные очки",
    "tablets": "Планшеты",
    "tops": "Топы",
    "vehicle": "Автомобили",
    "womens-bags": "Женские сумки",
    "womens-dresses": "Женские платья",
    "womens-jewellery": "Женские украшения",
    "womens-shoes": "Женская обувь",
    "womens-watches": "Женские часы",
}

DEFAULT_FILTER = "smartphones"

# 4. Тип графика и агрегация
CHART_TYPE = "line"
AGGREGATION = "mean"
X_IS_DATE = False

# 5. Заголовки и подписи
PAGE_TITLE = "DummyJSON: цена и рейтинг товаров"
PAGE_SUBTITLE = "Учебный каталог · 194 товара · 24 категории"
FILTER_LABEL = "Выберите категорию товара"
X_LABEL = "Цена товара, USD"
Y_LABEL = "Средний рейтинг (от 0 до 5)"

SOURCE_NOTE = (
    "Источник: DummyJSON Products API · dummyjson.com/products · "
    "снимок от 26.12.2026 · данные подготовлены в ДЗ 2 и ДЗ 3"
)
