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
