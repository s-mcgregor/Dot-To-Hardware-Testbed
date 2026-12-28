# Radio receiver to Pico: bench setup guide

**Dot-To-Hardware-Testbed | Verified December 27, 2026**

## 1. Purpose and hardware

This setup displays the switches and stick positions of a RadioMaster TX16S on a laptop. The Raspberry Pi Pico W reads a RadioMaster RP1 V2 ExpressLRS (ELRS) 2.4 GHz nano receiver; the laptop displays those received values. This is a read-only, isolated bench experiment, not a flight controller.

- RadioMaster TX16S with a compatible 2.4 GHz ELRS transmitter module.
- RadioMaster RP1 V2 receiver with its 65 mm UFL T-antenna attached.
- Raspberry Pi Pico W running MicroPython, connected to the laptop over USB.
- Regulated 5 V power for the receiver, plus a common ground with the Pico.

**Keep the ESC, motor and propulsion battery disconnected throughout the receiver bench experiment.**

## 2. Receiver wiring

The RP1 V2 is a 5 V-powered receiver that uses the CRSF serial protocol. The two signal wires are distinct from the power wires.

| Wire | Receiver connection | Pico / supply connection | Purpose |
|---|---|---|---|
| Red | 5V | Regulated +5 V rail | Receiver power |
| Black | GND | Supply negative and Pico GND (e.g. physical pin 3) | Common electrical reference |
| Green | RX (expected) | GP0, physical pin 1 (Pico TX) | Serial input to receiver; not used to transmit commands in this experiment |
| White | TX (expected) | GP1, physical pin 2 (Pico RX) | Serial output from receiver to Pico |

The green-to-GP0 and white-to-GP1 connections are the wiring Scott reported for the successful bench experiment. The receiver pad labels were not legible in the photo; verify the actual RX/TX and power pad labels before wiring another harness. Wire colors are not a universal standard.

**Power:** With the Pico powered over USB, the RP1 can use a separate regulated 5 V rail. Scott's proposed arrangement was a 9 V battery feeding a buck converter adjusted to 5 V. Measure the converter's output before connecting the receiver, confirm sufficient current capacity, and connect grounds. Do not connect the 9 V battery directly to the receiver, apply 5 V to Pico GPIO, or tie an external 5 V supply to USB VBUS. Verify the receiver's serial logic levels are compatible with the Pico's 3.3 V GPIO.

## 3. Pair the TX16S and RP1

If this same transmitter and receiver have already been bound, power them on first to see if they connect automatically.

For conventional manual binding:

1. Switch the radio off.
2. Briefly power the receiver on and off three times (switch it off within two seconds each time), then power it on and look for repeated double blinks.
3. Turn on the TX16S. Press **SYS**, open **Tools**, and select the **ExpressLRS** Lua script.
4. Select **Bind**. A solid receiver LED and a connection indicator in the Lua script confirm that the link is established.

Both devices must use the same ELRS major firmware version and compatible regulatory domain. If the receiver is on an older ELRS release and has a binding phrase set, conventional binding may be unavailable. Follow the [official ExpressLRS binding instructions](https://www.expresslrs.org/quick-start/binding/) for the procedure appropriate to the installed firmware. If both devices already share a binding phrase, they should connect automatically.

## 4. Software and data flow

All project files below are relative to the `Radio Receiver to Pico` folder in the local `Dot-To-Hardware-Testbed` checkout.

| File | Where it runs | What it does |
|---|---|---|
| `pico/crsf_scope_reader.py` | Pico W, MicroPython | Listens to incoming receiver serial messages, validates their integrity, extracts the sixteen channel readings, and sends read-only JSON samples over USB at approximately 20 Hz. Reports when fresh messages cease to arrive. |
| `receiver_viewer.py` | Windows laptop, Python/Tkinter | Opens the selected USB serial port, parses the channel readings, converts values into display percentages and generic switch indicators, and plots rolling channel histories. |
| `launch_receiver_scope.ps1` | Windows laptop | Convenience launcher for the GUI. |
| `test_receiver_viewer.py` | Laptop | Automated software tests for the viewer. |

Data path:

```text
TX16S -&gt; RP1 receiver -&gt; Pico reader -&gt; USB serial -&gt; laptop viewer
```

The reader and viewer are separate programs. The GUI does **not** start the Pico reader or program the board. The historical `crsf_reader.py` printed only eight raw channels; the scope reader supplies all sixteen. Neither program in this bench experiment issues motor commands.

## 5. Run and verify

1. Connect the receiver and power the isolated bench; verify that the radio is bound.
2. With the Pico connected over USB, start the project's existing `Radio Receiver to Pico/pico/crsf_scope_reader.py` on the Pico using the usual MicroPython REPL or IDE workflow. For the documented session, it was executed in RAM from an idle REPL, not saved as a permanent startup program.
3. Close the serial terminal to free the USB port while the reader continues running.
4. From the `Radio Receiver to Pico` folder, launch the laptop GUI with `python receiver_viewer.py` (requires Python with Tkinter and pyserial), or use `launch_receiver_scope.ps1` in that folder. Select the Pico's COM port (COM3 in our test) and click **Connect**.
5. Check the **LIVE** indicator and observe whether the displayed values change with the radio switches and sticks. The indicators are generic; the correspondence between a specific switch and a numbered channel depends on the radio's model configuration.

If the display waits for data, confirm the reader is running and only one application is using the USB serial port. The current GUI displays zero after a stale or missing stream; this is a display placeholder, **not** proof of a measured zero command or a verified radio failsafe. This monitor is not intended for controlling actuators.

To finish, close the GUI, stop the running reader using the MicroPython console, and confirm the idle prompt. No permanent firmware changes were necessary for this experiment.

## 6. Verified result

On December 27, Scott confirmed the TX16S was bound, the Pico was USB-connected, and the motor/ESC battery was disconnected. The first GUI connection showed "Waiting for receiver data" because the Pico reader was idle. Once started, it produced 57 valid sixteen-channel samples in roughly three seconds. The GUI was reopened and Scott confirmed it worked. The reader was then stopped and its idle prompt verified.

## References

- [RadioMaster RP1 V2 receiver specifications](https://radiomasterrc.com/products/rp1-expresslrs-2-4ghz-nano-receiver)
- [ExpressLRS binding guide](https://www.expresslrs.org/quick-start/binding/)
- [Raspberry Pi Pico W documentation and pinout](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html)
