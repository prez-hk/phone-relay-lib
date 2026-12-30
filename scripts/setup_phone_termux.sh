#!/data/data/com.termux/files/usr/bin/bash
# Run INSIDE Termux on the phone (owner, one time only). See docs/DEPLOYMENT.md step 3.
# Installs the SSH server (layer 2) and Termux-API bridge (layer 4).
set -e
pkg update -y
pkg install -y openssh termux-api
echo "Set the Termux SSH password (used once, to install your public key):"
passwd
sshd
termux-wake-lock || true
# Optional autostart after reboot (requires the Termux:Boot app):
mkdir -p ~/.termux/boot
printf '#!/data/data/com.termux/files/usr/bin/bash\nsshd\ntermux-wake-lock\n' > ~/.termux/boot/start-sshd
chmod +x ~/.termux/boot/start-sshd
echo "Termux user: $(whoami)"
echo "SSH port: 8022"
echo "Next (DEPLOYMENT.md steps 3-5): add your PC public key to ~/.ssh/authorized_keys,"
echo "grant Termux the SMS permission in Android settings (layer 4),"
echo "and enable Wireless Debugging in Developer Options (layer 3)."
