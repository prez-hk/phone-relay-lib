"""Layer 3 - ADB wireless debugging: see the screen, operate the UI.

ADB is Android's official debug channel. With Wireless Debugging enabled
by the owner and a one-time pairing, we can screenshot, dump the UI tree,
and synthesise taps / swipes / text - the same actions a finger makes.
"""
import subprocess
import time

from . import human


class AdbDevice:
    def __init__(self, serial: str):
        """serial: e.g. '192.168.1.23:5555' (wireless) or a USB serial."""
        self.serial = serial

    def _adb(self, *args: str, timeout: int = 30) -> str:
        r = subprocess.run(["adb", "-s", self.serial, *args],
                           capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0:
            raise RuntimeError(f"adb {' '.join(args)} failed: {r.stderr.strip()}")
        return r.stdout

    @classmethod
    def pair(cls, pair_addr: str, code: str) -> str:
        """One-time pairing; the code is shown on the phone by its owner."""
        r = subprocess.run(["adb", "pair", pair_addr, code], capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()

    def connect(self) -> str:
        r = subprocess.run(["adb", "connect", self.serial], capture_output=True, text=True, timeout=20)
        return (r.stdout + r.stderr).strip()

    # -- seeing --
    def capture_screen(self, local_path: str = "screen.png") -> str:
        with open(local_path, "wb") as f:
            subprocess.run(["adb", "-s", self.serial, "exec-out", "screencap", "-p"],
                           stdout=f, timeout=30, check=True)
        return local_path

    def dump_ui(self) -> str:
        self._adb("shell", "uiautomator", "dump", "/sdcard/window_dump.xml")
        return self._adb("shell", "cat", "/sdcard/window_dump.xml")

    # -- acting (human-paced by default) --
    def tap(self, x: int, y: int, human_paced: bool = True) -> None:
        if human_paced: human.pause(0.3, 1.0)
        self._adb("shell", "input", "tap", str(human.jitter(x)), str(human.jitter(y)))

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300,
              human_paced: bool = True) -> None:
        if human_paced: human.pause()
        self._adb("shell", "input", "swipe", str(x1), str(y1),
                  str(human.jitter(x2)), str(human.jitter(y2)), str(duration_ms))

    def swipe_up(self, width: int = 1080, height: int = 2400, human_paced: bool = True) -> None:
        """The 'next video' gesture."""
        x = width // 2
        self.swipe(x, int(height * 0.78), x, int(height * 0.28),
                   duration_ms=280, human_paced=human_paced)

    def input_text(self, text: str) -> None:
        # adb input text cannot send spaces directly; %s is its escape.
        self._adb("shell", "input", "text", text.replace(" ", "%s"))

    def start_app(self, package: str) -> str:
        return self._adb("shell", "monkey", "-p", package,
                         "-c", "android.intent.category.LAUNCHER", "1")

    def check(self) -> dict:
        try:
            out = subprocess.run(["adb", "devices"], capture_output=True, text=True, timeout=10).stdout
            online = f"{self.serial}\tdevice" in out
            return {"layer": "adb/ui", "ok": online, "serial": self.serial}
        except OSError as e:
            return {"layer": "adb/ui", "ok": False, "detail": str(e)}
