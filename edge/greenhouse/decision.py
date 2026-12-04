
from dataclasses import dataclass


@dataclass
class ControlDecision:
    pump_seconds: int
    fan_seconds: int
    pump_reason: str
    fan_reason: str


def decide_actions(
    soil_moisture,
    temperature_c,
    last_pump_monotonic,
    now_monotonic,
    pump_cooldown_s=60.0,
):
    # PUMP DECISION
    if (
        last_pump_monotonic is not None
        and now_monotonic - last_pump_monotonic < pump_cooldown_s
    ):
        pump_seconds = 0
        pump_reason = "COOLDOWN"

    elif soil_moisture < 25:
        pump_seconds = 3
        pump_reason = "SOIL_CRITICAL"

    elif soil_moisture < 50:
        pump_seconds = 1
        pump_reason = "SOIL_LOW"

    else:
        pump_seconds = 0
        pump_reason = "SOIL_OK"

    # FAN DECISION
    if temperature_c is None:
        fan_seconds = 0
        fan_reason = "TEMP_UNAVAILABLE"

    elif temperature_c < 24:
        fan_seconds = 0
        fan_reason = "TEMP_OK"

    elif temperature_c < 28:
        fan_seconds = 2
        fan_reason = "TEMP_WARM"

    else:
        fan_seconds = 3
        fan_reason = "TEMP_HOT"

    return ControlDecision(
        pump_seconds=pump_seconds,
        fan_seconds=fan_seconds,
        pump_reason=pump_reason,
        fan_reason=fan_reason,
    )
