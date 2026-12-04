
from decision import decide_actions


def test_case(soil, temp, last_pump, now):
    result = decide_actions(
        soil_moisture=soil,
        temperature_c=temp,
        last_pump_monotonic=last_pump,
        now_monotonic=now,
        pump_cooldown_s=60,
    )

    print(
        f"Soil={soil}% Temp={temp}C | "
        f"Pump={result.pump_seconds}s "
        f"({result.pump_reason}) | "
        f"Fan={result.fan_seconds}s "
        f"({result.fan_reason})"
    )


test_case(20, 22, None, 100)
test_case(35, 26, None, 100)
test_case(60, 29, None, 100)
test_case(20, 22, 80, 100)
test_case(25, 24, None, 100)
test_case(50, 28, None, 100)
test_case(35, 23, None, 100)
