# Dot To Hardware Testbed

Small, isolated hardware experiments. The first experiment targets only the onboard LED on a Raspberry Pi Pico W.

## Pico onboard LED

Tested December 22, 2026: RP2040 Pico W, MicroPython v1.24.1, USB serial COM3 on Windows. The program runs three slow flashes, eight fast flashes, and four double-pulse heartbeats (about nine seconds). It turns the onboard LED off on exit and reports completion.

- Open a USB serial terminal at 115200 baud, 8N1, DTR enabled. Close other programs using the serial port.
- Wait for an idle MicroPython `>>>` prompt. Do not interrupt an unknown active program or reset the board while external circuitry is attached.
- Enter Ctrl-E and verify paste mode. Paste the contents of `pico/led_blink_demo.py`, then press Ctrl-D only in confirmed paste mode to execute in RAM. To isolate its REPL globals, paste `exec(<Python string containing the exact script>, {})` instead.
- Expected: `DOT: slow`, `DOT: fast`, `DOT: heartbeat`, `DOT: finished; onboard LED off`, then the idle prompt. The test recorded these messages without an exception.

The experiment uses only `Pin("LED")`; do not substitute numbered GPIO or modify external pin configurations. No firmware flash, startup-file writes, or reboot is required.

[MicroPython Pin documentation](https://docs.micropython.org/en/latest/library/machine.Pin.html) · [RP2 quick reference](https://docs.micropython.org/en/latest/rp2/quickref.html)


## Reusable chat-controlled blink rate

Use [led_controller.py](pico/led_controller.py) for ongoing frequency control. Load it once into the idle REPL in verified paste mode as above. Do not reload it while an existing instance is active; stop that instance first with `dot_led.off()`.

- `print(dot_led.set_hz(1))` starts a continuous 1 Hz blink (500 ms on, 500 ms off).
- `print(dot_led.set_hz(3))` changes the rate without rewriting or flashing a file (167 ms half-period, nominal 2.994 Hz).
- `print(dot_led.status())` reports frequency, state, and edge count.
- `print(dot_led.off())` stops the timer and turns the LED off.

Supported request range: 0.1–10 Hz. The timer keeps running after disconnecting the USB serial terminal, as long as the board remains powered. After a power cycle or reset the RAM-only controller must be loaded again, provided the board is idle. No external GPIO or startup code is modified. The 1 Hz and 3 Hz commands were verified on the attached Pico W, including readback after serial reconnection.
