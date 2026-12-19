import numpy as np
import sys
message = sys.argv[1]  # e.g. "SPREAD <station id>"
code = sys.argv[2]     # station spreading code, as a string of 0s and 1s
bits = ""
for letter in message:
    bits = bits + format(ord(letter), "08b")
chips = []
for chip in code:
    if chip == "1":
        chips.append(1)
    else:
        chips.append(-1)
signal = []
for bit in bits:
    for chip in chips:
        if bit == "1":
            signal.append(chip)
        else:
            signal.append(-chip)
signal = np.repeat(signal, 10)
signal.astype(np.complex64).tofile("spread.cf32")
print("Message:", message)
print("Spreading code:", code)
print("Message bits:", len(bits))
print("Total samples:", len(signal))
print("Created spread.cf32")
