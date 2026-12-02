
"""Overvåg batteriet på XIAO ESP32-C6 via D0 og en 100k/100k spændingsdeler."""
from machine import Pin, ADC
from time import sleep


battery_adc = ADC(Pin(0))
battery_adc.atten(ADC.ATTN_11DB)

VOLTAGE_DIVIDER = 2.0

BATTERY_MIN = 3.0
BATTERY_MAX = 4.2

INTERVAL = 10

MAX_SAMPLES = 30

THRESHOLD = 0.03

history = []


def read_battery_voltage():
    """Beregn batterispændingen fra gennemsnittet af 20 ADC-målinger."""
    total = 0

    for _ in range(20):
        total += battery_adc.read_uv()
        sleep(0.01)

    adc_voltage = total / 20 / 1000000

    return adc_voltage * VOLTAGE_DIVIDER


def battery_percent(voltage):
    """Omregn spænding lineært til en batteriprocent mellem 0 og 100."""
    percent = (
        (voltage - BATTERY_MIN)
        / (BATTERY_MAX - BATTERY_MIN)
    ) * 100

    return round(max(0, min(100, percent)))


def battery_trend():
    """Sammenlign tidligere og nyere målinger for at estimere ladetendensen."""
    if len(history) < MAX_SAMPLES:
        return "Indsamler maalinger"

    first = sum(history[:5]) / 5
    last = sum(history[-5:]) / 5

    difference = last - first

    if difference > THRESHOLD:
        return "Sandsynligvis oplader"

    if difference < -THRESHOLD:
        return "Sandsynligvis aflader"

    return "Stabil / ukendt"


def show_battery_status():
    """Mål batteriet, opdatér historikken og vis spænding, procent og tendens."""
    voltage = read_battery_voltage()
    percent = battery_percent(voltage)

    history.append(voltage)

    if len(history) > MAX_SAMPLES:
        history.pop(0)

    status = battery_trend()

    print("-----------------------------")
    print("PillPilot - Batteristatus")
    print("Spaending: {:.3f} V".format(voltage))
    print("Batteri: {} %".format(percent))
    print("Status:", status)

    if voltage < 3.3:
        print("ADVARSEL: Lav batterispaending")


print("PillPilot batteriovervaagning startet")

while True:
    show_battery_status()
    sleep(INTERVAL)
