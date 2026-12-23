import os
import psycopg
import pandas as pd
import numpy as np
from dotenv import load_dotenv
from pathlib import Path

#import logging to log messages for debugging and monitoring purposes 
import logging

#Configure the logging settings, including the log level and format for log messages
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(message)s"
    )

#Create a logger object for this module, which can be used to log messages throughout the script
logger = logging.getLogger(__name__)

PROCESSED_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "weather_latest.parquet"
)

WEATHER_COLUMNS = [
    "forecast_time",
    "temperature_c",
    "humidity_pct",
    "precipitation_mm",
    "wind_speed_kmh",
    "surface_pressure_hpa",
    "latitude",
    "longitude",
    "timezone",
    "source_file",
    "extracted_at"
]


load_dotenv(Path(__file__).resolve().parents[2] / ".env")

def get_connection():
    return psycopg.connect(
        host = os.getenv("DB_HOST"),
        port = os.getenv("DB_PORT"),
        dbname = os.getenv("DB_NAME"),
        user = os.getenv("DB_USER"),
        password = os.getenv("DB_PASSWORD"),
        connect_timeout = 10
    )



def read_processed_data() -> pd.DataFrame:
    if not PROCESSED_FILE.exists():
        raise FileNotFoundError(
            f"Processed file not found: {PROCESSED_FILE}"
        )

    df = pd.read_parquet(PROCESSED_FILE)

    logger.info("Loaded %s rows from Parquet", len(df))

    return df


def convert_value(value):
    if pd.isna(value):
          return None

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if isinstance(value, np.generic):
        return value.item()

    return value 


def prepare_records(df: pd.DataFrame) -> list:
    records = []

    for row in df[WEATHER_COLUMNS].itertuples(index=False, name=None):
          values = tuple(convert_value(value) for value in row)
          records.append(values)

    logger.info("Prepared %s records for loading", len(records))

    return records




def insert_weather(conn, df: pd.DataFrame):
    query = """
        INSERT INTO weather.hourly_forecast (
            forecast_time
            , temperature_c
            , humidity_pct
            , precipitation_mm
            , wind_speed_kmh
            , surface_pressure_hpa
            , latitude
            , longitude
            , timezone
            , source_file
            , extracted_at
        )    
        VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) 
        ON CONFLICT (forecast_time, latitude, longitude)
        DO UPDATE SET
            temperature_c = EXCLUDED.temperature_c
            , humidity_pct = EXCLUDED.humidity_pct
            , precipitation_mm = EXCLUDED.precipitation_mm
            , wind_speed_kmh = EXCLUDED.wind_speed_kmh
            , surface_pressure_hpa = EXCLUDED.surface_pressure_hpa
            , timezone = EXCLUDED.timezone
            , source_file = EXCLUDED.source_file
            , extracted_at = EXCLUDED.extracted_at
        WHERE EXCLUDED.extracted_at > hourly_forecast.extracted_at
    """

    records = prepare_records(df)

    with conn.cursor() as cur:
        cur.executemany(query, records)

        logger.info(
            "Submitted: %s | Inserted or updated: %s", 
            len(records),
            cur.rowcount
        )



def main():
    logger.info("Weather data loading pipeline started.")

    try:
        df = read_processed_data()

        with get_connection() as conn:
            insert_weather(conn, df)

        logger.info("Weather data committed successfully.")

    except Exception:
        logger.exception("Weather data loading pipeline failed.")
        raise


if __name__ == "__main__":
     main()