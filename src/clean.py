
"""Воспроизводимая очистка каталога DummyJSON: raw -> processed.

Запуск из корня проекта:
    python src/clean.py

Структура конвейера основана на учебном примере
clean.py для Citi Bike"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

DEFAULT_INPUT = (
    ROOT / "data/raw/products_2026-12-26_12-32-24_295684.json"
)

DEFAULT_OUTPUT_DIR = ROOT / "data/processed"

NUMERIC_COLUMNS = [
    "id",
    "price",
    "rating",
    "discountPercentage",
    "stock",
]

TEXT_COLUMNS = ["title", "category", "brand"]

CRITICAL_COLUMNS = ["id", "title", "category", "price", "rating"]

REQUIRED_COLUMNS = NUMERIC_COLUMNS + TEXT_COLUMNS


def log_step(
    journal,
    step,
    field,
    before,
    after,
    decision,
    possible_loss="Нет",
):
    """Записывает результат и обоснование шага очистки."""

    journal.append({
        "step": step,
        "field": field,
        "rows_before": before,
        "rows_after": after,
        "rows_removed": before - after,
        "decision": decision,
        "possible_loss": possible_loss,
    })


def convert_types(df, journal):
    """Приводит числовые и текстовые поля к нужным типам."""

    before = len(df)
    out = df.copy()

    missing_columns = set(REQUIRED_COLUMNS) - set(out.columns)

    if missing_columns:
        raise ValueError(
            f"Отсутствуют столбцы: {missing_columns}"
        )

    for column in NUMERIC_COLUMNS:
        original = out[column]
        parsed = pd.to_numeric(original, errors="coerce")

        bad_values = original.notna() & parsed.isna()

        if bad_values.any():
            raise ValueError(
                f"Ошибка преобразования {column}"
            )

        out[column] = parsed

    for column in ["id", "stock"]:
        out[column] = out[column].astype("Int64")

    for column in ["price", "rating", "discountPercentage"]:
        out[column] = out[column].astype("float64")

    for column in TEXT_COLUMNS:
        out[column] = (
            out[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    log_step(
        journal,
        "01_convert_types",
        "Все исходные поля",
        before,
        len(out),
        "Числа и строки приведены к нужным типам. "
        "Ошибки преобразования не скрываются. "
        "Поля дат в снимке отсутствуют.",
    )

    return out


def drop_exact_duplicates(df, journal):
    """Удаляет только полные копии строк."""

    before = len(df)
    out = df.drop_duplicates().copy()

    log_step(
        journal,
        "02_drop_exact_duplicates",
        "Все поля",
        before,
        len(out),
        "Удаляются только полные повторы. "
        "Конфликтующие версии одного ID не удаляются.",
        "Повторные копии записей",
    )

    return out


def handle_missing_values(df, journal):
    """Обрабатывает пропуски без потери товаров."""

    before = len(df)
    out = df.copy()

    out["brand_missing"] = out["brand"].isna()

    missing_count = int(out["brand_missing"].sum())

    out["brand"] = out["brand"].fillna("unknown")

    log_step(
        journal,
        "03_handle_missing_values",
        "brand",
        before,
        len(out),
        f"Пропусков бренда: {missing_count}. "
        "Заменены на unknown. Добавлен флаг brand_missing. "
        "Критические поля не заполняются выдуманными значениями.",
    )

    return out


def check_domain_values(df, journal):
    """Проверяет допустимость значений по предметной области."""

    before = len(df)
    out = df.copy()

    rules = {
        "id": out["id"].gt(0),
        "price": out["price"].gt(0),
        "rating": out["rating"].between(0, 5),
        "discountPercentage": (
            out["discountPercentage"].between(0, 100)
        ),
        "stock": out["stock"].ge(0),
    }

    for column, valid in rules.items():
        invalid = ~valid.fillna(False)

        if invalid.any():
            raise ValueError(
                f"{column}: недопустимых значений "
                f"{int(invalid.sum())}"
            )

    log_step(
        journal,
        "04_check_domain_values",
        "id, price, rating, discountPercentage, stock",
        before,
        len(out),
        "Проверены предметные диапазоны. "
        "При невозможных значениях сборка останавливается.",
    )

    return out


def add_outlier_flag(df, journal):
    """Отмечает высокие цены методом IQR, не удаляя товары."""

    before = len(df)
    out = df.copy()

    q1 = out["price"].quantile(0.25)
    q3 = out["price"].quantile(0.75)

    iqr = q3 - q1
    upper = q3 + 1.5 * iqr

    out["price_outlier_iqr"] = out["price"] > upper

    count = int(out["price_outlier_iqr"].sum())

    log_step(
        journal,
        "05_add_outlier_flag",
        "price",
        before,
        len(out),
        f"Верхняя граница IQR: {upper:.2f}. "
        f"Высоких цен: {count}. "
        "Дорогие товары сохранены, поскольку высокая цена "
        "может быть нормальной для категории товара.",
    )

    return out


def validate(df, journal):
    """Проверяет итоговые инварианты качества."""

    before = len(df)

    assert not df.empty, "Результат пуст"

    assert df["id"].notna().all(), "Есть пустые ID"

    assert df["id"].is_unique, "Есть повторяющиеся ID"

    assert df[CRITICAL_COLUMNS].notna().all().all(), (
        "Есть пропуски в критических полях"
    )

    assert df["id"].gt(0).all(), "Некорректный ID"

    assert df["price"].gt(0).all(), "Некорректная цена"

    assert df["rating"].between(0, 5).all(), (
        "Некорректный рейтинг"
    )

    assert df["discountPercentage"].between(0, 100).all(), (
        "Некорректная скидка"
    )

    assert df["stock"].ge(0).all(), (
        "Отрицательный остаток"
    )

    assert df["brand"].notna().all(), (
        "Остались пропуски бренда"
    )

    assert not df.duplicated().any(), (
        "Остались полные дубликаты"
    )

    log_step(
        journal,
        "06_validate",
        "Итоговый набор",
        before,
        len(df),
        "Все проверки assert пройдены: "
        "ключ, пропуски, диапазоны и дубликаты.",
    )

    return df


def clean_dataframe(raw):
    """Последовательно запускает все этапы очистки."""

    journal = []

    clean = (
        raw.copy()
        .pipe(convert_types, journal)
        .pipe(drop_exact_duplicates, journal)
        .pipe(handle_missing_values, journal)
        .pipe(check_domain_values, journal)
        .pipe(add_outlier_flag, journal)
        .pipe(validate, journal)
    )

    return clean, pd.DataFrame(journal)


def build_quality_report(raw, clean):
    """Формирует машиночитаемый отчёт о качестве."""

    q1 = clean["price"].quantile(0.25)
    q3 = clean["price"].quantile(0.75)

    return {
        "input_rows": int(len(raw)),
        "output_rows": int(len(clean)),
        "input_columns": int(len(raw.columns)),
        "output_columns": int(len(clean.columns)),
        "rows_removed": int(len(raw) - len(clean)),
        "retained_percent": round(
            len(clean) / len(raw) * 100, 2
        ),
        "raw_exact_duplicates": int(raw.duplicated().sum()),
        "raw_duplicate_ids": int(raw["id"].duplicated().sum()),
        "id_unique": bool(clean["id"].is_unique),
        "categories": int(clean["category"].nunique()),
        "missing_before": {
            col: int(value)
            for col, value in raw.isna().sum().items()
        },
        "missing_after": {
            col: int(value)
            for col, value in clean.isna().sum().items()
        },
        "brand_missing_rows": int(clean["brand_missing"].sum()),
        "price_outlier_rows": int(
            clean["price_outlier_iqr"].sum()
        ),
        "price_q1": round(float(q1), 2),
        "price_q3": round(float(q3), 2),
        "price_iqr_upper": round(
            float(q3 + 1.5 * (q3 - q1)), 2
        ),
        "price_min": float(clean["price"].min()),
        "price_max": float(clean["price"].max()),
        "rating_min": float(clean["rating"].min()),
        "rating_max": float(clean["rating"].max()),
        "checks_passed": True,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Очистка каталога DummyJSON"
    )

    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
    )

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
    )

    args = parser.parse_args()

    if not args.input.exists():
        raise FileNotFoundError(
            f"Нет входного файла: {args.input}"
        )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    raw = pd.read_json(args.input, convert_dates=False)

    clean, journal = clean_dataframe(raw)

    report = build_quality_report(raw, clean)

    clean_path = args.output_dir / "products_clean.csv"
    journal_path = args.output_dir / "cleaning_journal.csv"
    report_path = args.output_dir / "quality_report.json"

    clean.to_csv(clean_path, index=False, encoding="utf-8")

    journal.to_csv(journal_path, index=False, encoding="utf-8")

    report_path.write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print(journal.to_string(index=False))

    print("\nВсе проверки пройдены.")
    print(f"Строк: {len(raw)} -> {len(clean)}")
    print(f"Столбцов: {len(raw.columns)} -> {len(clean.columns)}")
    print(f"Пропуски бренда: {report['brand_missing_rows']}")
    print(f"Высокие цены: {report['price_outlier_rows']}")

    print(f"\nОчищенные данные: {clean_path}")
    print(f"Журнал очистки: {journal_path}")
    print(f"Отчёт о качестве: {report_path}")


if __name__ == "__main__":
    main()
