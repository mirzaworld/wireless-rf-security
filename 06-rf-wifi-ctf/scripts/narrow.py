import numpy as np
signal = np.fromfile("scan.cf32", dtype=np.complex64)
spectrum = abs(np.fft.fft(signal))
frequencies = np.fft.fftfreq(len(signal), 1/48000)
peak = np.argmax(spectrum)
offset = frequencies[peak]
frequency = 915000000 + offset
print("Frequency offset:", offset, "Hz")
print("Station frequency:", frequency / 1000000, "MHz")
