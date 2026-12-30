"""Human pacing: real fingers are not metronomes.

Built-in, on purpose: platform anti-automation systems flag perfectly
regular timing, and honest pacing is also just safer for the account.
Do not set these delays to zero for bulk behaviour.
"""
import random
import time


def pause(min_s: float = 0.8, max_s: float = 2.4) -> None:
    time.sleep(random.uniform(min_s, max_s))


def jitter(value: int, pct: float = 0.12) -> int:
    """Add +/- pct random jitter to a coordinate/distance."""
    return max(0, int(value * random.uniform(1 - pct, 1 + pct)))
