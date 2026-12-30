"""Minimal 'watch videos like a person' composition of layer-3 actions.

Demonstrates action composition only: open the app, watch, swipe at a
human pace. Keep volumes low - platforms detect mechanical behaviour,
and account safety outranks automation speed.
"""
import random
import time
from phone_relay import PhoneRelay
from phone_relay import human

DOUYIN = "com.ss.android.ugc.aweme"

phone = PhoneRelay("android-phone", "u0_a123", "192.168.1.23:5555")
phone.adb.start_app(DOUYIN)
human.pause(2, 4)

for _ in range(5):                 # watch a handful, then stop
    time.sleep(random.uniform(8, 25))  # watch for a human-like while
    phone.adb.swipe_up(human_paced=True)
