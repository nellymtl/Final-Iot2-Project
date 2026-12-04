
from datetime import datetime, timezone
from time import monotonic, sleep

from actuators import ActuatorController
from api import start_api_thread
from config import GreenhouseConfig
from decision import decide_actions
from mqtt_client import TelemetryPublisher
from sensors import SensorReader
from weather import get_outdoor_temperature


def run() -> None:
    cfg = GreenhouseConfig.from_env()

    if not cfg.api_key:
        raise RuntimeError(
            "API_KEY must be configured in your environment."
        )

    sensors = None
    actuators = None
    publisher = None

    try:
        # ---------------------------------
        # 1. Initialize sensors
        # ---------------------------------
        sensors = SensorReader(
            moisture_channel=cfg.moisture_channel,
            temp_channel=cfg.temp_channel,
            series_resistor=cfg.series_resistor,
            nominal_resistance=cfg.nominal_resistance,
            beta=cfg.beta,
            dry_value=cfg.dry_value,
            wet_value=cfg.wet_value,
        )

        # ---------------------------------
        # 2. Initialize actuators
        # ---------------------------------
        actuators = ActuatorController(
            pump_pin=cfg.pump_pin,
            buzzer_pin=cfg.buzzer_pin,
            fan_forward_pin=cfg.fan_forward_pin,
            fan_backward_pin=cfg.fan_backward_pin,
        )

        # ---------------------------------
        # 3. Initialize MQTT publisher
        # ---------------------------------
        publisher = TelemetryPublisher(
            device_id=cfg.device_id,
            endpoint=cfg.aws_endpoint,
            cert_path=cfg.aws_cert,
            key_path=cfg.aws_key,
            root_ca_path=cfg.aws_root_ca,
            port=cfg.mqtt_port,
            topic_prefix=cfg.mqtt_topic_prefix,
        )

        # ---------------------------------
        # 4. Start REST API
        # ---------------------------------
        start_api_thread(
            actuators=actuators,
            host=cfg.api_host,
            port=cfg.api_port,
            api_key=cfg.api_key,
        )

        last_pump_monotonic = None

        print("\nSMART GREENHOUSE STARTED")
        print("------------------------")
        print(f"Device ID: {cfg.device_id}")
        print(f"API port: {cfg.api_port}")
        print(f"Reading interval: {cfg.cycle_interval_s}s")
        print("Press CTRL+C to stop.")

        # ---------------------------------
        # 5. Main monitoring loop
        # ---------------------------------
        while True:
            cycle_start = monotonic()

            # Read physical sensors
            moisture = sensors.get_moisture()
            temperature = sensors.get_temperature()

            now = monotonic()

            # Make pump and fan decisions
            decision = decide_actions(
                soil_moisture=moisture,
                temperature_c=temperature,
                last_pump_monotonic=last_pump_monotonic,
                now_monotonic=now,
                pump_cooldown_s=cfg.pump_cooldown_s,
            )

            # ---------------------------------
            # 6. Display sensor readings
            # ---------------------------------
            print("\n================================")
            print("       SMART GREENHOUSE")
            print("================================")

            print(f"Soil moisture: {moisture:.1f}%")

            if temperature is None:
                print("Temperature: SENSOR ERROR")
            else:
                print(f"Temperature: {temperature:.1f} C")

            print("--------------------------------")
            print(
                f"Pump decision: {decision.pump_reason} "
                f"({decision.pump_seconds}s)"
            )
            print(
                f"Fan decision: {decision.fan_reason} "
                f"({decision.fan_seconds}s)"
            )

            # ---------------------------------
            # 7. Control water pump
            # ---------------------------------
            if decision.pump_seconds > 0:
                started = actuators.water_async(
                    decision.pump_seconds
                )

                if started:
                    last_pump_monotonic = monotonic()
                    print(
                        f"[ACTION] Pump started: "
                        f"{decision.pump_reason}"
                    )
                else:
                    print(
                        "[ACTION] Pump not started: "
                        "another pump operation is active."
                    )
            else:
                print(
                    f"[ACTION] Pump remains OFF: "
                    f"{decision.pump_reason}"
                )

            # ---------------------------------
            # 8. Control fan
            # ---------------------------------
            if decision.fan_seconds > 0:
                started = actuators.run_fan_async(
                    decision.fan_seconds
                )

                if started:
                    print(
                        f"[ACTION] Fan started: "
                        f"{decision.fan_reason}"
                    )
                else:
                    print(
                        "[ACTION] Fan operation already active."
                    )
            else:
                actuators.stop_fan()
                print(
                    f"[ACTION] Fan remains OFF: "
                    f"{decision.fan_reason}"
                )

            # ---------------------------------
            # 9. Get outdoor temperature
            # ---------------------------------
            outdoor_temp = get_outdoor_temperature(
                cfg.weather_city
            )

            # ---------------------------------
            # 10. Prepare telemetry
            # ---------------------------------
            payload = {
                "deviceId": cfg.device_id,
                "ts": datetime.now(timezone.utc).isoformat(),
                "soil_moisture": round(moisture, 2),
                "temperature": (
                    round(temperature, 2)
                    if temperature is not None
                    else None
                ),
                "outdoor_temperature": outdoor_temp,
                "pump": actuators.is_pump_on,
                "fan": actuators.is_fan_on,
                "pump_seconds": decision.pump_seconds,
                "pump_reason": decision.pump_reason,
                "fan_seconds": decision.fan_seconds,
                "fan_reason": decision.fan_reason,
            }

            # ---------------------------------
            # 11. Publish telemetry
            # ---------------------------------
            publisher.publish_telemetry(payload)

            # ---------------------------------
            # 12. Wait for next reading
            # ---------------------------------
            elapsed = monotonic() - cycle_start

            remaining = max(
                0,
                cfg.cycle_interval_s - elapsed
            )

            print("--------------------------------")
            print(f"Cycle completed in {elapsed:.1f}s")
            print(f"Next reading in {remaining:.1f}s")
            print("================================")

            sleep(remaining)

    except KeyboardInterrupt:
        print("\nGreenhouse stopped by user.")

    finally:
        print("\nCleaning up greenhouse resources...")

        if sensors is not None:
            sensors.close()

        if actuators is not None:
            actuators.close()

        if publisher is not None:
            publisher.close()

        print("Greenhouse shutdown complete.")


if __name__ == "__main__":
    run()
