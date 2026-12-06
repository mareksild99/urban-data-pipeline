# Urban Data Pipeline

A Python-based ETL project designed to collect, process, and store urban data from external APIs.

## Project Overview

The project aims to build an end-to-end data pipeline using modern Data Engineering tools and best practices.

The initial data source is the Open-Meteo API, providing hourly weather forecasts for Warsaw, Poland.

## Current Features

- REST API integration
- Parameterized HTTP requests
- Raw JSON data storage
- UTC-based file naming
- Append-only raw data layer
- Modular Python functions
- HTTP exception handling
- Structured logging
- Request timeout handling

## Technology Stack

- Python 3.12
- Requests
- Git
- JSON

## Project Structure

```
urban-data-pipeline/
├── src/
│   └── extract/
│       └── weather.py
├── data/
│   └── raw/
├── tests/
├── .gitignore
├── requirements.txt
└── README.md
```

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
pip install -r requirements.txt
```

## Usage

```powershell
python src/extract/weather.py
```

Raw weather data is stored locally in the `data/raw/` directory.

## Roadmap

- [x] Project setup
- [x] Weather data extraction
- [x] Raw data storage
- [x] Exception handling and logging
- [ ] Data transformation
- [ ] Data quality validation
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