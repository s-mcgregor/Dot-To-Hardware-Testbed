"""Limited Pico W bench-motor experiment; never a flight controller.

For the specific isolated, propeller-free, securely mounted motor and
unidirectional 50 Hz ESC already checked at 1000-2000 us only. No unattended
operation. Human operator must have immediate physical battery disconnect.
No import-time GPIO activity; no calibration or automatic retries.

GP28 uses RP2040 PWM slice 6. Confirm its shared channels are unused before
initializing. Initialize with ESC battery disconnected. Power the ESC only
after idle is established and verify its armed-at-idle indication before
every pulse. This is a throttle signal, NOT a measured motor-speed/power cap.
Software timing and the timer cannot guarantee cutoff after a firmware hang.
"""

from machine import Pin, PWM, Timer
from time import sleep_ms

IDLE_NS = 1_000_000
MAX_NS = 2_000_000
MAX_PERCENT = 15
MAX_SECONDS = 3


class BenchMotor:
    def __init__(self, *, battery_disconnected=False):
        if battery_disconnected is not True:
            raise ValueError("Confirm ESC battery is physically disconnected")
        self._timer = None
        self._released = False
        self._pwm = PWM(Pin(28), freq=50, duty_ns=IDLE_NS)

    def _require_live(self):
        if self._released:
            raise RuntimeError("Controller released")

    def _idle(self):
        self._pwm.duty_ns(IDLE_NS)

    def _deadline(self, timer):
        if self._timer is timer:
            self._idle()

    def pulse(self, percent, seconds=2, *, armed_at_idle=False):
        """One bounded pulse. Never starts automatically or repeats."""
        self._require_live()
        if armed_at_idle is not True:
            raise ValueError("Confirm ESC armed at idle and bench supervised")
        percent = float(percent)
        seconds = float(seconds)
        if not 0 <= percent <= MAX_PERCENT:
            raise ValueError("Throttle must be 0-15 percent")
        if not 0.1 <= seconds <= MAX_SECONDS:
            raise ValueError("Duration must be 0.1-3 seconds")
        if self._timer is not None:
            raise RuntimeError("Pulse already active")

        pulse_ns = IDLE_NS + round((MAX_NS - IDLE_NS) * percent / 100)
        duration_ms = round(seconds * 1000)
        timer = Timer(-1)
        self._timer = timer
        try:
            self._idle()
            timer.init(mode=Timer.ONE_SHOT, period=duration_ms,
                       callback=self._deadline)
            self._pwm.duty_ns(pulse_ns)
            sleep_ms(duration_ms)
        finally:
            try:
                self._idle()
            finally:
                self._timer = None
                timer.deinit()
        return self._pwm.duty_ns()

    def stop(self):
        """Return to confirmed idle; physical disconnect is the real cutoff."""
        self._require_live()
        self._idle()

    def release(self, *, battery_disconnected=False):
        """Disable PWM only after physically disconnecting the ESC battery."""
        self._require_live()
        if battery_disconnected is not True:
            raise ValueError("Disconnect ESC battery before releasing PWM")
        if self._timer is not None:
            raise RuntimeError("Pulse active; disconnect battery first")
        self._idle()
        self._pwm.deinit()
        self._released = True
