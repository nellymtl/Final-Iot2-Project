# Smart Greenhouse Project

## 1. Introduction
The Smart Greenhouse is an automated monitoring and control system designed to maintain suitable growing conditions for plants.
The system uses a Raspberry Pi to collect soil moisture and temperature measurements. Based on these measurements, it automatically controls a water pump and ventilation fan.
The project also includes a REST API protected by an API key, configurable environment variables, and a systemd service for automatic startup.

## 2. Solution Overview
The Raspberry Pi is the main controller. It reads sensor values through the MCP3008 analog-to-digital converter, evaluates the environmental conditions, and controls the pump and fan.
### 2.1 Project Architecture 
![Project Architecture](Docs/Screenshots/projet.jpg)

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

## 5. Screenshots of working features
### 5.1 Screenshot 1

![Screenshot 1](Docs/Screenshots/Screenshot%202026-12-04%20173324.png)

### 5.2 Screenshot 2

![Screenshot 2](Docs/Screenshots/Screenshot%202026-12-04%20173423.png)

### 5.3 Screenshot 3

![Screenshot 3](Docs/Screenshots/Screenshot%202026-12-04%20173731.png)

### 5.4 Screenshot 4

![Screenshot 4](Docs/Screenshots/Screenshot%202026-12-04%20174056.png)

### 5.5 Screenshot 5

![Screenshot 5](Docs/Screenshots/Screenshot%202026-12-04%20174616.png)

## 6. Troubleshooting and known limitations
*Sensor readings must be verified against known reference measurements.
*Soil moisture calibration values are provisional until tested with known dry and wet soil.
*Temperature readings should be compared against a reliable thermometer.
*Pump and fan operation must be physically verified.
*A successful API response confirms that the request was accepted, not necessarily that the physical pump operated correctly.
*The pump cooldown prevents repeated watering within the configured interval.
*The pump and fan require appropriate external power and driver circuits.
## 7. Security 
API authentication uses the X-API-Key header.
Private environment variables are stored outside the repository.
API keys, AWS credentials, and certificates must not be committed.
Actuators must be connected through appropriate driver circuits.
## 8. Git Workflow
The project follows Git Flow.
main: stable project version.
develop: integration branch.
feature/*: individual feature development.
Feature branches are merged into develop through pull requests reviewed and approved by a teammate.
Each team member should make meaningful commits documenting their contributions.
## 9. License and Credits
This project was developed as part of the Smart Greenhouse academic project.
All hardware, software, and external services are credited to their respective providers.
