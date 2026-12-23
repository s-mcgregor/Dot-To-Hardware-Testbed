"""RAM-only controller for the Pico W onboard LED."""

from machine import Pin, Timer


class DotLed:
    def __init__(self):
        self._led = Pin("LED", Pin.OUT)
        self._timer = None
        self._half_ms = None
        self._edges = 0
        self._led.off()

    def _tick(self, timer):
        # Ignore a pending callback from a timer stopped or replaced.
        if self._timer is timer:
            self._led.toggle()
            self._edges += 1

    def set_hz(self, hz):
        hz = float(hz)
        if not 0.1 <= hz <= 10:
            raise ValueError("Blink frequency must be between 0.1 and 10 Hz")
        half_ms = round(500 / hz)
        self.off()
        timer = Timer(-1)
        self._timer = timer
        self._half_ms = half_ms
        self._edges = 0
        try:
            self._led.on()
            timer.init(mode=Timer.PERIODIC, period=half_ms, callback=self._tick)
        except Exception:
            self.off()
            raise
        return self.status()

    def off(self):
        old_timer = self._timer
        self._timer = None
        self._half_ms = None
        if old_timer is not None:
            old_timer.deinit()
        self._led.off()
        return self.status()

    def status(self):
        return {
            "running": self._timer is not None,
            "hz": 0 if self._half_ms is None else 500 / self._half_ms,
            "half_period_ms": self._half_ms,
            "led": self._led.value(),
            "edges": self._edges,
        }


dot_led = DotLed()
