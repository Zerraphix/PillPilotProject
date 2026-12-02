
"""Test vibrationsmotoren via BC547C; XIAO D2 (GPIO2) til basen via 330 ohm."""
from machine import Pin
from time import sleep


motor = Pin(2, Pin.OUT, value=0)

print("PillPilot - vibrationstest startet")

while True:
    print("Vibration TIL")
    motor.value(1)
    sleep(1)

    print("Vibration FRA")
    motor.value(0)
    sleep(2)
