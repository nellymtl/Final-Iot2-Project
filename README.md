# Smart Greenhouse Project

## 1. Introduction
The Smart Greenhouse is an automated monitoring and control system designed to maintain suitable growing conditions for plants.
The system uses a Raspberry Pi to collect soil moisture and temperature measurements. Based on these measurements, it automatically controls a water pump and ventilation fan.
The project also includes a REST API protected by an API key, configurable environment variables, and a systemd service for automatic startup.

## 2. Solution Overview
The Raspberry Pi is the main controller. It reads sensor values through the MCP3008 analog-to-digital converter, evaluates the environmental conditions, and controls the pump and fan.
### 2.1 Project Architecture 
![Project Architecture](Docs/Screenshots/project.jpg)

### 2.2 Grafana Dashboard Mockup
![Grafana](Docs/Screenshots/20261123_124005.jpg)
![Grafana](Docs/Screenshots/20261123_124114.jpg)
![Grafana](image.jpg)
## 3. List of Components

### 3.1 Hardware

| Component | Quantity | Purpose |
|---|---:|---|
| Raspberry Pi | 1 | Main controller of the greenhouse |
| MCP3008 ADC | 1 | Converts analog sensor readings into digital values |
| Soil Moisture Sensor | 1 | Measures the moisture level in the soil |
| Temperature Sensor | 1 | Measures the greenhouse temperature |
| 5V Relay Module | 1 | Controls the water pump and ventilation fan |
| Mini Water Pump | 1 | Pumps water from the reservoir to the plant |
| Ventilation Fan | 1 | Provides airflow and helps regulate temperature |
| Water Reservoir | 1 | Stores water for automatic irrigation |
| Water Tubing | 1 | Transports water from the pump to the plant |
| Greenhouse Enclosure | 1 | Provides a protected environment for the plant |
| Plant and Soil | 1 | Represents the growing environment |
| Electronics Enclosure | 1 | Protects the Raspberry Pi, MCP3008 and relay |
| Breadboard | 1 | Used for prototyping electrical connections |
| Jumper Wires | 1 set | Connects sensors and electronic components |
| Power Supply | As required | Provides power to the Raspberry Pi and actuators |

### 3.2 Services

| Component | Purpose |
|---|---|
| Raspberry Pi OS | Operating system for the Raspberry Pi |
| Python | Programming language for the controller |
| GPIO Zero | Controls Raspberry Pi GPIO pins |
| AWS IoT Core | Receives sensor data securely |
| Amazon S3 | Stores raw and processed data |
| AWS Glue | Processes greenhouse data |
| Amazon Athena | Queries historical greenhouse data |
| Amazon EC2 | Hosts the Grafana dashboard |
| Grafana | Displays sensor readings, alarms and system status |
| CloudFormation | Automatically creates AWS resources |
### 3.3 Acounts

- GitHub account
- AWS Academy / AWS account
- Grafana access

## 4. Implementation

### 4.1 Project Structure & Hardware Wiring
#### MCP3008 Connections

| MCP3008 Pin | Raspberry Pi Connection |
|---|---|
| VDD | 3.3V |
| VREF | 3.3V |
| AGND | GND |
| DGND | GND |
| CLK | GPIO11 |
| DOUT | GPIO9 |
| DIN | GPIO10 |
| CS | GPIO8 |

#### Sensor Connections

| Sensor | MCP3008 Channel |
|---|---|
| Soil Moisture Sensor | CH0 |
| Temperature Sensor | CH1 |

#### Actuator Connections

| Component | GPIO Pin |
|---|---|
| Water Pump | GPIO26 |
| Buzzer | GPIO19 |
| Fan Forward | GPIO23 |
| Fan Backward | GPIO24 |

#### Project Structure
The Raspberry Pi application is organized inside `edge/greenhouse/`:

```text
edge/
└── greenhouse/
    ├── __init__.py
    ├── main.py
    ├── config.py
    ├── sensors.py
    ├── actuators.py
    ├── decision.py
    ├── weather.py
    ├── mqtt_client.py
    ├── api.py
    ├── alarms.py
    └── test_decision.py
```

### 4.2 Configuration Notes
The application uses environment variables stored in:

`/etc/greenhouse/greenhouse.env`
```env
API_KEY=your_private_api_key
MOISTURE_CHANNEL=0
TEMP_CHANNEL=1
DRY_VALUE=0.999
WET_VALUE=0.861
PUMP_PIN=26
BUZZER_PIN=19
FAN_FORWARD_PIN=23
FAN_BACKWARD_PIN=24
```

## 5. AWS Cloud Deployment

The per-device AWS stack is defined in [`edge/greenhouse/greenhouse-stack.yaml`](edge/greenhouse/greenhouse-stack.yaml). Deploy it with a unique `DeviceId` (for example, `gh-001`) and a non-default `GrafanaAdminPassword`. The password parameter is marked `NoEcho`. The stack provisions the IoT rules, storage buckets, Glue job and trigger, and Grafana EC2 instance.

### 5.1 Secure MQTT and IoT rules

The edge publisher uses mutual TLS on port `8883` when the endpoint, device certificate, private key, and root CA are configured. Its MQTT client ID is the `DeviceId`. By default, it publishes one telemetry message every five seconds to `greenhouse/<DeviceId>/telemetry`; the message includes sensor readings and the pump/fan decisions.

The device IoT policy grants connect access only for that client ID and publish access only to the device's telemetry and status topics. The Grafana IoT policy is subscribe/receive-only for the `realtime` and `status` topics.

The two enabled IoT rules are:

* `gh_<DeviceId>_raw_to_s3` stores incoming telemetry as JSON, partitioned by year, month, and day:

  ```sql
  SELECT *,
    parse_time('yyyy', timestamp()) AS year,
    parse_time('MM', timestamp()) AS month,
    parse_time('dd', timestamp()) AS day
  FROM 'greenhouse/<DeviceId>/telemetry'
  ```

  The S3 object key is `raw/telemetry/year=<year>/month=<month>/day=<day>/<uuid>.json`.

* `gh_<DeviceId>_realtime` republishes each telemetry message to the `realtime` topic for live consumers:

  ```sql
  SELECT *
  FROM 'greenhouse/<DeviceId>/telemetry'
  ```

### 5.2 S3, Glue, and Athena

The template creates three S3 buckets, each with all four S3 Block Public Access settings enabled:

| Purpose | Bucket name |
|---|---|
| Raw telemetry | `<DeviceId>-greenhouse-raw-<account>-<region>` |
| Curated telemetry | `<DeviceId>-greenhouse-curated-<account>-<region>` |
| Athena query results | `<DeviceId>-greenhouse-athena-<account>-<region>` |

The Glue job is named `<DeviceId>-telemetry-etl`. It reads raw telemetry from `raw/telemetry/` and writes curated output to `curated/telemetry/`. Its script location is configured as `s3://<curated-bucket>/scripts/etl_telemetry.py`; upload the ETL script there before starting the job. The job can be started on demand from the Glue console. The template also enables a daily `00:00 UTC` Glue trigger when the stack is created.

The Athena console screenshot below shows a successful query against the curated `greenhouse_db.telemetry` table. Example query:

```sql
SELECT device_id, ts, temperature_c, soil_moisture_pct, event_date
FROM greenhouse_db.telemetry
WHERE device_id = 'GH-001'
ORDER BY ts DESC
LIMIT 10;
```

### 5.3 Alarm state logic

`edge/greenhouse/alarms.py` emits alarm events only on state changes: `TEMP_HIGH_RAISED` at or above 27 C and `TEMP_HIGH_CLEARED` at or below 25 C; `SOIL_LOW_RAISED` below 25% moisture and `SOIL_LOW_CLEARED` at or above 30%. This state manager is not currently called by `main.py`, and the CloudFormation template does not create AWS alarms, so these transitions are not yet part of the running cloud deployment.

### 5.4 Grafana

The stack provisions Grafana on EC2 and installs the MQTT and Athena data-source plugins. Use the `GrafanaUrl` stack output to open Grafana and sign in with the configured admin password. The supplied screenshot shows the Greenhouse Telemetry table panel querying the Athena data source. For the realtime admin as a username and GreenHouse2026!

### 5.5 Cloud deployment screenshots

**Athena query results on curated telemetry**

![Athena query results](Docs/Screenshots/cloud-athena-query.png)

**Glue job run**

![Glue job run](Docs/Screenshots/cloud-glue-run.png)

**S3 buckets**

![S3 buckets](Docs/Screenshots/cloud-s3-buckets.png)

**Grafana telemetry dashboard**

![Grafana telemetry dashboard](Docs/Screenshots/cloud-grafana-dashboard.png)

## 6. Screenshots of working edge features
### 6.1 Screenshot 1

![Screenshot 1](Docs/Screenshots/Screenshot%202026-12-04%20173324.png)

### 6.2 Screenshot 2

![Screenshot 2](Docs/Screenshots/Screenshot%202026-12-04%20173423.png)

### 6.3 Screenshot 3

![Screenshot 3](Docs/Screenshots/Screenshot%202026-12-04%20173731.png)

### 6.4 Screenshot 4

![Screenshot 4](Docs/Screenshots/Screenshot%202026-12-04%20174056.png)

### 6.5 Screenshot 5

![Screenshot 5](Docs/Screenshots/Screenshot%202026-12-04%20174616.png)

## 7. Troubleshooting and known limitations
*Sensor readings must be verified against known reference measurements.
*Soil moisture calibration values are provisional until tested with known dry and wet soil.
*Temperature readings should be compared against a reliable thermometer.
*Pump and fan operation must be physically verified.
*A successful API response confirms that the request was accepted, not necessarily that the physical pump operated correctly.
*The pump cooldown prevents repeated watering within the configured interval.
*The pump and fan require appropriate external power and driver circuits.
## 8. Security
API authentication uses the X-API-Key header.
Private environment variables are stored outside the repository.
API keys, AWS credentials, and certificates must not be committed.
Actuators must be connected through appropriate driver circuits.
## 9. Git Workflow
The project follows Git Flow.
main: stable project version.
develop: integration branch.
feature/*: individual feature development.
Feature branches are merged into develop through pull requests reviewed and approved by a teammate.
For the D3 delivery, merge a `release/*` branch into `main` and tag the release `D3`.
Each team member should author at least one merged pull request after D2.
## 10. License and Credits
This project was developed as part of the Smart Greenhouse academic project.
All hardware, software, and external services are credited to their respective providers.
