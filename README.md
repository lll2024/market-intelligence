<div align="center">
  <h1>📊 Cross-Border Market Intelligence Dashboard</h1>
  <p><strong>Real‑time competitive analytics · Review‑driven insights · One‑click deployment</strong></p>
  <p>
    <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Flask-2.x-000000?logo=flask" alt="Flask">
    <img src="https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL">
    <img src="https://img.shields.io/badge/Chart.js-4.4-FF6384?logo=chartdotjs" alt="Chart.js">
    <img src="https://img.shields.io/badge/Nginx-alpine-009639?logo=nginx&logoColor=white" alt="Nginx">
    <img src="https://img.shields.io/badge/Docker_Compose-✓-2496ED?logo=docker&logoColor=white" alt="Docker Compose">
  </p>
  <p>
    <img src="https://img.shields.io/badge/status-production%20ready-22c55e?style=flat-square" alt="Status">
    <img src="https://img.shields.io/badge/license-MIT-8250df?style=flat-square" alt="License">
    <img src="https://img.shields.io/badge/platform-macOS%20|%20Linux-aaa?style=flat-square" alt="Platform">
  </p>
</div>

---

## 🚀 Overview

**Cross-Border Market Intelligence Dashboard** is a full-stack business intelligence system purpose-built for cross-border e-commerce analytics. It ingests structured product snapshots and granular review data at scale, surfaces hidden risk signals through computed quality metrics, and serves everything through an interactive real-time dashboard — all deployable with a single command.

This is not a toy. This is a decision engine.

---

## ✨ Highlights

| Capability | Why It Matters |
|---|---|
| **Risk-First Metrics** | Raw ratings lie. Engineered composite scores — computed automatically at the database level — expose the真实的 product risk surface at a glance. |
| **Full-Stack Dockerized** | Python · Flask · PostgreSQL · Nginx — four layers, one `docker compose up`. No manual setup, no environment drift. |
| **Interactive Visual Dashboard** | Dual-axis charts, horizontal bar charts, donut distributions, percentage progress bars — zoom from macro category trends down to单个 product reviews in two clicks. |
| **Review Intelligence Layer** | Dedicated review fact table with pagination, rating filters, and ASIN-level drill-down. Every review is traceable and searchable. |
| **Schema-Level Computation** | Key quality metrics are `GENERATED ALWAYS AS` stored columns — zero application overhead, guaranteed consistency. |

---

## 📈 Architecture

```
┌─────────────────────────────────────────────────┐
│                 Browser (Frontend)               │
│   Chart.js SPA · Multi‑tab dashboard            │
│                  nginx :8080                     │
└─────────────────────┬───────────────────────────┘
                      │  proxy_pass /api/
                      ▼
┌─────────────────────────────────────────────────┐
│              Flask REST API (Backend)            │
│   /api/stats · /api/products                    │
│   /api/products/:id · /api/reviews              │
│                Python 3.12 :5000                 │
└─────────────────────┬───────────────────────────┘
                      │  psycopg2
                      ▼
┌─────────────────────────────────────────────────┐
│              PostgreSQL 16 (Data Lake)            │
│   Product snapshots · Review fact tables         │
│   GENERATED columns · Multi‑column indexes      │
│                  postgres :5432                   │
└─────────────────────────────────────────────────┘
```

---

## 🗃️ Data Model (Core Tables)

### `product_snapshots` — Product Dimension

| Column | Type | Purpose |
|---|---|---|
| `asin` | VARCHAR(10) | Platform SKU identifier |
| `title` | TEXT | Listing title |
| `category` | VARCHAR(20) | Category taxonomy |
| `price` | NUMERIC(10,2) | Listed price |
| `rating` | NUMERIC(3,1) | Aggregate rating |
| `review_count` | INTEGER | Total review volume |
| `star_5` … `star_1` | SMALLINT | Star percentage breakdowns |
| **`risk_score`** | **SMALLINT (GENERATED)** | **Composite risk metric, auto‑calculated** |
| `category_rank` | INTEGER | Competitive rank within category |
| `listing_url` | TEXT | Product page URL |
| `description` | TEXT | Product description |

### `negative_reviews` — Review Fact Table

| Column | Type | Purpose |
|---|---|---|
| `asin` | VARCHAR(10) | SKU foreign key |
| `review_id` | VARCHAR(30) | Unique review identifier |
| `rating` | SMALLINT | 1–5 star rating |
| `title` | TEXT | Review subject |
| `content` | TEXT | Full review body |
| `review_date` | DATE | When it was posted |
| `language` | VARCHAR(10) | Review language |
| `country` | VARCHAR(10) | Reviewer market |

> `risk_score` is a PostgreSQL `GENERATED ALWAYS AS` stored column — computed on write, consistent forever, cost-free at query time.

---

## 🔧 Quick Start

```bash
# Fire up the entire stack
docker compose up -d

# Open the dashboard
open http://localhost:8080

# Database is available at localhost:5433 (mapped from container 5432)
# Raw API at http://localhost:5000/api/
```

**What you get immediately:**

- 🏠 **Overview Dashboard** — KPI cards + dual‑axis category chart + risk-ranked leaderboard
- 📋 **Product Explorer** — Full product table with category filters and fuzzy search
- 🔍 **Product Detail** — Star distribution donut, percentage bars, linked review list
- 💬 **Review Browser** — Paginated review viewer with rating/ASIN filters

---

## 🧠 Engineering Decisions

| Decision | Rationale |
|---|---|
| **Nginx reverse proxy + static hosting** | One service handles SPA routing and `/api/` forwarding — zero CORS config, zero overhead. |
| **RealDictCursor** | Query results are native dicts. Feels like an ORM, runs like raw SQL. |
| **Compose health checks** | `depends_on: condition: service_healthy` guarantees zero race conditions on startup. |
| **Named volume (pgdata)** | Data survives container restarts. No `docker compose down` paranoia. |
| **GENERATED ALWAYS AS ... STORED** | Business logic lives in the schema. No app-level computation, no inconsistency. |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | Vanilla JS · Chart.js 4.4 · Native DOM |
| **Backend** | Python 3.12 · Flask · psycopg2-binary |
| **Database** | PostgreSQL 16 (GENERATED columns, JSON support) |
| **Reverse Proxy** | Nginx (alpine) |
| **Orchestration** | Docker Compose v3.8 |

---

## 🏗️ Project Structure

```
bi/
├── docker-compose.yml        # Service orchestration
├── init.sql                  # DDL + indexes + generated columns
├── backend/
│   ├── Dockerfile            # 3.12-alpine build
│   ├── requirements.txt      # flask + psycopg2-binary
│   └── app.py                # REST API (227 lines)
└── frontend/
    ├── Dockerfile            # nginx:alpine
    ├── nginx.conf            # Reverse proxy config
    └── public/
        └── index.html        # Single-page app (417 lines)
```

---

## 🧪 API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stats` | Aggregate statistics + category breakdown + risk top 10 |
| GET | `/api/products` | Full product catalog |
| GET | `/api/products/:id` | Product detail + star distribution + linked reviews |
| GET | `/api/reviews?page=&id=&rating=&rating_max=` | Paginated review browser |

---

## 📄 License

MIT — Take it, break it, make it cooler.

---

<div align="center">
  <sub>✨ Built with curiosity, Docker, and too much coffee. ·
  <a href="https://github.com/">GitHub</a></sub>
</div>
