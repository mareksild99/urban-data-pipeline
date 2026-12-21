CREATE TABLE IF NOT EXISTS weather.hourly_forecast (
      forecast_time TIMESTAMPTZ NOT NULL
    , temperature_c DOUBLE PRECISION
    , humidity_pct SMALLINT
    , precipitation_mm DOUBLE PRECISION
    , wind_speed_kmh DOUBLE PRECISION
    , surface_pressure_hpa DOUBLE PRECISION
    , latitude NUMERIC(9,6) NOT NULL
    , longitude NUMERIC(9,6) NOT NULL
    , timezone TEXT NOT NULL
    , source_file TEXT NOT NULL
    , extracted_at TIMESTAMPTZ NOT NULL

    , CONSTRAINT pk_weather
        PRIMARY KEY (forecast_time, latitude, longitude)

    , CONSTRAINT chk_humidity
        CHECK (humidity_pct BETWEEN 0 AND 100)
    , CONSTRAINT chk_temperature
        CHECK (temperature_c BETWEEN -100 AND 60)
    , CONSTRAINT chk_precipitation
        CHECK (precipitation_mm BETWEEN 0 AND 1000)
    , CONSTRAINT chk_windspeed
        CHECK (wind_speed_kmh BETWEEN 0 AND 500)
    , CONSTRAINT chk_surfacepressure
        CHECK (surface_pressure_hpa BETWEEN 500 AND 1500)
    , CONSTRAINT chk_latitude
        CHECK (latitude BETWEEN -90 AND 90)
    , CONSTRAINT chk_longitude
        CHECK (longitude BETWEEN -180 AND 180)
);