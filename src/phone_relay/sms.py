"""Layer 4 - SIM + Termux-API: close the verification-code loop.

Login / publish SMS codes land on the inserted SIM. With the SMS
permission granted by the owner, Termux-API (termux-sms-list) can read
recent messages; we extract the code in memory only - never persisted.
"""
import json
import re
import time

CODE_RE = re.compile(r"(?<!\d)(\d{4,8})(?!\d)")


def extract_code(text: str):
    """Return the first plausible verification code in a message, or None."""
    if not text:
        return None
    # Prefer a code near common keywords, fall back to the first 4-8 digit run.
    for kw in ("验证码", "校验码", "code", "Code", "OTP"):
        idx = text.find(kw)
        if idx >= 0:
            m = CODE_RE.search(text[idx:idx + 40])
            if m:
                return m.group(1)
    m = CODE_RE.search(text)
    return m.group(1) if m else None


class SmsReader:
    def __init__(self, ssh):  # ssh: TermuxSSH
        self.ssh = ssh

    def list_sms(self, limit: int = 10) -> list:
        out = self.ssh.run(f"termux-sms-list -l {int(limit)}", timeout=20)
        try:
            return json.loads(out or "[]")
        except json.JSONDecodeError:
            return []

    def wait_for_code(self, sender_hint: str = "", timeout: int = 120, poll_s: int = 5):
        """Poll recent SMS until a code arrives or timeout. Code is returned
        to the caller for the current step only; it is not stored anywhere."""
        deadline = time.time() + timeout
        seen = set()
        while time.time() < deadline:
            for msg in self.list_sms(10):
                key = (msg.get("sender"), msg.get("received"), msg.get("body"))
                if key in seen:
                    continue
                seen.add(key)
                if sender_hint and sender_hint not in str(msg.get("sender", "")) \
                        and sender_hint not in str(msg.get("body", "")):
                    continue
                code = extract_code(str(msg.get("body", "")))
                if code:
                    return code
            time.sleep(poll_s)
        return None

    def check(self) -> dict:
        try:
            msgs = self.list_sms(1)
            return {"layer": "sms/sim", "ok": True, "recent_count_sampled": len(msgs)}
        except Exception as e:
            return {"layer": "sms/sim", "ok": False, "detail": str(e)}
