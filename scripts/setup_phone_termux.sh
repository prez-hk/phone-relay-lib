#!/data/data/com.termux/files/usr/bin/bash
# Run INSIDE Termux on the phone (owner, one time only).
# Installs the SSH server (layer 2) and Termux-API bridge (layer 4).
set -e
pkg update -y
pkg install -y openssh termux-api
echo "Set the Termux SSH password (used once to install your public key):"
passwd
sshd
echo "Termux user: $(whoami)"
echo "SSH port: 8022"
echo "Next: add your computer's public key to ~/.ssh/authorized_keys,"
echo "grant Termux the SMS permission in Android settings for layer 4,"
echo "and enable Wireless Debugging in Developer Options for layer 3."
