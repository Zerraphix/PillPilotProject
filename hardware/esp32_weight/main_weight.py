"""Mål vægt via HX711 og send rå eller kalibreret status over ESP-NOW.

OFFSET og SCALE skal kalibreres på den fysiske sensor før brug.
Dette script sender status, ikke de placerings- og afhentningshændelser,
som hovedcontrolleren kræver.
"""
import json
from time import sleep_ms
from hx711_sensor import hx711_init, hx711_average, hx711_grams
from espnow_link import espnow_init, espnow_add_peer, espnow_send

COORDINATOR_MAC = "68:25:DD:EE:CA:40"

OFFSET = None
SCALE = None

link, wifi = espnow_init(10)
peer = espnow_add_peer(link, COORDINATOR_MAC)

dt, sck = hx711_init()

print("PillPilot vægtcontroller klar")

while True:
    raw = hx711_average(dt, sck, 5)

    if raw is not None:
        if OFFSET is not None and SCALE not in (None, 0):
            weight = round(hx711_grams(raw, OFFSET, SCALE), 2)
            data = {"weight_g": weight}
        else:
            data = {"raw_value": round(raw)}

        message = json.dumps({
            "type": "status",
            "device": "vaegt",
            "data": data
        })

        try:
            espnow_send(link, peer, message)
            print(message)
        except OSError as error:
            print("ESP-NOW fejl:", error)

    sleep_ms(2000)
