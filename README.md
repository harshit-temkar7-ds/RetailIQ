# 📊 Retail Sales Analytics Dashboard

> **Portfolio Project — MSc Data Science | 2025–2026**
>
> A production-ready retail sales analytics platform built with **FastAPI**, **Pandas**, **Plotly**, and **SQLite**.
> Analyses 50,000+ transactions across customers, products, regions, and time — served through a clean REST API
> and an interactive HTML dashboard.

---

## ✨ Features

| Layer | What's included |
|-------|----------------|
| **Data** | 50 000 synthetic retail transactions · 5 000 customers · 2022–2024 |
| **SQL** | 6 analytics scripts — revenue, trends, products, segments, regions, profitability |
| **API** | 25+ FastAPI endpoints — KPIs, sales, customers, regions, Plotly charts |
| **Dashboard** | Single-page HTML dashboard with 10 interactive Plotly charts |
| **EDA** | Jupyter notebook with full exploratory analysis |
| **Tests** | pytest async test suite covering every endpoint group |

---

## 🗂 Project Structure

```
retail-sales-analytics-dashboard/
├── app/
│   ├── api/            # FastAPI routers (health, kpi, sales, customers, region, analytics)
│   ├── services/       # Business logic & Plotly chart generation
│   ├── database/       # SQLAlchemy async engine & session
│   ├── schemas/        # Pydantic request/response models
│   ├── utils/          # Logger, exception handlers, helpers
│   └── templates/      # dashboard.html
├── data/               # SQLite database & CSV exports (git-ignored)
├── sql/                # 6 SQL analytics scripts
├── notebooks/          # EDA Jupyter notebook
├── assets/             # Generated chart exports
├── tests/              # pytest async test suite
├── logs/               # Rotating log files (git-ignored)
├── main.py             # FastAPI app entry-point
├── config.py           # Pydantic-settings configuration
├── sample_data_generator.py
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & install

```bash
git clone <your-repo-url>
cd retail-sales-analytics-dashboard
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate the database

```bash
python sample_data_generator.py
```

This creates `data/retail_sales.db` (~80 MB) with **50 000 transactions** and **5 000 customers**.

### 3. Start the API

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Open the dashboard

| URL | Description |
|-----|-------------|
| `http://localhost:8000/` | Interactive HTML dashboard |
| `http://localhost:8000/docs` | Swagger UI — all 25+ endpoints |
| `http://localhost:8000/redoc` | ReDoc API documentation |
| `http://localhost:8000/info` | API metadata |

---

## 📡 API Reference

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/health` | Liveness probe |
| GET | `/api/v1/health/ready` | Readiness — checks DB exists |

### KPIs
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/kpi/overview` | Overall KPIs (all years) |
| GET | `/api/v1/kpi/yearly` | KPIs by year |
| GET | `/api/v1/kpi/quarterly` | KPIs by quarter |

### Sales
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/sales` | Paginated transactions (filters: year, category, region) |
| GET | `/api/v1/sales/trends/monthly` | Monthly revenue & profit |
| GET | `/api/v1/sales/categories` | Category performance |
| GET | `/api/v1/sales/products/top` | Top-N products |
| GET | `/api/v1/sales/payment-methods` | Payment method split |
| GET | `/api/v1/sales/weekday-analysis` | Revenue by day of week |

### Customers
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/customers/segments` | Segment summary |
| GET | `/api/v1/customers/top` | Top customers by revenue |
| GET | `/api/v1/customers/clv` | Customer Lifetime Value ranking |
| GET | `/api/v1/customers/rfm` | RFM segmentation |
| GET | `/api/v1/customers/{id}` | Single customer profile + KPIs |

### Regions
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/regions` | Region summary |
| GET | `/api/v1/regions/cities` | City breakdown (optional region filter) |
| GET | `/api/v1/regions/category-breakdown` | Region × category cross-tab |
| GET | `/api/v1/regions/{region}/trend` | Monthly trend for one region |

### Analytics (Plotly Charts)
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/analytics/charts/all` | All 10 charts in one request |
| GET | `/api/v1/analytics/charts/revenue-trend` | Monthly revenue & profit |
| GET | `/api/v1/analytics/charts/category-revenue` | Category bar chart |
| GET | `/api/v1/analytics/charts/region-pie` | Region donut chart |
| GET | `/api/v1/analytics/charts/profit-heatmap` | Margin heatmap |
| GET | `/api/v1/analytics/charts/top-products` | Top products bar |
| GET | `/api/v1/analytics/charts/payment-methods` | Payment method donut |
| GET | `/api/v1/analytics/charts/customer-segments` | Segment breakdown |
| GET | `/api/v1/analytics/charts/quarterly-comparison` | QoQ bar chart |
| GET | `/api/v1/analytics/charts/discount-impact` | Discount vs margin |
| GET | `/api/v1/analytics/charts/yoy-growth` | Year-over-year lines |

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

All tests require the database to be seeded first (`python sample_data_generator.py`).

---

## 🛠 Tech Stack

- **FastAPI** — async REST API framework
- **SQLAlchemy** (async) + **aiosqlite** — database layer
- **Pandas** + **NumPy** — data manipulation & analytics
- **Plotly** — interactive chart generation
- **Pydantic v2** + **pydantic-settings** — schema validation & config
- **Loguru** — structured logging with rotation
- **Faker** — realistic synthetic data generation
- **pytest** + **httpx** — async test suite

---

## 📈 Key Analytics

- **Revenue Analysis** — overall, yearly, quarterly, monthly, daily trends
- **Product Performance** — top products, category margins, return rates, discount impact
- **Customer Segmentation** — RFM scoring, CLV ranking, segment cohort analysis
- **Regional Analysis** — revenue share by region, city breakdown, region × category heatmap
- **Profitability Analysis** — margin by dimension, discount optimisation, cost vs revenue

---

## 📄 License

MIT — free for personal and commercial use.
