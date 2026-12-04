
import threading
from time import sleep
from gpiozero import LED, Buzzer, Motor


class ActuatorController:
    def __init__(
        self,
        pump_pin=26,
        buzzer_pin=19,
        fan_forward_pin=23,
        fan_backward_pin=24,
        fan_speed=0.25,
    ):
        self.pump = LED(pump_pin)
        self.buzzer = Buzzer(buzzer_pin)

        self.fan = Motor(
            forward=fan_forward_pin,
            backward=fan_backward_pin,
        )

        self.fan_speed = fan_speed

        self._pump_lock = threading.Lock()
        self._fan_lock = threading.Lock()

        self._pump_active = False
        self._fan_active = False

    @property
    def is_pump_on(self):
        return self._pump_active

    @property
    def is_fan_on(self):
        return self._fan_active

    def water_async(self, duration):
        with self._pump_lock:
            if self._pump_active:
                return False

            self._pump_active = True

        def run():
            try:
                print(f"[ACTUATOR] Pump ON for {duration}s")
                self.pump.on()
                self.buzzer.on()
                sleep(duration)

            finally:
                self.pump.off()
                self.buzzer.off()

                with self._pump_lock:
                    self._pump_active = False

                print("[ACTUATOR] Pump OFF")

        threading.Thread(target=run, daemon=True).start()
        return True

    def run_fan_async(self, duration):
        with self._fan_lock:
            if self._fan_active:
                return False

            self._fan_active = True

        def run():
            try:
                print(
                    f"[ACTUATOR] Fan ON for {duration}s "
                    f"at {self.fan_speed * 100:.0f}%"
                )

                self.fan.forward(speed=self.fan_speed)
                sleep(duration)

            finally:
                self.fan.stop()

                with self._fan_lock:
                    self._fan_active = False

                print("[ACTUATOR] Fan OFF")

        threading.Thread(target=run, daemon=True).start()
        return True

    def stop_fan(self):
        self.fan.stop()

    def close(self):
        self.pump.off()
        self.buzzer.off()
        self.fan.stop()

        self.pump.close()
        self.buzzer.close()
        self.fan.close()
