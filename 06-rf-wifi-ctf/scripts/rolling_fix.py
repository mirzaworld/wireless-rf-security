import numpy as np
signal = np.fromfile(
    "remote.cf32",
    dtype=np.complex64
)
start = 207099
recording = signal[start-19200:start+24576+19200].copy()
for i in range(8):
    p = 19200 + i * 3072
    recording[p+2592:p+2688] = -recording[p:p+96]
recording.tofile("rolling_fix.cf32")
# Recorded code and its successor come from rolling.py output.
print("File size:", recording.nbytes)
