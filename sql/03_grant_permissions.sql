GRANT CONNECT ON DATABASE urban_data TO etl_user;

GRANT USAGE ON SCHEMA weather TO etl_user;

GRANT SELECT, INSERT, UPDATE
ON TABLE weather.hourly_forecast
TO etl_user;