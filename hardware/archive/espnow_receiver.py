import network
import espnow
import binascii

station = network.WLAN(network.STA_IF)
station.active(True)

esp_now = espnow.ESPNow()
esp_now.active(True)

while True:
    host, msg = esp_now.recv()
    if msg:
        print(binascii.hexlify(host), msg)
        if msg == b'end':

            break
