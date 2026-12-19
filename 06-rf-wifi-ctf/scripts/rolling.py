import numpy as np
signal = np.fromfile("remote.cf32", dtype=np.complex64)
amplitude = np.abs(signal)
bits = ""
count = 0
codes = []
for sample in amplitude:
    if sample > 0.3:
        count = count + 1
    elif count > 0:
        if count > 48:
            bits = bits + "1"
        else:
            bits = bits + "0"
        count = 0
        if len(bits) == 28:
            code = int(bits, 2)
            if code not in codes:
                codes.append(code)
                print("Received code:", hex(code))
            bits = ""
next_code = codes[-1] + 1
bits = format(next_code, "028b")
print("Next code:", hex(next_code))
print("Next bits:", bits)
packet = []
for bit in bits:
    if bit == "0":
        packet.extend([0.8] * 24)
        packet.extend([0] * 72)
    else:
        packet.extend([0.8] * 72)
        packet.extend([0] * 24)
packet.extend([0] * 384)
wave = np.array(packet * 8)
t = np.arange(len(wave)) / 48000
signal = wave * np.exp(-2j * np.pi * 1250 * t)
signal.astype(np.complex64).tofile("next_code.cf32")
print("Created next_code.cf32")
