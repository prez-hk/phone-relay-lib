"""PhoneRelay: the four layers behind one facade, plus a health check."""
from .network import TailscaleNetwork
from .ssh import TermuxSSH
from .adb import AdbDevice
from .sms import SmsReader


class PhoneRelay:
    def __init__(self, tailscale_host: str, ssh_user: str, adb_serial: str,
                 ssh_port: int = 8022, ssh_key: str = ""):
        self.network = TailscaleNetwork(tailscale_host)
        self.ssh = TermuxSSH(tailscale_host, ssh_user, ssh_port, ssh_key)
        self.adb = AdbDevice(adb_serial)
        self.sms = SmsReader(self.ssh)

    def check_layers(self) -> list:
        """One entry per layer; the phone is usable only when all four pass.
        Turning any layer off on the phone (network, Termux, wireless
        debugging, SMS permission) revokes access - by design."""
        return [self.network.check(), self.ssh.check(),
                self.adb.check(), self.sms.check()]
