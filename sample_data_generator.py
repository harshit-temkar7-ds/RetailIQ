"""
sample_data_generator.py — Generates 50 000+ realistic retail sales transactions
and seeds the SQLite database used by the FastAPI application.

Run:
    python sample_data_generator.py
"""

from __future__ import annotations

import random
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker
from rich.console import Console
from rich.progress import track

# ── Config ────────────────────────────────────────────────────────────────────
from config import settings

console = Console()
fake = Faker()
Faker.seed(settings.RANDOM_SEED)
np.random.seed(settings.RANDOM_SEED)
random.seed(settings.RANDOM_SEED)

# ── Domain constants ──────────────────────────────────────────────────────────
CATEGORIES = {
    "Electronics":    {"margin": 0.18, "avg_price": 320.0, "weight": 0.18},
    "Clothing":       {"margin": 0.42, "avg_price": 65.0,  "weight": 0.22},
    "Groceries":      {"margin": 0.12, "avg_price": 28.0,  "weight": 0.25},
    "Home & Garden":  {"margin": 0.32, "avg_price": 110.0, "weight": 0.12},
    "Sports":         {"margin": 0.28, "avg_price": 85.0,  "weight": 0.10},
    "Toys":           {"margin": 0.35, "avg_price": 45.0,  "weight": 0.07},
    "Books":          {"margin": 0.22, "avg_price": 22.0,  "weight": 0.06},
}

PRODUCTS = {
    "Electronics":   ["Laptop", "Smartphone", "Tablet", "Headphones", "Smart TV",
                       "Camera", "Gaming Console", "Smartwatch", "Bluetooth Speaker", "Monitor"],
    "Clothing":      ["T-Shirt", "Jeans", "Dress", "Jacket", "Sneakers",
                       "Suit", "Hoodie", "Shorts", "Boots", "Polo Shirt"],
    "Groceries":     ["Organic Milk", "Whole Wheat Bread", "Fresh Vegetables", "Fruit Basket",
                       "Coffee Beans", "Pasta", "Olive Oil", "Cereal", "Yogurt", "Juice"],
    "Home & Garden": ["Sofa", "Coffee Table", "Bed Frame", "Curtains", "Garden Tools",
                       "Lamp", "Rug", "Bookshelf", "Planters", "Wall Art"],
    "Sports":        ["Yoga Mat", "Dumbbell Set", "Running Shoes", "Bicycle", "Tennis Racket",
                       "Swimming Goggles", "Football", "Gym Bag", "Protein Powder", "Jump Rope"],
    "Toys":          ["LEGO Set", "Action Figure", "Board Game", "Puzzle", "Remote Car",
                       "Doll", "Building Blocks", "Card Game", "Stuffed Animal", "Play-Doh"],
    "Books":         ["Fiction Novel", "Self-Help Book", "Cookbook", "Children's Book",
                       "Science Textbook", "History Book", "Biography", "Travel Guide",
                       "Art Book", "Tech Manual"],
}

REGIONS = {
    "North":    {"cities": ["Chicago", "Detroit", "Minneapolis", "Cleveland", "Milwaukee"], "weight": 0.22},
    "South":    {"cities": ["Houston", "Atlanta", "Dallas", "Miami", "New Orleans"],        "weight": 0.28},
    "East":     {"cities": ["New York", "Philadelphia", "Boston", "Washington DC", "Baltimore"], "weight": 0.25},
    "West":     {"cities": ["Los Angeles", "San Francisco", "Seattle", "Denver", "Phoenix"], "weight": 0.20},
    "Central":  {"cities": ["Kansas City", "Indianapolis", "Columbus", "Louisville", "Memphis"], "weight": 0.05},
}

PAYMENT_METHODS = {
    "Credit Card":  0.38,
    "Debit Card":   0.27,
    "PayPal":       0.15,
    "Cash":         0.10,
    "Apple Pay":    0.06,
    "Google Pay":   0.04,
}

CUSTOMER_SEGMENTS = ["Premium", "Regular", "New", "Churned"]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _weighted_choice(mapping: dict) -> str:
    keys = list(mapping.keys())
    weights = [v if isinstance(v, float) else v["weight"] for v in mapping.values()]
    return random.choices(keys, weights=weights, k=1)[0]


def _generate_customers(n: int = 5_000) -> pd.DataFrame:
    console.print("[cyan]Generating customer profiles…[/cyan]")
    records = []
    for i in range(1, n + 1):
        region = _weighted_choice(REGIONS)
        city = random.choice(REGIONS[region]["cities"])
        segment = random.choices(
            CUSTOMER_SEGMENTS,
            weights=[0.15, 0.55, 0.20, 0.10],
            k=1,
        )[0]
        age = int(np.random.normal(38, 12))
        age = max(18, min(75, age))
        records.append(
            {
                "customer_id": f"CUST{i:05d}",
                "name": fake.name(),
                "email": fake.email(),
                "age": age,
                "gender": random.choice(["Male", "Female", "Other"]),
                "segment": segment,
                "region": region,
                "city": city,
                "join_date": fake.date_between(start_date="-5y", end_date="-30d").isoformat(),
            }
        )
    return pd.DataFrame(records)


def _generate_transactions(customers: pd.DataFrame, n: int = 50_000) -> pd.DataFrame:
    console.print(f"[cyan]Generating {n:,} sales transactions…[/cyan]")

    category_list = list(CATEGORIES.keys())
    cat_weights = [CATEGORIES[c]["weight"] for c in category_list]

    payment_list = list(PAYMENT_METHODS.keys())
    pay_weights = list(PAYMENT_METHODS.values())

    start_date = datetime(2022, 1, 1)
    end_date = datetime(2024, 12, 31)
    date_range_days = (end_date - start_date).days

    records = []
    for i in track(range(1, n + 1), description="Building transactions"):
        category = random.choices(category_list, weights=cat_weights, k=1)[0]
        product = random.choice(PRODUCTS[category])
        cat_meta = CATEGORIES[category]

        # Price with realistic variance
        base_price = cat_meta["avg_price"]
        unit_price = round(abs(np.random.normal(base_price, base_price * 0.35)), 2)
        unit_price = max(0.99, unit_price)

        # Quantity: most orders are 1-3 items
        quantity = int(np.random.exponential(1.8)) + 1
        quantity = min(quantity, 20)

        revenue = round(unit_price * quantity, 2)

        # Profit with margin noise
        margin = cat_meta["margin"] + np.random.normal(0, 0.05)
        margin = max(0.02, min(0.70, margin))
        profit = round(revenue * margin, 2)

        # Date with seasonal pattern (Q4 boost)
        rand_day = random.randint(0, date_range_days)
        sale_date = start_date + timedelta(days=rand_day)
        # Boost Q4 — clamp day to 28 to avoid end-of-month issues
        if sale_date.month in (11, 12) and random.random() < 0.4:
            safe_day = min(sale_date.day, 28)
            sale_date = sale_date.replace(month=random.choice([11, 12]), day=safe_day)

        customer = customers.sample(1).iloc[0]

        discount_pct = 0.0
        if random.random() < 0.25:
            discount_pct = random.choice([5, 10, 15, 20, 25, 30])

        discount_amount = round(revenue * discount_pct / 100, 2)
        net_revenue = round(revenue - discount_amount, 2)

        records.append(
            {
                "transaction_id": f"TXN{i:07d}",
                "customer_id": customer["customer_id"],
                "product_name": product,
                "category": category,
                "quantity": quantity,
                "unit_price": unit_price,
                "revenue": revenue,
                "discount_pct": discount_pct,
                "discount_amount": discount_amount,
                "net_revenue": net_revenue,
                "cost": round(revenue - profit, 2),
                "profit": profit,
                "profit_margin": round(margin * 100, 2),
                "payment_method": random.choices(payment_list, weights=pay_weights, k=1)[0],
                "region": customer["region"],
                "city": customer["city"],
                "sale_date": sale_date.strftime("%Y-%m-%d"),
                "sale_year": sale_date.year,
                "sale_month": sale_date.month,
                "sale_quarter": (sale_date.month - 1) // 3 + 1,
                "sale_day_of_week": sale_date.strftime("%A"),
                "is_weekend": 1 if sale_date.weekday() >= 5 else 0,
                "return_flag": 1 if random.random() < 0.04 else 0,
            }
        )

    return pd.DataFrame(records)


def _seed_database(customers: pd.DataFrame, transactions: pd.DataFrame) -> None:
    db_path = settings.DATA_DIR / "retail_sales.db"
    console.print(f"[cyan]Writing database → {db_path}[/cyan]")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # ── customers ────────────────────────────────────────────────────────────
    cursor.execute("DROP TABLE IF EXISTS customers")
    cursor.execute(
        """
        CREATE TABLE customers (
            customer_id  TEXT PRIMARY KEY,
            name         TEXT,
            email        TEXT,
            age          INTEGER,
            gender       TEXT,
            segment      TEXT,
            region       TEXT,
            city         TEXT,
            join_date    TEXT
        )
        """
    )
    customers.to_sql("customers", conn, if_exists="append", index=False)

    # ── transactions ─────────────────────────────────────────────────────────
    cursor.execute("DROP TABLE IF EXISTS sales")
    cursor.execute(
        """
        CREATE TABLE sales (
            transaction_id  TEXT PRIMARY KEY,
            customer_id     TEXT,
            product_name    TEXT,
            category        TEXT,
            quantity        INTEGER,
            unit_price      REAL,
            revenue         REAL,
            discount_pct    REAL,
            discount_amount REAL,
            net_revenue     REAL,
            cost            REAL,
            profit          REAL,
            profit_margin   REAL,
            payment_method  TEXT,
            region          TEXT,
            city            TEXT,
            sale_date       TEXT,
            sale_year       INTEGER,
            sale_month      INTEGER,
            sale_quarter    INTEGER,
            sale_day_of_week TEXT,
            is_weekend      INTEGER,
            return_flag     INTEGER,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
        """
    )
    transactions.to_sql("sales", conn, if_exists="append", index=False)

    # ── indexes ───────────────────────────────────────────────────────────────
    for idx_sql in [
        "CREATE INDEX IF NOT EXISTS idx_sales_date     ON sales(sale_date)",
        "CREATE INDEX IF NOT EXISTS idx_sales_category ON sales(category)",
        "CREATE INDEX IF NOT EXISTS idx_sales_region   ON sales(region)",
        "CREATE INDEX IF NOT EXISTS idx_sales_customer ON sales(customer_id)",
        "CREATE INDEX IF NOT EXISTS idx_sales_year     ON sales(sale_year)",
    ]:
        cursor.execute(idx_sql)

    conn.commit()
    conn.close()
    console.print(f"[green]✓ Database ready — {len(transactions):,} rows[/green]")


def _export_csvs(customers: pd.DataFrame, transactions: pd.DataFrame) -> None:
    customers.to_csv(settings.DATA_DIR / "customers.csv", index=False)
    transactions.to_csv(settings.DATA_DIR / "sales.csv", index=False)
    console.print("[green]✓ CSV exports written to data/[/green]")


def main() -> None:
    t0 = time.time()
    console.rule("[bold blue]Retail Sales Data Generator[/bold blue]")

    customers = _generate_customers(5_000)
    transactions = _generate_transactions(customers, settings.SAMPLE_ROWS)

    _seed_database(customers, transactions)
    _export_csvs(customers, transactions)

    elapsed = time.time() - t0
    console.rule()
    console.print(
        f"[bold green]Done in {elapsed:.1f}s[/bold green] — "
        f"{len(customers):,} customers · {len(transactions):,} transactions"
    )


if __name__ == "__main__":
    main()
