FLAG_PREFIX = "CTF"  # set to the event's flag prefix
import numpy as np
signal = np.fromfile("two_remotes.cf32", dtype=np.complex64)
amplitude = np.abs(signal)
amplitude = np.convolve(amplitude, np.ones(15)/15, mode="same")
packet = amplitude[85000:97500]
bits = ""
count = 0
widths = []
for sample in packet:
    if sample > 0.4:
        count = count + 1
    elif count > 0:
        if count > 10:
            widths.append(count)
            if count > 190:
                bits = bits + "1"
            else:
                bits = bits + "0"
        count = 0
print("Pulse widths:", widths)
print("Total bits:", len(bits))
print("Decoded:", bits)
print("Flag: " + FLAG_PREFIX + "{" + bits + "}")
