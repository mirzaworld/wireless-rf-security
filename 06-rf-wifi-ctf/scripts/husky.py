import numpy as np
from scipy import signal
from scipy.io import wavfile
data = np.fromfile("radio_husky.cf32", dtype=np.complex64)
t = np.arange(len(data)) / 768000
offset = 200000
shifted = data * np.exp(-2j * np.pi * offset * t)
channel = signal.resample_poly(shifted, 1, 8)
audio = np.angle(channel[1:] * np.conj(channel[:-1]))
audio = signal.resample_poly(audio, 1, 6)
audio = audio / np.max(np.abs(audio))
wavfile.write("husky.wav", 16000, audio.astype(np.float32))
print("Shifted by", offset, "Hz and FM-demodulated")
print("Created husky.wav")
