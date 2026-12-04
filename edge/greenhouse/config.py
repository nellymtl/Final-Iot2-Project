
import os
from dataclasses import dataclass


def load_env_file(path="/etc/greenhouse/greenhouse.env"):
    if not os.path.exists(path):
        return

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")

            if key:
                os.environ.setdefault(key, value)


@dataclass
class GreenhouseConfig:
    device_id: str
    moisture_channel: int
    temp_channel: int

    series_resistor: float
    nominal_resistance: float
    beta: float

    dry_value: float
    wet_value: float

    pump_pin: int
    buzzer_pin: int
    fan_forward_pin: int
    fan_backward_pin: int

    pump_cooldown_s: float
    cycle_interval_s: float

    api_host: str
    api_port: int
    api_key: str

    weather_city: str

    aws_endpoint: str
    aws_cert: str
    aws_key: str
    aws_root_ca: str
    mqtt_port: int
    mqtt_topic_prefix: str

    @classmethod
    def from_env(cls):
        load_env_file()

        return cls(
            device_id=os.getenv("DEVICE_ID", "greenhouse-001"),

            moisture_channel=int(os.getenv("MOISTURE_CHANNEL", "0")),
            temp_channel=int(os.getenv("TEMP_CHANNEL", "1")),

            series_resistor=float(os.getenv("SERIES_RESISTOR", "10000")),
            nominal_resistance=float(os.getenv("NOMINAL_RESISTANCE", "10000")),
            beta=float(os.getenv("THERMISTOR_BETA", "3950")),

            dry_value=float(os.getenv("DRY_VALUE", "0.65")),
            wet_value=float(os.getenv("WET_VALUE", "0.30")),

            pump_pin=int(os.getenv("PUMP_PIN", "26")),
            buzzer_pin=int(os.getenv("BUZZER_PIN", "19")),
            fan_forward_pin=int(os.getenv("FAN_FORWARD_PIN", "23")),
            fan_backward_pin=int(os.getenv("FAN_BACKWARD_PIN", "24")),

            pump_cooldown_s=float(os.getenv("PUMP_COOLDOWN_S", "60")),
            cycle_interval_s=float(os.getenv("CYCLE_INTERVAL_S", "5")),

            api_host=os.getenv("API_HOST", "0.0.0.0"),
            api_port=int(os.getenv("API_PORT", "8080")),
            api_key=os.getenv("API_KEY", ""),

            weather_city=os.getenv("WEATHER_CITY", "Sherbrooke,QC,CA"),

            aws_endpoint=os.getenv("AWS_ENDPOINT", ""),
            aws_cert=os.getenv("AWS_CERT", ""),
            aws_key=os.getenv("AWS_KEY", ""),
            aws_root_ca=os.getenv("AWS_ROOT_CA", ""),
            mqtt_port=int(os.getenv("MQTT_PORT", "8883")),
            mqtt_topic_prefix=os.getenv("MQTT_TOPIC_PREFIX", "greenhouse"),
        )
