"""
gui_app.py - Audio player z suwakiem i linią odtwarzania
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from audio_librosa import AudioFileLibrosa
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.lines import Line2D
import pygame
import threading
import time
import sys
import os

class AudioApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio Player z suwakiem")

        self.audio = None
        self.play_thread = None
        self.stop_playback = False
        self.play_line = None

        pygame.mixer.init()

        # ------------------- GUI -------------------
        self.left_frame = tk.Frame(root, width=250)
        self.left_frame.pack(side="left", fill="y", padx=10, pady=10)

        self.right_frame = tk.Frame(root)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        # Przyciski
        self.load_btn = tk.Button(self.left_frame, text="Wczytaj audio", width=25, command=self.load_audio)
        self.load_btn.pack(pady=5)

        self.waveform_btn = tk.Button(self.left_frame, text="Waveform", width=25, command=self.show_waveform)
        self.waveform_btn.pack(pady=5)

        self.rms_btn = tk.Button(self.left_frame, text="RMS", width=25, command=self.show_rms)
        self.rms_btn.pack(pady=5)

        self.spec_btn = tk.Button(self.left_frame, text="Spektrogram", width=25, command=self.show_spectrogram)
        self.spec_btn.pack(pady=5)

        self.save_btn = tk.Button(self.left_frame, text="Zapisz wykres", width=25, command=self.save_current_plot)
        self.save_btn.pack(pady=5)

        self.play_btn = tk.Button(self.left_frame, text="Odtwórz", width=25, command=self.toggle_play)
        self.play_btn.pack(pady=10)

        self.quit_btn = tk.Button(self.left_frame, text="Zakończ program", width=25, command=self.quit_program)
        self.quit_btn.pack(pady=10)

        # Suwak do przewijania audio
        self.seek_scale = tk.Scale(self.left_frame, from_=0, to=0, orient='horizontal', length=200,
                                   label='Pozycja [s]', command=self.seek_audio)
        self.seek_scale.pack(pady=5)

        # Wykres
        self.fig, self.ax = plt.subplots(figsize=(6, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    # ------------------- AUDIO -------------------
    def load_audio(self):
        filepath = filedialog.askopenfilename(filetypes=[("Audio files", "*.wav *.mp3")])
        if filepath:
            try:
                self.audio = AudioFileLibrosa(filepath)
                self.audio.load()

                print("\n--- Dane pliku audio ---")
                print(f"Plik: {self.audio.path}")
                print(f"Czas trwania: {self.audio.get_duration():.2f} s")
                print(f"Liczba próbek: {len(self.audio.data)}")
                print(f"RMS całkowity: {self.audio.get_rms():.6f}")
                print(f"Częstotliwość próbkowania: {self.audio.samplerate} Hz")
                print("-------------------------\n")

                self.ax.clear()
                self.canvas.draw()
                self.play_line = None

                # ustaw suwak na długość pliku
                self.seek_scale.config(to=int(self.audio.get_duration()), resolution=0.01)

                messagebox.showinfo("Sukces", f"Wczytano plik:\n{filepath}")

            except Exception as e:
                messagebox.showerror("Błąd", f"Nie udało się wczytać pliku.\n{e}")

    # ------------------- WYKRESY -------------------
    def show_waveform(self):
        if self.audio:
            self.ax.clear()
            self.ax.plot(self.audio.get_time_axis(), self.audio.data, color="blue")
            self.ax.set_title("Waveform")
            self.ax.set_xlabel("Czas [s]")
            self.ax.set_ylabel("Amplituda")
            self.ax.grid(True)

            # linia odtwarzania
            if self.play_line is None:
                ymin, ymax = min(self.audio.data), max(self.audio.data)
                self.play_line = Line2D([0,0], [ymin, ymax], color='red', linewidth=1.5, linestyle='--')
                self.ax.add_line(self.play_line)

            self.canvas.draw()
        else:
            messagebox.showwarning("Brak pliku", "Najpierw wczytaj audio.")

    def show_rms(self):
        if self.audio:
            self.ax.clear()
            rms = self.audio.get_rms_over_time()
            self.ax.plot(rms, color="green")
            self.ax.set_title("RMS w czasie")
            self.ax.set_xlabel("Okno")
            self.ax.set_ylabel("RMS")
            self.ax.grid(True)
            self.canvas.draw()
        else:
            messagebox.showwarning("Brak pliku", "Najpierw wczytaj audio.")

    def show_spectrogram(self):
        if self.audio:
            self.ax.clear()
            self.ax.specgram(self.audio.data, Fs=self.audio.samplerate)
            self.ax.set_title("Spektrogram")
            self.ax.set_xlabel("Czas [s]")
            self.ax.set_ylabel("Częstotliwość [Hz]")
            self.canvas.draw()
        else:
            messagebox.showwarning("Brak pliku", "Najpierw wczytaj audio.")

    # ------------------- ZAPIS -------------------
    def save_current_plot(self):
        if self.audio is None:
            messagebox.showwarning("Brak pliku", "Najpierw wczytaj audio.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files","*.png"),("JPEG files","*.jpg"),("PDF files","*.pdf"),("SVG files","*.svg")]
        )
        if file_path:
            self.fig.savefig(file_path, dpi=300)
            messagebox.showinfo("Sukces", f"Wykres zapisany jako:\n{file_path}")
            print(f"Wykres zapisany jako: {file_path}")

    # ------------------- ODTWARZANIE -------------------
    def toggle_play(self):
        if self.audio is None:
            messagebox.showwarning("Brak pliku", "Najpierw wczytaj audio.")
            return

        if self.play_thread and self.play_thread.is_alive():
            self.stop_playback = True
            self.play_btn.config(text="Odtwórz")
        else:
            self.stop_playback = False
            self.play_thread = threading.Thread(target=self.play_audio)
            self.play_thread.start()
            self.play_btn.config(text="Stop")

    def play_audio(self):
        pygame.mixer.music.load(self.audio.path)
        pygame.mixer.music.play(start=self.seek_scale.get())
        start_time = time.time() - self.seek_scale.get()

        while pygame.mixer.music.get_busy() and not self.stop_playback:
            current_time = time.time() - start_time
            current_time = min(current_time, self.audio.get_duration())
            # aktualizacja linii
            if self.play_line:
                self.play_line.set_xdata([current_time, current_time])
            # aktualizacja suwaka
            self.seek_scale.set(current_time)
            self.canvas.draw_idle()
            time.sleep(0.03)

        pygame.mixer.music.stop()
        self.play_btn.config(text="Odtwórz")

    def seek_audio(self, value):
        if self.audio:
            pygame.mixer.music.stop()
            pygame.mixer.music.play(start=float(value))

    # ------------------- ZAKOŃCZENIE -------------------
    def quit_program(self):
        self.stop_playback = True
        pygame.mixer.music.stop()
        self.root.destroy()
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)

# ------------------- URUCHOMIENIE -------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = AudioApp(root)
    root.geometry("1200x550")
    root.mainloop()