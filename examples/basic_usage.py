"""Four-layer health check, then screenshot + one human-paced swipe."""
from phone_relay import PhoneRelay

phone = PhoneRelay(
    tailscale_host="android-phone",
    ssh_user="u0_a123",
    adb_serial="192.168.1.23:5555",
)

for layer in phone.check_layers():
    print(layer)

phone.adb.capture_screen("screen.png")
phone.adb.swipe_up(human_paced=True)
