"""phone-relay-lib: four layers that turn an Android phone into a phone server.

Layer 1  network  - Tailscale:   find the phone (WireGuard virtual LAN)
Layer 2  ssh      - Termux+SSH:  get in and run commands
Layer 3  adb      - ADB:         see and operate the app UI
Layer 4  sms      - SIM+Termux-API: receive verification codes
"""
from .client import PhoneRelay
from .network import TailscaleNetwork
from .ssh import TermuxSSH
from .adb import AdbDevice
from .sms import SmsReader, extract_code

__all__ = ["PhoneRelay", "TailscaleNetwork", "TermuxSSH", "AdbDevice", "SmsReader", "extract_code"]
__version__ = "0.1.0"
