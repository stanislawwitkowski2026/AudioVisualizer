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
        self.root.title("Prosta analiza dźwięku")

        pygame.mixer.init()

        self.audio = None
        self.play_thread = None
        self.playing = False
        self.current_pos = 0

        self.play_line = None
        self.rms_marker = None
        self.rms_values = None

        self.window_size = 1024

        # -------- GUI --------

        self.left_frame = tk.Frame(root, width=250)
        self.left_frame.pack(side="left", fill="y", padx=10, pady=10)

        self.right_frame = tk.Frame(root)
        self.right_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)

        tk.Button(self.left_frame, text="Wczytaj audio", width=25,
                  command=self.load_audio).pack(pady=5)

        tk.Button(self.left_frame, text="Waveform", width=25,
                  command=self.show_waveform).pack(pady=5)

        tk.Button(self.left_frame, text="RMS", width=25,
                  command=self.show_rms).pack(pady=5)

        tk.Button(self.left_frame, text="Spektrogram", width=25,
                  command=self.show_spectrogram).pack(pady=5)

        self.play_btn = tk.Button(self.left_frame, text="Odtwórz",
                                  width=25, command=self.toggle_play)
        self.play_btn.pack(pady=10)

        tk.Button(self.left_frame, text="Zapisz wykres", width=25,
                  command=self.save_plot).pack(pady=5)

        tk.Button(self.left_frame, text="Zakończ program", width=25,
                  command=self.quit_program).pack(pady=10)

        # -------- Wykres --------

        self.fig, self.ax = plt.subplots(figsize=(6, 4))

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # interakcje myszki
        self.canvas.mpl_connect("scroll_event", self.zoom)
        self.canvas.mpl_connect("button_press_event", self.on_press)
        self.canvas.mpl_connect("motion_notify_event", self.on_move)
        self.canvas.mpl_connect("button_release_event", self.add_marker)

        self.drag_start = None

    # ---------------- LOAD AUDIO ----------------

    def load_audio(self):

        filepath = filedialog.askopenfilename(
            filetypes=[("Audio files", "*.wav *.mp3")])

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

                self.current_pos = 0
                self.play_line = None
                self.rms_marker = None

                messagebox.showinfo("OK", f"Wczytano plik:\n{filepath}")

            except Exception as e:

                messagebox.showerror("Błąd", str(e))

    # ---------------- WAVEFORM ----------------

    def show_waveform(self):

        if not self.audio:
            return

        self.ax.clear()

        t = self.audio.get_time_axis()

        self.ax.plot(t, self.audio.data)

        ymin, ymax = min(self.audio.data), max(self.audio.data)

        self.play_line = Line2D([0, 0], [ymin, ymax],
                                color="red", linewidth=2)

        self.ax.add_line(self.play_line)

        self.ax.set_title("Waveform")
        self.ax.set_xlabel("Czas [s]")
        self.ax.set_ylabel("Amplituda")
        self.ax.grid(True)

        self.canvas.draw()

    # ---------------- RMS ----------------

    def show_rms(self):

        if not self.audio:
            return

        self.ax.clear()

        self.rms_values = self.audio.get_rms_over_time(self.window_size)

        self.ax.plot(self.rms_values, color="green")

        self.rms_marker, = self.ax.plot(
            [0], [self.rms_values[0]], 'ro')

        self.ax.set_title("RMS w czasie")
        self.ax.set_xlabel("Okno")
        self.ax.set_ylabel("RMS")

        self.canvas.draw()

    # ---------------- SPECTROGRAM ----------------

    def show_spectrogram(self):

        if not self.audio:
            return

        self.ax.clear()

        self.ax.specgram(self.audio.data,
                         Fs=self.audio.samplerate)

        self.ax.set_title("Spektrogram")
        self.ax.set_xlabel("Czas")
        self.ax.set_ylabel("Hz")

        self.canvas.draw()

    # ---------------- PLAY / PAUSE ----------------

    def toggle_play(self):

        if not self.audio:
            return

        if not self.playing:

            self.playing = True

            pygame.mixer.music.load(self.audio.path)
            pygame.mixer.music.play(start=self.current_pos)

            self.play_thread = threading.Thread(
                target=self.play_audio)

            self.play_thread.start()

            self.play_btn.config(text="Pauza")

        else:

            pygame.mixer.music.pause()

            self.playing = False

            self.current_pos += pygame.mixer.music.get_pos() / 1000

            self.play_btn.config(text="Odtwórz")

    # ---------------- PLAY THREAD ----------------

    def play_audio(self):

        start_time = time.time() - self.current_pos

        while pygame.mixer.music.get_busy() and self.playing:

            current = time.time() - start_time

            self.current_pos = current

            if self.play_line:
                self.play_line.set_xdata([current, current])

            if self.rms_values is not None:

                idx = int(current *
                          self.audio.samplerate /
                          self.window_size)

                if idx < len(self.rms_values):

                    self.rms_marker.set_data(
                        [idx],
                        [self.rms_values[idx]])

            self.canvas.draw_idle()

            time.sleep(0.03)

        pygame.mixer.music.stop()

    # ---------------- SAVE PLOT ----------------

    def save_plot(self):

        path = filedialog.asksaveasfilename(
            defaultextension=".png")

        if path:
            self.fig.savefig(path, dpi=300)

    # ---------------- ZOOM ----------------

    def zoom(self, event):

        base_scale = 1.2

        cur_xlim = self.ax.get_xlim()
        xdata = event.xdata

        if xdata is None:
            return

        if event.button == 'up':
            scale = 1 / base_scale
        else:
            scale = base_scale

        new_width = (cur_xlim[1] - cur_xlim[0]) * scale

        relx = (cur_xlim[1] - xdata) / (cur_xlim[1] - cur_xlim[0])

        self.ax.set_xlim([xdata - new_width * (1 - relx),
                          xdata + new_width * relx])

        self.canvas.draw()

    # ---------------- DRAG ----------------

    def on_press(self, event):

        if event.inaxes != self.ax:
            return

        self.drag_start = event.xdata

    def on_move(self, event):

        if self.drag_start is None or event.xdata is None:
            return

        dx = self.drag_start - event.xdata

        xlim = self.ax.get_xlim()

        self.ax.set_xlim(xlim[0] + dx, xlim[1] + dx)

        self.canvas.draw()

    # ---------------- MARKER ----------------

    def add_marker(self, event):

        if event.inaxes != self.ax:
            return

        x = event.xdata

        self.ax.axvline(x, color="orange", linestyle="--")

        print(f"Marker czasu: {x:.2f} s")

        self.canvas.draw()

    # ---------------- EXIT ----------------

    def quit_program(self):

        pygame.mixer.music.stop()

        self.root.destroy()

        try:
            sys.exit(0)

        except SystemExit:

            os._exit(0)