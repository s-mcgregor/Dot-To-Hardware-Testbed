# Dot To Hardware Testbed

Small, isolated hardware experiments. The first experiment targets only the onboard LED on a Raspberry Pi Pico W.

## TX16S receiver scope

See the [receiver bench setup guide](Radio%20Receiver%20to%20Pico/Radio_Receiver_Pico_Bench_Setup.md).

Run `powershell -ExecutionPolicy Bypass -File ".\Radio Receiver to Pico\launch_receiver_scope.ps1"` to open the laptop GUI, or ask Miss Dot to run that launcher. You can also run `"Radio Receiver to Pico/receiver_viewer.py"` with a Python installation that includes Tkinter. Serial connections require `pyserial` (`python -m pip install pyserial`); the current workspace has a local copy in `.receiver_deps`.

The window shows 16 rolling channel histories at about 30 redraws per second, with a selectable 5–30 second time span. CH1–CH4 show percentages; CH5–CH16 also show OFF/MID/ON (below 25%, 25–75%, above 75%). These are generic channel indicators: map switches to channels in your TX16S model. Low/center/high CRSF values are displayed as 0/50/100%. No incoming data, a serial error, an explicit link-loss report, or 500 ms without a channel update sets every current value to zero. Previous samples remain in the rolling history.

Select the Pico USB COM port and click **Connect**. Close other serial terminals first. The viewer reads serial output only; it does not upload firmware or start a Pico program. It opens offline when no port is selected.

The existing `Tested_Python_Code/crsf_reader.py` text output is supported for CH1–CH8; CH9–CH16 stay zero because that script does not print them. For all 16 channels, run [pico/crsf_scope_reader.py](Radio%20Receiver%20to%20Pico/pico/crsf_scope_reader.py) on the Pico in place of the existing reader, using your usual MicroPython workflow. This preserves the original UART0 / GP1 RX / GP0 TX / 420000 baud configuration and streams JSON at about 20 Hz, with explicit timeout reports. Do not run both readers together. The original file has not been changed.

Link status means fresh RC channel frames, not an independently verified RF connection. Configure the receiver to stop channel output on RF loss: a receiver that continues sending held/failsafe channel frames cannot be distinguished from a live transmitter by this channel-only stream. No hardware connection was available during development; parser, UI rendering, disconnect, and stale-data zeroing were tested locally from `Radio Receiver to Pico` with `python -m unittest test_receiver_viewer -v`.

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
