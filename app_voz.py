import os
import threading
import subprocess
from pathlib import Path
import customtkinter as ctk
from tkinter import messagebox
from TTS.api import TTS

# Configuración visual
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Ruta fija a tu carpeta de muestras
SAMPLES_FOLDER = Path("/Users/jorge/Documents/DROPS PARA WEBSITE")
OUTPUT_FILE = Path.home() / "Desktop" / "voz_generada.wav"

class VoiceClonerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Clonador de Voz - Drops")
        self.geometry("660x500")
        self.resizable(False, False)

        self.tts = None
        self.samples = self._get_audio_samples()

        self._build_ui()
        threading.Thread(target=self._load_model, daemon=True).start()

    def _build_ui(self):
        ctk.CTkLabel(
            self, text="Texto a Voz (Voz fija cargada)",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(18, 4))

        self.status_label = ctk.CTkLabel(
            self, text="Cargando modelo XTTS-v2... (la primera vez descarga ~1.8 GB)",
            text_color="#F5A623"
        )
        self.status_label.pack(pady=(0, 8))

        # Info de muestras detectadas
        info_text = f"Carpeta: DROPS PARA WEBSITE  |  {len(self.samples)} audios (.wav/.mp3) detectados"
        color = "#4ADE80" if self.samples else "#FF4D4F"
        self.samples_label = ctk.CTkLabel(self, text=info_text, text_color=color)
        self.samples_label.pack(pady=(0, 12))

        # Idioma
        lang_frame = ctk.CTkFrame(self, fg_color="transparent")
        lang_frame.pack(fill="x", padx=24, pady=4)
        ctk.CTkLabel(lang_frame, text="Idioma del texto:").pack(side="left", padx=(0, 10))
        self.lang_var = ctk.StringVar(value="es")
        ctk.CTkOptionMenu(
            lang_frame, values=["es", "en", "pt", "fr", "it"],
            variable=self.lang_var, width=90
        ).pack(side="left")

        # Caja de texto
        ctk.CTkLabel(self, text="Texto a convertir:", anchor="w").pack(fill="x", padx=24, pady=(10, 4))
        self.textbox = ctk.CTkTextbox(self, height=200, font=ctk.CTkFont(size=14))
        self.textbox.pack(fill="x", padx=24, pady=(0, 14))
        self.textbox.insert("1.0", "Estás en la mezcla. Dale más bajo.")

        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=24, pady=8)

        self.gen_btn = ctk.CTkButton(
            btn_frame, text="Generar Audio", height=42,
            state="disabled", command=self._start_generation
        )
        self.gen_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))

        self.play_btn = ctk.CTkButton(
            btn_frame, text="Reproducir", height=42, width=130,
            state="disabled", fg_color="#2B8A3E", hover_color="#237032",
            command=self._play_audio
        )
        self.play_btn.pack(side="right")

        self.progress = ctk.CTkProgressBar(self, mode="indeterminate")
        self.progress.pack(fill="x", padx=24, pady=(12, 6))
        self.progress.set(0)

        self.result_label = ctk.CTkLabel(self, text="", text_color="#A0A0A0")
        self.result_label.pack(pady=(2, 10))

    def _get_audio_samples(self):
        if not SAMPLES_FOLDER.exists():
            return []
        exts = {".wav", ".mp3", ".m4a", ".flac"}
        return sorted(
            str(p) for p in SAMPLES_FOLDER.iterdir()
            if p.is_file() and p.suffix.lower() in exts
        )

    def _load_model(self):
        try:
            os.environ["COQUI_TOS_AGREED"] = "1"
            self.tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cpu")
            self.after(0, self._on_model_ready)
        except Exception as e:
            self.after(0, lambda: self.status_label.configure(
                text=f"Error al cargar modelo: {e}", text_color="#FF4D4F"
            ))

    def _on_model_ready(self):
        if not self.samples:
            self.status_label.configure(
                text="No se encontraron audios (.wav/.mp3) en DROPS PARA WEBSITE",
                text_color="#FF4D4F"
            )
            return
        self.status_label.configure(text="Modelo listo. Puedes generar audio.", text_color="#4ADE80")
        self.gen_btn.configure(state="normal")

    def _start_generation(self):
        text = self.textbox.get("1.0", "end").strip()
        if not text:
            messagebox.showwarning("Texto vacío", "Escribe el texto que quieres convertir a voz.")
            return

        self.gen_btn.configure(state="disabled")
        self.play_btn.configure(state="disabled")
        self.progress.start()
        self.result_label.configure(text="Generando audio... espera un momento.")

        threading.Thread(target=self._generate_audio, args=(text,), daemon=True).start()

    def _generate_audio(self, text):
        try:
            self.tts.tts_to_file(
                text=text,
                speaker_wav=self.samples,
                language=self.lang_var.get(),
                file_path=str(OUTPUT_FILE)
            )
            self.after(0, self._on_generation_done)
        except Exception as e:
            self.after(0, lambda: self._on_generation_error(str(e)))

    def _on_generation_done(self):
        self.progress.stop()
        self.progress.set(1)
        self.gen_btn.configure(state="normal")
        self.play_btn.configure(state="normal")
        self.result_label.configure(text=f"Listo: guardado en {OUTPUT_FILE}")

    def _on_generation_error(self, err):
        self.progress.stop()
        self.progress.set(0)
        self.gen_btn.configure(state="normal")
        self.result_label.configure(text="Error al generar el audio.")
        messagebox.showerror("Error", err)

    def _play_audio(self):
        if OUTPUT_FILE.exists():
            subprocess.Popen(["afplay", str(OUTPUT_FILE)])

if __name__ == "__main__":
    app = VoiceClonerApp()
    app.mainloop()
