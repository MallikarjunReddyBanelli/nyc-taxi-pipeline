# NYC Taxi ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=flat&logo=python&logoColor=white)
![dbt](https://img.shields.io/badge/dbt-FF694A?style=flat&logo=dbt&logoColor=white)
![Snowflake](https://img.shields.io/badge/Snowflake-29B5E8?style=flat&logo=snowflake&logoColor=white)
![Apache Airflow](https://img.shields.io/badge/Apache%20Airflow-017CEE?style=flat&logo=apacheairflow&logoColor=white)
![Great Expectations](https://img.shields.io/badge/Great%20Expectations-FF6310?style=flat)
![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat)

An end-to-end batch ELT pipeline that ingests ~3M NYC Yellow Taxi trips, validates them, and models them into an analytics-ready star schema in Snowflake — orchestrated with Apache Airflow.

**Stack:** AWS S3 · Snowflake · dbt · Apache Airflow · Great Expectations

## Table of Contents
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Data Source](#data-source)
- [Pipeline Stages](#pipeline-stages)
- [Data Model (Star Schema)](#data-model-star-schema)
- [Data Quality Findings](#data-quality-findings)
- [Sample Analytics](#sample-analytics)
- [Orchestration](#orchestration)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Engineering Highlights](#engineering-highlights)
- [Results](#results)
- [Roadmap](#roadmap)
- [License](#license)

## Architecture

![Architecture Diagram](docs/architecture.png)

## Tech Stack

| Layer | Tool |
|-------|------|
| Ingestion & Storage | AWS S3 |
| Data Warehouse | Snowflake |
| Data Quality | Great Expectations |
| Transformation | dbt |
| Orchestration | Apache Airflow (Docker Compose) |
| Language | Python 3 / SQL |
| Environment | WSL2, Docker, VS Code |

## Data Source

NYC Taxi & Limousine Commission (TLC) Yellow Taxi trip records — a public dataset of every metered yellow-cab trip in New York City. **2,964,624 rows** loaded into Snowflake for this build.

## Pipeline Stages

The pipeline runs as six orchestrated steps:

1. **Extract** — pull raw Yellow Taxi Parquet files from the TLC source.
2. **Load** — land raw data in S3, then copy into Snowflake (`NYC_TAXI.RAW`).
3. **Validate** — Great Expectations checks types, value ranges, and nulls before anything downstream runs.
4. **Stage** — dbt cleans and standardizes the raw load into `stg_yellow_taxi_trips`.
5. **Model** — dbt builds the star schema (`fact_trips` + dimensions) and the `metrics_daily_summary` mart.
6. **Document** — dbt generates docs with full column-level lineage.

## Data Model (Star Schema)

Transformed with dbt into a Kimball-style star schema. `stg_yellow_taxi_trips` standardizes column names and types before the dimensional models are built.

| Table | Grain | Key Columns |
|-------|-------|-------------|
| `fact_trips` | one row per trip | `vendor_id`, `pickup_datetime`, `dropoff_datetime`, `pickup_date`, `payment_type_id` (FK), `rate_code_id` (FK), `passenger_count`, `trip_distance`, `trip_duration_minutes`, `fare_amount`, `tip_amount`, `total_amount` |
| `dim_payment_type` | one row per payment method | `payment_type_id` (PK), `payment_type_name` |
| `dim_rate_code` | one row per rate code | `rate_code_id` (PK), `rate_code_name` |
| `metrics_daily_summary` | one row per day | `trip_date`, `total_trips`, `total_revenue`, `avg_fare`, `avg_distance`, `avg_tip_rate` |

## Data Quality Findings

Great Expectations flagged, out of 2,964,624 rows:

- **37,448** rows with negative fare amounts
- **140,162** rows with null payment types

The validation step flags these before the dbt models run, so bad rows don't land in the fact table unnoticed.

## Sample Analytics

Once modeled, the star schema answers real questions in a few lines of SQL.

**Revenue and tipping by payment type:**

```sql
select p.payment_type_name,
       count(*)            as trips,
       sum(f.total_amount) as revenue,
       avg(f.tip_amount)   as avg_tip
from fact_trips f
join dim_payment_type p on p.payment_type_id = f.payment_type_id
group by 1
order by revenue desc;
```

**Busiest hours of the day:**

```sql
select hour(pickup_datetime) as pickup_hour,
       count(*)              as trips,
       avg(trip_distance)    as avg_distance
from fact_trips
group by 1
order by trips desc;
```

**Daily revenue trend (from the pre-aggregated mart):**

```sql
select trip_date, total_trips, total_revenue
from metrics_daily_summary
order by trip_date;
```

## Orchestration

Airflow DAG **`nyc_taxi_pipeline`** runs the six stages in sequence: extract → load → validate → dbt staging → dbt marts → docs.

## Project Structure

```
nyc-taxi-pipeline/
├── airflow/
│   ├── dags/
│   │   └── nyc_taxi_pipeline.py         # Airflow DAG (6 tasks)
│   ├── docker-compose.yaml              # Airflow stack
│   └── generate_docs
├── nyc_taxi/                            # dbt project
│   ├── models/
│   │   ├── staging/
│   │   │   ├── sources.yml
│   │   │   └── stg_yellow_taxi_trips.sql
│   │   └── marts/
│   │       ├── dim_payment_type.sql
│   │       ├── dim_rate_code.sql
│   │       ├── fact_trips.sql
│   │       └── metrics_daily_summary.sql
│   ├── dbt_project.yml
│   └── profiles.yml.example            # template — real creds NOT committed
├── scripts/
│   └── validate_raw_data.py            # Great Expectations validation
├── docs/                               # architecture diagram + screenshots
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.9+
- Docker & Docker Compose
- AWS account with an S3 bucket
- Snowflake account
- `dbt-snowflake`

### 1. Clone

```bash
git clone https://github.com/MallikarjunReddyBanelli/nyc-taxi-pipeline.git
cd nyc-taxi-pipeline
```

### 2. Python environment

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure credentials (never committed)

```bash
cp nyc_taxi/profiles.yml.example nyc_taxi/profiles.yml   # add your Snowflake connection
export SNOWFLAKE_CONNECTION_STRING="snowflake://<user>:<password>@<account>/NYC_TAXI/RAW?warehouse=<wh>&role=<role>"
```

### 4. Run the pipeline

```bash
# Validate
python scripts/validate_raw_data.py

# Transform
cd nyc_taxi && dbt run && dbt test && dbt docs generate && cd ..

# Orchestrate
cd airflow && docker compose up -d
# open http://localhost:8080 and trigger the nyc_taxi_pipeline DAG
```

## Engineering Highlights

- **Validation gate before modeling** — Great Expectations runs first, so malformed rows (negative fares, null payment types) are caught before they reach the fact table.
- **Star schema over a flat table** — conformed dimensions keep the model query-friendly and avoid repeating descriptive attributes across millions of rows.
- **Idempotent, orchestrated runs** — the Airflow DAG runs the full flow end-to-end with no manual steps.
- **Secrets kept out of source control** — credentials are read from an environment variable; only a `.example` template is committed.
- **Separation of concerns** — extraction/loading (Python), transformation (dbt), validation (Great Expectations), and orchestration (Airflow) are cleanly decoupled.

## Results

- **2,964,624** trips modeled into a queryable star schema in Snowflake
- Automated data-quality gate catching **177K+** problematic rows before transformation
- Full column-level lineage via `dbt docs`
- One-command orchestrated run via Airflow

## Roadmap

- Incremental dbt models (append new months instead of full refresh)
- dbt tests + Great Expectations in CI (GitHub Actions)
- Deduplication and quarantine tables for the flagged rows
- Clustering keys in Snowflake for query performance
- Parameterize the DAG by date range

## License

Released under the MIT License. See [LICENSE](LICENSE).

## Author

**Mallikarjun Reddy Banelli**
[GitHub](https://github.com/MallikarjunReddyBanelli) · [LinkedIn](https://www.linkedin.com/in/your-handle)
