import network
import espnow

station = network.WLAN(network.STA_IF)
station.active(True)

esp_now = espnow.ESPNow()
esp_now.active(True)
peer = b'\xff\xff\xff\xff\xff\xff'
esp_now.add_peer(peer)

esp_now.send(peer, b"Starting...")
for i in range(100):
    esp_now.send(peer, str(i)*20, True)

esp_now.send(peer, b'end')
