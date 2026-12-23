# Urban Data Pipeline

A Python-based ETL project designed to collect, process,
and store urban data from external APIs.

## Project Overview

The project aims to build an end-to-end data pipeline
using modern Data Engineering tools and best practices.

The initial data source is the Open-Meteo API, providing
hourly weather forecasts for Warsaw, Poland.

## Architecture

```text
Open-Meteo API
      |
      v
Extract (Python / Requests)
      |
      v
Raw Layer (JSON)
      |
      v
Transform (Python / Pandas)
      |
      v
Processed Layer (Parquet)
      |
      v
Load (Python / Psycopg)
      |
      v
PostgreSQL Database
```

## Current Features

### Extract

- REST API integration
- Parameterized HTTP requests
- Request timeout handling
- HTTP exception handling
- Append-only raw JSON storage
- UTC-based file naming
- Modular Python functions
- Structured logging

### Transform

- Processing multiple raw JSON files
- JSON-to-DataFrame conversion
- Schema standardization
- Data type conversion
- Timezone normalization to UTC
- Extraction metadata and data lineage
- Data quality validation
- Missing value detection
- Business key-based deduplication
- Parquet storage with Snappy compression
- Structured logging and fail-fast error handling

### Load

- PostgreSQL integration
- Environment-based database configuration
- Parameterized SQL queries
- Batch loading using executemany()
- Idempotent UPSERT operations
- Protection against outdated forecast updates
- Transaction management and rollback
- Database-level data quality constraints
- Dedicated database user with restricted permissions
- Structured logging and exception handling

### Pipeline Integration

- Single entry point for end-to-end ETL execution
- Sequential execution of pipeline stages
- Exception propagation and fail-fast behavior
- Reusable and independently executable modules

## Data Quality

The transformation pipeline validates:

- Temperature ranges
- Relative humidity ranges
- Precipitation ranges
- Wind speed ranges
- Surface pressure ranges
- Geographic coordinates
- Required column completeness

Missing weather values are allowed and reported.
Missing values in required columns cause the pipeline to fail.

Additional PostgreSQL constraints enforce data integrity:

- PRIMARY KEY
- NOT NULL constraints
- CHECK constraints

Database-level validation provides an additional layer
of protection against invalid data.

## Deduplication Strategy

The processed dataset retains the latest available forecast
for each combination of:

- forecast_time
- latitude
- longitude

The latest record is selected using the extracted_at timestamp.

Historical forecast versions are preserved in the raw layer,
allowing data to be reprocessed if transformation logic changes.

## Database Loading Strategy

Weather data is loaded into the PostgreSQL table:

`weather.hourly_forecast`

The pipeline uses PostgreSQL's INSERT ON CONFLICT DO UPDATE
mechanism to perform UPSERT operations.

- New business keys are inserted.
- Existing records are updated only when the incoming
  extracted_at timestamp is newer.
- Older forecast versions are ignored.
- Records with identical extraction timestamps remain unchanged.

All records submitted during a loading operation are processed
within a single transaction.

If an error occurs, the transaction is rolled back.

## Storage Strategy

| Layer | Format | Write Strategy |
|-------|--------|----------------|
| Raw | JSON | Append-only |
| Processed | Parquet | Overwrite |
| Database | PostgreSQL | UPSERT |

## Technology Stack

- Python 3.12
- Requests
- Pandas
- NumPy
- PyArrow
- JSON
- Apache Parquet
- PostgreSQL
- Psycopg 3
- Python-dotenv
- Git and GitHub

## Project Structure

```text
urban-data-pipeline/
|-- src/
|   |-- extract/
|   |   `-- weather.py
|   |-- transform/
|   |   `-- weather.py
|   `-- load/
|       `-- weather.py
|-- sql/
|   |-- 01_create_schema.sql
|   |-- 02_create_tables.sql
|   `-- 03_grant_permissions.sql
|-- data/
|   |-- raw/
|   `-- processed/
|-- tests/
|-- .env.example
|-- .gitignore
|-- requirements.txt
|-- run_pipeline.py
`-- README.md
```

Generated data, virtual environments, local configuration
and credentials are excluded from version control.

## Installation

Create a virtual environment:

```powershell
py -3.12 -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Database Setup

1. Install PostgreSQL.
2. Create a PostgreSQL database named `urban_data`.
3. Create a dedicated login role named `etl_user`.
4. Connect to `urban_data` as a database administrator.
5. Execute the SQL scripts in the `sql/` directory
   in numerical order.
6. Copy `.env.example` to `.env`.

```powershell
Copy-Item .env.example .env
```

Configure the database connection parameters:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=urban_data
DB_USER=etl_user
DB_PASSWORD=
```

Set the database password in the local `.env` file.

Never commit the `.env` file to version control.

The ETL user is granted only the database and table
permissions required to perform loading operations.

## Usage

### Extraction

```powershell
python src/extract/weather.py
```

Raw API responses are stored in:

`data/raw/`

### Transformation

```powershell
python src/transform/weather.py
```

Processed data is stored in:

`data/processed/weather_latest.parquet`

### Loading

```powershell
python src/load/weather.py
```

Processed weather data is loaded into:

`weather.hourly_forecast`

### Running the Complete Pipeline

```powershell
python run_pipeline.py
```

The pipeline executes the following stages sequentially:

1. Extract weather forecasts from the Open-Meteo API.
2. Archive raw JSON responses.
3. Transform and validate the collected data.
4. Deduplicate forecast records.
5. Save the processed dataset in Parquet format.
6. Load the latest forecast versions into PostgreSQL.

If any stage fails, subsequent stages are not executed.

## Testing

The following manual tests have been completed:

- Module import without pipeline execution
- Parquet write and read verification
- Data type preservation
- Business key uniqueness
- Rejection of invalid humidity values
- Idempotency verification on unchanged raw input
- PostgreSQL connectivity verification
- End-to-end pipeline execution
- Idempotent database loading
- Repeated pipeline execution
- Database constraint violation testing
- Transaction rollback verification
- Database-level data quality verification

Automated tests will be added in a later development stage.

## Security

The project implements the following security practices:

- Database credentials stored outside the source code
- Local secrets excluded from Git
- Dedicated database user
- Principle of least privilege
- Parameterized SQL statements
- Database-level data validation

## Roadmap

- [x] Project setup
- [x] Weather data extraction
- [x] Raw data storage
- [x] Exception handling and logging
- [x] Data transformation
- [x] Data quality validation
- [x] Deduplication
- [x] Parquet storage
- [x] PostgreSQL integration
- [x] Idempotent database loading
- [x] End-to-end ETL pipeline
- [x] Manual pipeline testing
- [ ] Docker containerization
- [ ] Apache Airflow orchestration
- [ ] Automated testing
- [ ] CI/CD
- [ ] Cloud deployment

## Data Source

Open-Meteo API: https://open-meteo.com/

## Project Status

Work in progress.

The end-to-end ETL pipeline is implemented and operational,
including extraction, transformation, data quality validation
and idempotent PostgreSQL loading.

The next development stage is Docker containerization.