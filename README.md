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
Load (PostgreSQL - planned)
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

## Deduplication Strategy

The processed dataset retains the latest available forecast
for each combination of:

- forecast_time
- latitude
- longitude

The latest record is selected using the extracted_at timestamp.

Historical forecast versions are preserved in the raw layer.

## Storage Strategy

| Layer | Format | Write Strategy |
|-------|--------|----------------|
| Raw | JSON | Append-only |
| Processed | Parquet | Overwrite |
| Database | PostgreSQL | Planned |

## Technology Stack

- Python 3.12
- Requests
- Pandas
- PyArrow
- JSON
- Apache Parquet
- Git and GitHub

## Project Structure

```text
urban-data-pipeline/
|-- src/
|   |-- extract/
|   |   `-- weather.py
|   `-- transform/
|       `-- weather.py
|-- data/
|   |-- raw/
|   `-- processed/
|-- tests/
|-- .gitignore
|-- requirements.txt
`-- README.md
```

Generated data and virtual environments are excluded
from version control.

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

## Usage

### Step 1: Extract weather data

```powershell
python src/extract/weather.py
```

Raw data is stored in `data/raw/`.

### Step 2: Transform weather data

```powershell
python src/transform/weather.py
```

Processed data is stored in:

`data/processed/weather_latest.parquet`

## Testing

The following manual tests have been completed:

- Module import without pipeline execution
- Parquet write and read verification
- Data type preservation
- Business key uniqueness
- Rejection of invalid humidity values
- Idempotency verification on unchanged raw input

Automated tests will be added in a later development stage.

## Roadmap

- [x] Project setup
- [x] Weather data extraction
- [x] Raw data storage
- [x] Exception handling and logging
- [x] Data transformation
- [x] Data quality validation
- [x] Deduplication
- [x] Parquet storage
- [x] Manual pipeline testing
- [ ] PostgreSQL integration
- [ ] Docker containerization
- [ ] Apache Airflow orchestration
- [ ] Automated testing
- [ ] CI/CD
- [ ] Cloud deployment

## Data Source

Open-Meteo API: https://open-meteo.com/

## Project Status

Work in progress.

Extract and Transform modules implemented.
PostgreSQL integration is the next development stage.