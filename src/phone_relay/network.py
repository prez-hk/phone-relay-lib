"""Layer 1 - Tailscale: make the phone findable from anywhere.

Tailscale assigns each device a 100.x virtual-LAN IP and connects devices
with WireGuard tunnels, so the phone is reachable behind home NAT or on
mobile data exactly as if it were on the same LAN.
"""
import json
import subprocess


class TailscaleNetwork:
    def __init__(self, host: str):
        """host: Tailscale hostname (MagicDNS) or a 100.x.x.x address."""
        self.host = host

    def is_tailscale_ip(self) -> bool:
        parts = self.host.split(".")
        return len(parts) == 4 and parts[0] == "100" and all(p.isdigit() for p in parts)

    def ping(self, timeout: int = 5) -> bool:
        """Reachability over the tunnel (plain ICMP to the virtual IP/host)."""
        try:
            r = subprocess.run(["ping", "-c", "1", "-W", str(timeout), self.host],
                               capture_output=True, timeout=timeout + 2)
            return r.returncode == 0
        except (OSError, subprocess.SubprocessError):
            return False

    def status_peers(self) -> list:
        """List peers from the local tailscale CLI, if installed."""
        try:
            r = subprocess.run(["tailscale", "status", "--json"],
                               capture_output=True, text=True, timeout=10)
            data = json.loads(r.stdout or "{}")
            return list((data.get("Peer") or {}).values())
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            return []

    def check(self) -> dict:
        return {"layer": "network/tailscale", "host": self.host,
                "is_tailscale_ip": self.is_tailscale_ip(), "reachable": self.ping()}
