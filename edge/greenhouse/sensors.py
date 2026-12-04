
import math
from gpiozero import MCP3008


class SensorReader:
    def __init__(
        self,
        moisture_channel=0,
        temp_channel=1,
        series_resistor=10000.0,
        nominal_resistance=10000.0,
        beta=3950.0,
        dry_value=0.999,
        wet_value=0.861,
    ):
        if dry_value == wet_value:
            raise ValueError("Dry and wet calibration values must differ.")

        self.moisture_sensor = MCP3008(channel=moisture_channel)
        self.temperature_sensor = MCP3008(channel=temp_channel)

        self.series_resistor = series_resistor
        self.nominal_resistance = nominal_resistance
        self.beta = beta
        self.dry_value = dry_value
        self.wet_value = wet_value

    def get_moisture(self):
        raw = self.moisture_sensor.value

        percentage = (
            (self.dry_value - raw)
            / (self.dry_value - self.wet_value)
        ) * 100

        result = round(max(0.0, min(100.0, percentage)), 1)

        print(
            f"[DEBUG] Moisture ADC: {raw:.4f} | "
            f"Moisture: {result}%"
        )

        return result

    def get_temperature(self):
        val = self.temperature_sensor.value

        print(f"[DEBUG] Temperature ADC: {val:.4f}")

        if val <= 0.001 or val >= 0.999:
            return None

        resistance = self.series_resistor * val / (1.0 - val)

        steinhart = (
            math.log(resistance / self.nominal_resistance) / self.beta
            + 1.0 / (25.0 + 273.15)
        )

        return round((1.0 / steinhart) - 273.15, 1)

    def close(self):
        self.moisture_sensor.close()
        self.temperature_sensor.close()
