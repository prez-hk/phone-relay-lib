"""Copy to config.py and fill in the four values from DEPLOYMENT.md steps 2-4."""
from phone_relay import PhoneRelay

phone = PhoneRelay(
    tailscale_host="android-phone",  # Step 2: Tailscale hostname or 100.x address
    ssh_user="u0_a123",              # Step 3: Termux `whoami` output
    ssh_port=8022,                   # Step 3: Termux OpenSSH default port
    adb_serial="192.168.1.23:5555",  # Step 4: wireless-debugging connect address
)
