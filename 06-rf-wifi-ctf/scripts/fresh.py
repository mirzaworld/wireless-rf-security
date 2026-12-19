import numpy as np
import time
import re
previous = ""
while True:
    signal = np.fromfile("fresh.cf32", dtype=np.complex64)
    # Read the most recent 12 seconds
    signal = signal[-288000:]
    # Detect positive and negative frequencies
    phase = np.angle(signal[1:] * np.conj(signal[:-1]))
    # Try different starting positions
    for offset in range(0, 40, 4):
        count = (len(phase) - offset) // 40
        if count <= 0:
            continue
        samples = phase[offset:offset + count * 40]
        bits = samples.reshape(-1, 40).mean(axis=1) > 0
        for start in range(8):
            message = np.packbits(bits[start:]).tobytes()
            words = re.findall(rb"WORD ([A-Za-z0-9_-]+)\r?\n", message)
            if words:
                word = words[-1].decode()
                if word != previous:
                    print("Current word:", word, flush=True)
                    previous = word
    time.sleep(1)
