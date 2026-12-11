-- 1. Create External Table over Curated Parquet
CREATE EXTERNAL TABLE IF NOT EXISTS telemetry_curated (
  device_id string,
  ts string,
  soil_moisture double,
  temperature double,
  outdoor_temperature double,
  pump boolean,
  fan boolean,
  pump_seconds int,
  pump_reason string,
  fan_seconds int,
  fan_reason string
)
PARTITIONED BY (year string, month string, day string)
STORED AS PARQUET
LOCATION 's3://gh-greenhouse-001-curated-<YOUR_ACCOUNT_ID>/curated/telemetry/';

MSCK REPAIR TABLE telemetry_curated;

-- 2. Hourly Averages (for Grafana History Panel)
SELECT
  date_trunc('hour', from_iso8601_timestamp(ts)) AS hour_bucket,
  AVG(temperature) AS avg_temp_c,
  AVG(soil_moisture) AS avg_soil_moisture_pct
FROM telemetry_curated
GROUP BY 1
ORDER BY 1 DESC;

-- 3. Daily Actuator Seconds & Data Completeness (vs 17,280 expected messages/day)
SELECT
  year, month, day,
  SUM(pump_seconds) AS total_pump_seconds,
  SUM(fan_seconds) AS total_fan_seconds,
  COUNT(*) AS message_count,
  ROUND((COUNT(*) * 100.0) / 17280.0, 2) AS completeness_pct
FROM telemetry_curated
GROUP BY year, month, day
ORDER BY year DESC, month DESC, day DESC;
