import numpy as np
import matplotlib.pyplot as plt
clean = np.fromfile("clean.dat", dtype=np.complex64)
jammed = np.fromfile("jammed.dat", dtype=np.complex64)
signal_power = np.mean(abs(clean)**2)
total_power = np.mean(abs(jammed)**2)
jammer_power = total_power - signal_power
js = 10 * np.log10(jammer_power / signal_power)
print("Signal power:", signal_power)
print("Total power:", total_power)
print("Jammer power:", jammer_power)
print("J/S:", js, "dB")
print("Rounded J/S:", round(js))
plt.psd(clean, NFFT=4096, Fs=1920000, label="Clean")
plt.psd(jammed, NFFT=4096, Fs=1920000, label="Jammed")
plt.legend()
plt.grid()
plt.show()
