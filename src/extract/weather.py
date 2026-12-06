#This script is designed to extract weather data from the Open-Meteo API and save it to a JSON file.

#import logging to log messages for debugging and monitoring purposes 
import logging

#Configure the logging settings, including the log level and format for log messages
logging.basicConfig(
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(message)s"
    )

#Create a logger object for this module, which can be used to log messages throughout the script
logger = logging.getLogger(__name__)


#import requests to send HTTP requests to external APIs
import requests

#import json to handle JSON data
import json

#import Path from pathlib to handle file paths
from pathlib import Path

#import datetime and timezone from datetime to handle timestamps
from datetime import datetime, timezone

# Define the URL for the Open-Meteo API
URL = "https://api.open-meteo.com/v1/forecast"

# Define the parameters for the API request, including latitude, longitude, hourly data fields, timezone, and forecast days
params = {
    "latitude": 52.1728,
    "longitude": 21.0264,
    "hourly": (
        "temperature_2m,"
#        "invalid_temperature,"
        "relative_humidity_2m,"
        "precipitation,"
        "wind_speed_10m,"
        "surface_pressure"
    ),
    "timezone": "Europe/Warsaw",
    "forecast_days": 1
}



# Define a function to extract weather data from the Open-Meteo API. 
# The function sends a GET request to the API with the specified parameters, checks for any HTTP errors, 
# and returns the JSON response as a dictionary.
def extract_weather() -> dict:
    try:
        logger.info("Starting weather data extraction.")

        response = requests.get(URL, params=params, timeout=30)
        response.raise_for_status()

        data = response.json()

        logger.info("Weather data extraction completed successfully.")

        return data

    except requests.exceptions.Timeout:
        logger.error("Request timed out. Please try again later.")
        raise

    except requests.exceptions.HTTPError as error:
        logger.error(f"HTTP error occurred: {error}")
        raise

    except requests.exceptions.RequestException as error:
        logger.error(f"An error occurred: {error}")
        raise

    
# Define a function to save the raw weather data to a JSON file.
# The function generates a timestamp for the filename, creates the output directory if it doesn't exist,   
# and writes the data to a JSON file with the generated filename. It returns the path to the saved file.
def save_raw_data(data: dict) -> Path:
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_dir = Path(__file__).resolve().parents[2] / "data" / "raw"

    output_dir.mkdir(parents=True, exist_ok=True)

    file_path = output_dir / f"weather_{timestamp}.json"

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)

    return file_path

# Define the main function that orchestrates the weather data extraction and saving process.
def main():
    #Log a message indicating the start of the weather data extraction and saving process.
    logger.info("Starting the weather data extraction and saving process.")
    
    # Call the extract_weather function to retrieve the weather data and store it in the variable 'data'.
    data = extract_weather()
    
    # Call the save_raw_data function to save the data to a JSON file and store the file path in the variable 'file_path'.
    file_path = save_raw_data(data)
        
    # Print a message indicating that the data has been successfully saved, along with the file path where it was saved.
    logger.info(f"Data successfully saved to: {file_path}")
    logger.info("Weather data extraction and saving process completed successfully.")

# Check if the script is being run directly (not imported as a module) 
# and call the main function to execute the weather data extraction and saving process.
if __name__ == "__main__":
    main()

