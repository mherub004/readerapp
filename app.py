import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk
import pyttsx3
import pdfplumber
import docx
import re

class TextReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Document Reader - Text to Speech")
        self.root.geometry("900x650")

        # Initialize TTS engine
        self.engine = pyttsx3.init()
        self.is_paused = False
        self.text_list = []
        self.current_index = 0

        # Voices
        self.voices = self.engine.getProperty("voices")

        # Text area
        self.text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, font=("Arial", 12))
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Controls
        frame = tk.Frame(root)
        frame.pack(pady=5)

        btn_open = tk.Button(frame, text="Open File", command=self.open_file, width=12)
        btn_open.grid(row=0, column=0, padx=5)

        btn_play = tk.Button(frame, text="Play", command=self.play_text, width=12)
        btn_play.grid(row=0, column=1, padx=5)

        btn_pause = tk.Button(frame, text="Pause", command=self.pause_text, width=12)
        btn_pause.grid(row=0, column=2, padx=5)

        btn_resume = tk.Button(frame, text="Resume", command=self.resume_text, width=12)
        btn_resume.grid(row=0, column=3, padx=5)

        btn_stop = tk.Button(frame, text="Stop", command=self.stop_text, width=12)
        btn_stop.grid(row=0, column=4, padx=5)

        btn_restart = tk.Button(frame, text="Restart", command=self.restart_text, width=12)
        btn_restart.grid(row=0, column=5, padx=5)

        # Settings
        settings_frame = tk.LabelFrame(root, text="Voice Settings", padx=10, pady=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=10)

        # Voice
        tk.Label(settings_frame, text="Voice:").grid(row=0, column=0, sticky="w")
        self.voice_combo = ttk.Combobox(settings_frame, values=[v.name for v in self.voices], state="readonly")
        self.voice_combo.current(0)
        self.voice_combo.grid(row=0, column=1, padx=5)
        self.voice_combo.bind("<<ComboboxSelected>>", self.change_voice)

        # Rate
        tk.Label(settings_frame, text="Rate:").grid(row=1, column=0, sticky="w")
        self.rate_slider = tk.Scale(settings_frame, from_=100, to=300, orient="horizontal", command=self.change_rate)
        self.rate_slider.set(self.engine.getProperty("rate"))
        self.rate_slider.grid(row=1, column=1, padx=5, sticky="ew")

        # Volume
        tk.Label(settings_frame, text="Volume:").grid(row=2, column=0, sticky="w")
        self.volume_slider = tk.Scale(settings_frame, from_=0, to=100, orient="horizontal", command=self.change_volume)
        self.volume_slider.set(self.engine.getProperty("volume") * 100)
        self.volume_slider.grid(row=2, column=1, padx=5, sticky="ew")

    # ---------------- FILE HANDLING ----------------
    def open_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"),
                       ("PDF files", "*.pdf"),
                       ("Word files", "*.docx")]
        )
        if not file_path:
            return

        try:
            text = ""
            if file_path.endswith(".txt"):
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()

            elif file_path.endswith(".pdf"):
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"

            elif file_path.endswith(".docx"):
                doc = docx.Document(file_path)
                for para in doc.paragraphs:
                    text += para.text + "\n"

            if not text.strip():
                messagebox.showwarning("Empty File", "No readable text found in this document.")
                return

            # Split text into sentences for navigation
            self.text_list = re.split(r'(?<=[.!?]) +', text)
            self.current_index = 0

            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, text)

        except Exception as e:
            messagebox.showerror("Error", f"Could not open file:\n{e}")

    # ---------------- SPEECH ----------------
    def play_text(self):
        if not self.text_list:
            messagebox.showwarning("No Text", "Please load a file first.")
            return

        if self.current_index >= len(self.text_list):
            self.current_index = 0  # loop back

        self.engine.stop()
        for i in range(self.current_index, len(self.text_list)):
            sentence = self.text_list[i]
            self.engine.say(sentence)
            self.current_index = i + 1
        self.engine.runAndWait()

    def pause_text(self):
        self.engine.stop()
        self.is_paused = True

    def resume_text(self):
        if self.is_paused:
            self.play_text()
            self.is_paused = False

    def stop_text(self):
        self.engine.stop()
        self.current_index = len(self.text_list)

    def restart_text(self):
        self.engine.stop()
        self.current_index = 0
        self.play_text()

    # ---------------- SETTINGS ----------------
    def change_voice(self, event=None):
        selected_index = self.voice_combo.current()
        self.engine.setProperty("voice", self.voices[selected_index].id)

    def change_rate(self, event=None):
        self.engine.setProperty("rate", self.rate_slider.get())

    def change_volume(self, event=None):
        self.engine.setProperty("volume", self.volume_slider.get() / 100)

if __name__ == "__main__":
    root = tk.Tk()
    app = TextReaderApp(root)
    root.mainloop()
#test commit
#check check