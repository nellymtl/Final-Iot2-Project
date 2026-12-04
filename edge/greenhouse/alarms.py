
class AlarmManager:
    def __init__(self):
        self.temp_high_active = False
        self.soil_low_active = False

    def update(self, temperature, moisture):
        events = []

        # Temperature alarm
        if temperature is not None:
            if temperature >= 27 and not self.temp_high_active:
                self.temp_high_active = True
                events.append("TEMP_HIGH_RAISED")

            elif temperature <= 25 and self.temp_high_active:
                self.temp_high_active = False
                events.append("TEMP_HIGH_CLEARED")

        # Soil alarm
        if moisture < 25 and not self.soil_low_active:
            self.soil_low_active = True
            events.append("SOIL_LOW_RAISED")

        elif moisture >= 30 and self.soil_low_active:
            self.soil_low_active = False
            events.append("SOIL_LOW_CLEARED")

        for event in events:
            print(f"[ALARM] {event}")

        return events
