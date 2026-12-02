"""Fælles ESP-NOW-forbindelse til dispenserens trådløse sensorer."""
import network
import espnow
import config
from binascii import unhexlify


def espnow_init(wifi=None):
    """Initialisér ESP-NOW og Wi-Fi-radioen på den konfigurerede kanal."""
    if wifi is None:
        link = espnow.ESPNow()
        link.active(False)
        wifi = network.WLAN(network.STA_IF)
        wifi.active(False)
        network.WLAN(network.AP_IF).active(False)
        wifi.active(True)
        wifi.config(reconnects=0)
        if wifi.isconnected():
            wifi.disconnect()
        wifi.config(channel=getattr(config, "ESPNOW_CHANNEL", 10))
        wifi.config(pm=network.WLAN.PM_NONE)
    else:
        link = espnow.ESPNow()
    link.active(True)
    return link, wifi


def espnow_mac(wifi):
    """Returnér Wi-Fi-interfacets MAC-adresse som tekst."""
    return ":".join("%02X" % number for number in wifi.config("mac"))


def espnow_add_peer(link, address):
    """Validér og registrér en modtagers MAC-adresse som ESP-NOW-peer."""
    address_bytes = unhexlify(address.replace(":", ""))
    if len(address_bytes) != 6:
        raise ValueError("Invalid MAC address")
    link.add_peer(address_bytes)
    return address_bytes


def espnow_send(link, peer, message):
    """Send en tekstbesked til den valgte ESP-NOW-peer."""
    return link.send(peer, message.encode())


def espnow_receive(link, timeout_ms=0):
    """Modtag en ESP-NOW-besked og returnér afsender og tekst, hvis der er data."""
    mac, message = link.recv(timeout_ms)
    if message is None:
        return None
    return ":".join("%02X" % number for number in mac), message.decode()
