from pathlib import Path
import json
import logging
import pandas as pd

logger = logging.getLogger(__name__)

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parents[2] / "data" / "processed"

def load_raw_data() -> pd.DataFrame:

    files = sorted(RAW_DIR.glob("weather_*.json"))

    if not files:
        raise FileNotFoundError(f"No raw weather data files found in {RAW_DIR}")

    dataframes = []

    for file_path in files:

        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        df = pd.DataFrame(data["hourly"])

        df["latitude"] = data["latitude"]
        df["longitude"] = data["longitude"]
        df["timezone"] = data["timezone"]

        df["source_file"] = file_path.name

        df["extracted_at"] = pd.to_datetime(
            file_path.stem.removeprefix("weather_"),
            format="%Y%m%d_%H%M%S_%f",
            utc=True
        )

        dataframes.append(df)

        logger.info(f"Processed file: {file_path.name} | Rows: {len(df)}")

    return pd.concat(dataframes, ignore_index=True)


def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    
    df = df.rename(columns={
        "time": "forecast_time",
        "temperature_2m": "temperature_c",
        "relative_humidity_2m": "humidity_pct",
        "precipitation": "precipitation_mm",
        "wind_speed_10m": "wind_speed_kmh",
        "surface_pressure": "surface_pressure_hpa"
    })

    df["forecast_time"] = pd.to_datetime(
        df["forecast_time"], 
        errors="raise"
    )

    df["forecast_time"] = (
        df["forecast_time"]
        .dt.tz_localize("Europe/Warsaw")
        .dt.tz_convert("UTC")
    )

    df["humidity_pct"] = df["humidity_pct"].astype("Int64")

    return df


def validate_data(df: pd.DataFrame) -> None:

    validation_rules = {
        "humidity_pct": (0, 100),
        "temperature_c": (-100, 60),
        "precipitation_mm": (0, 1000),
        "wind_speed_kmh": (0, 500),
        "surface_pressure_hpa": (500, 1500),
        "latitude": (-90, 90),
        "longitude": (-180, 180)
    }

    for column, (min_value, max_value) in validation_rules.items():
        
        invalid_rows = df[
            (df[column] < min_value) |
            (df[column] > max_value)
        ]

        if not invalid_rows.empty:
            raise ValueError(
                f"Invalid {column} values detected."
            )
    
        logger.info(f"{column} validation passed.")


    null_counts = df.isna().sum()

    logger.info("Missing values per column:\n%s", null_counts)

    if null_counts.sum() > 0:
        logger.warning("Missing values detected in dataset.")

    required_columns = [
        "forecast_time",
        "latitude",
        "longitude",
        "extracted_at",
        "source_file",
        "timezone"
    ]

    if df[required_columns].isna().any().any():
        raise ValueError(
            "Missing values detected in required columns."
        )

    logger.info("Required columns validation passed.")


def deduplicate_data(df: pd.DataFrame) -> pd.DataFrame:

    rows_before = len(df)

    business_key = [
        "forecast_time",
        "latitude",
        "longitude"
    ]

    df = (
        df
        .sort_values("extracted_at", ascending=False)
        .drop_duplicates(subset=business_key, keep="first")
        .sort_values("forecast_time")
        .reset_index(drop=True)
    )

    rows_after = len(df)

    logger.info(f"Rows before deduplication: {rows_before}")
    logger.info(f"Rows after deduplication: {rows_after}")
    logger.info(f"Older forecast versions removed: {rows_before - rows_after}")

    return df



def save_processed_data(df: pd.DataFrame) -> Path:

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_path = PROCESSED_DIR / "weather_latest.parquet"

    df.to_parquet(
        output_path,
        engine="pyarrow",
        index=False,
        compression="snappy"
    )

    return output_path


def main() -> None:

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    logger.info("Weather data transformation pipeline started.")

    df = load_raw_data()
    df = transform_data(df)

    validate_data(df)

    df = deduplicate_data(df)

    output_path = save_processed_data(df)

    logger.info(f"Processed data saved to: {output_path}")
    logger.info(f"Final dataset shape: {df.shape}")
    logger.info("Weather data transformation pipeline completed successfully.")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        logger.exception("Weather data transformation pipeline failed")
        raise

