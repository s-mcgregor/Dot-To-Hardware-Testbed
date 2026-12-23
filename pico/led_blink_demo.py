from machine import Pin
from time import sleep_ms


def blink_demo():
    led = Pin("LED", Pin.OUT)
    try:
        print("DOT: slow")
        for _ in range(3):
            led.on()
            sleep_ms(500)
            led.off()
            sleep_ms(500)
        print("DOT: fast")
        for _ in range(8):
            led.on()
            sleep_ms(125)
            led.off()
            sleep_ms(125)
        print("DOT: heartbeat")
        for _ in range(4):
            led.on()
            sleep_ms(120)
            led.off()
            sleep_ms(120)
            led.on()
            sleep_ms(120)
            led.off()
            sleep_ms(640)
    finally:
        led.off()
    print("DOT: finished; onboard LED off")


blink_demo()
