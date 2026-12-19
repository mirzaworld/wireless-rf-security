FLAG_PREFIX = "CTF"  # set to the event's flag prefix
import numpy as np
signal = np.fromfile("mixed_signals.dat", dtype=np.float64)
t = np.arange(len(signal)) / 1000
carrier = np.sin(2 * np.pi * 50 * t)
demodulated = signal * carrier
for length in range(10, 201):
    if len(signal) % (length * 8) != 0:
        continue
    bits = ""
    for i in range(0, len(signal), length):
        value = np.sum(demodulated[i:i+length])
        if value > 0:
            bits += "1"
        else:
            bits += "0"
    message = ""
    for i in range(0, len(bits), 8):
        message += chr(int(bits[i:i+8], 2))
    if FLAG_PREFIX + "{" in message:
        print("Modulation: BPSK")
        print("Samples per bit:", length)
        print("Bit rate:", 1000 / length)
        print("Flag:", message)
