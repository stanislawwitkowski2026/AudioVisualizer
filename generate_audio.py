"""
Plik do genrowania plikow wave
"""

import numpy as np
from scipy.io.wavfile import write

duration = 5       # czas trwania w sekundach
sr = 44100         # liczba próbek na sekundę
frequency = 440    # ton A4

t = np.linspace(0, duration, int(sr*duration), endpoint=False)
audio_data = 0.5 * np.sin(2 * np.pi * frequency * t)

audio_int16 = np.int16(audio_data * 32767)
write("example_5s.wav", sr, audio_int16)
print("Plik example_5s.wav został wygenerowany.")

