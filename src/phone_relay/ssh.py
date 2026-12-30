"""Layer 2 - Termux + SSH: get in and work, like any small Linux server.

Termux provides the Linux environment on Android; its OpenSSH server
(default port 8022) is the door. Keys only - never hard-code passwords.
"""
import subprocess


class TermuxSSH:
    def __init__(self, host: str, user: str, port: int = 8022, key_path: str = ""):
        self.host, self.user, self.port, self.key_path = host, user, port, key_path

    def _base(self) -> list:
        cmd = ["ssh", "-p", str(self.port), "-o", "ConnectTimeout=8",
               "-o", "StrictHostKeyChecking=accept-new"]
        if self.key_path:
            cmd += ["-i", self.key_path]
        return cmd + [f"{self.user}@{self.host}"]

    def run(self, command: str, timeout: int = 60) -> str:
        r = subprocess.run(self._base() + [command], capture_output=True,
                           text=True, timeout=timeout)
        if r.returncode != 0:
            raise RuntimeError(f"ssh command failed ({r.returncode}): {r.stderr.strip()}")
        return r.stdout

    def check(self) -> dict:
        try:
            out = self.run("echo ok && uname -a", timeout=15)
            return {"layer": "ssh/termux", "ok": "ok" in out, "detail": out.strip().splitlines()[-1] if out else ""}
        except Exception as e:  # connection problems are the expected failure mode
            return {"layer": "ssh/termux", "ok": False, "detail": str(e)}
