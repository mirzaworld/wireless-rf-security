FLAG_PREFIX = "CTF"  # set to the event's flag prefix
import numpy as np
signal = np.fromfile("pick_a_code.dat", dtype=np.float64)
t = np.arange(len(signal)) / 1000
signal = signal * np.sin(2 * np.pi * 50 * t)
file = open("codes.txt")
for line in file:
    if line.startswith("#") or line.strip() == "":
        continue
    name, code = line.split()
    chips = []
    for chip in code:
        if chip == "1":
            chips.append(1)
        else:
            chips.append(-1)
    chips = np.repeat(chips, 20)
    bits = ""
    for i in range(0, len(signal), 200):
        correlation = np.sum(signal[i:i+200] * chips)
        if correlation > 0:
            bits += "1"
        else:
            bits += "0"
    message = ""
    for i in range(0, len(bits), 8):
        message += chr(int(bits[i:i+8], 2))
    if FLAG_PREFIX in message:
        print("Correct code:", name)
        print("Spreading code:", code)
        print("Flag:", message)
    else:
        print("Code", name, "- Incorrect")
