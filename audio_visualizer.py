"""
audio_visualizer.py - wizualizacja (wersja alternatywna - bez gui) danych audio przy użyciu matplotlib
klasa AudioVisualizer - zawiera metody do generowania wykresów na podstawie pliku audio.
                        Wszystkie metody wizualizacji mogą korzystać z danych i metod obiektu audio
metody: plot_waveform rysuje Waveform
        plot_rms - rysuje wykres RMS w oknach czasowych
        plot_spectrogram - rysuje wykres spectrogramu
"""

import matplotlib.pyplot as plt
from audio_librosa import AudioFileLibrosa

class AudioVisualizer:
    def __init__(self, audio_file):     #konstruktor
        self.audio = audio_file         #przechowuje obiekt audio

    def plot_waveform(self):
        time_axis = self.audio.get_time_axis()  #pobiera os czasu
        plt.figure(figsize=(10,4))              #tworzy wykres
        plt.plot(time_axis, self.audio.data) #rysuje przebieg sygnału (amplituda w funkcji czasu)
        plt.title("Przebieg sygnalu/waveform")
        plt.xlabel("Czas [s]")
        plt.ylabel("Amplituda - probki sygnalu")
        plt.grid() #siatka
        plt.show() #wyswietla wykres

    def plot_rms(self):
        rms_values = self.audio.get_rms_over_time()  #pobiera RMS dla kolejnych okien czasowych
        plt.figure(figsize=(10,4))
        plt.plot(rms_values)
        plt.title("Przebieg RMS w oknach czasowych")
        plt.xlabel("Kolejne okna czasowe")
        plt.ylabel("Wartosci RMS")
        plt.grid()
        plt.show()

    def plot_spectrogram(self):
        plt.figure(figsize=(10,4))
        plt.specgram(self.audio.data, Fs=self.audio.samplerate) #pobiera czestotliwosc d
        plt.title("Spektrogram (FFT)")
        plt.xlabel("Czas w [s]")
        plt.ylabel("Czestotliwosc (Hz)")
        plt.colorbar()
        plt.show()

#Test
if __name__ == "__main__":
        audio = AudioFileLibrosa("test.wav")
        audio.load()
        rysuj = AudioVisualizer(audio)
        rysuj.plot_waveform()
        rysuj.plot_rms()
        rysuj.plot_spectrogram()