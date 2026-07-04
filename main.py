"""
ShortsStudio - Logiciel de montage vidéo et de création de shorts viraux
=========================================================================

Comment lancer le logiciel :
    python main.py

Onglets :
1. Télécharger  : coller un lien YouTube / TikTok / Instagram et télécharger la vidéo
2. Shorts Auto  : génère automatiquement des shorts verticaux à partir des passages
                  les plus intenses (analyse audio) d'une vidéo téléchargée
3. Montage manuel : découper un passage précis, recadrer, ajouter texte + musique
"""

import os
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import downloader
import highlight_detector
import editor


class ShortsStudioApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ShortsStudio - Montage & Shorts Viraux")
        self.geometry("820x620")
        self.minsize(700, 550)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self.download_tab = DownloadTab(notebook, self)
        self.auto_tab = AutoShortsTab(notebook, self)
        self.manual_tab = ManualEditTab(notebook, self)

        notebook.add(self.download_tab, text="1. Télécharger")
        notebook.add(self.auto_tab, text="2. Shorts Auto")
        notebook.add(self.manual_tab, text="3. Montage manuel")

    def refresh_video_lists(self):
        self.auto_tab.refresh_videos()
        self.manual_tab.refresh_videos()


# ---------------------------------------------------------------------------
# Onglet 1 : Téléchargement
# ---------------------------------------------------------------------------
class DownloadTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=20)
        self.app = app

        ttk.Label(
            self, text="Coller un lien YouTube, TikTok ou Instagram :",
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(0, 8))

        url_frame = ttk.Frame(self)
        url_frame.pack(fill="x")
        self.url_entry = ttk.Entry(url_frame, font=("Segoe UI", 10))
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.download_btn = ttk.Button(
            url_frame, text="Télécharger", command=self.start_download
        )
        self.download_btn.pack(side="left", padx=(8, 0))

        self.status_label = ttk.Label(self, text="", foreground="#555")
        self.status_label.pack(anchor="w", pady=(10, 0))

        self.progress = ttk.Progressbar(self, mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(6, 20))

        ttk.Label(
            self, text="Vidéos déjà téléchargées :", font=("Segoe UI", 11, "bold")
        ).pack(anchor="w")

        self.listbox = tk.Listbox(self, height=14)
        self.listbox.pack(fill="both", expand=True, pady=(8, 8))

        ttk.Button(
            self, text="Ouvrir le dossier des téléchargements",
            command=self.open_downloads_folder
        ).pack(anchor="w")

        self.refresh_list()

        ttk.Label(
            self,
            text=("⚠️ Assure-toi d'avoir le droit d'utiliser le contenu téléchargé "
                  "(tes propres vidéos, contenu libre de droits, ou autorisation)."),
            foreground="#a33", wraplength=760, justify="left"
        ).pack(anchor="w", pady=(10, 0))

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for f in downloader.list_downloaded_videos():
            self.listbox.insert(tk.END, f)

    def open_downloads_folder(self):
        path = downloader.ensure_downloads_dir()
        try:
            os.startfile(path)  # Windows
        except AttributeError:
            os.system(f'open "{path}"' if os.uname().sysname == "Darwin" else f'xdg-open "{path}"')

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Lien manquant", "Colle d'abord un lien vidéo.")
            return

        self.download_btn.config(state="disabled")
        self.progress["value"] = 0
        self.status_label.config(text="Préparation du téléchargement...")

        def worker():
            try:
                def on_progress(percent, text):
                    self.progress["value"] = percent
                    self.status_label.config(text=text)

                path = downloader.download_video(url, progress_callback=on_progress)
                self.status_label.config(text=f"Terminé : {os.path.basename(path)}")
                self.refresh_list()
                self.app.refresh_video_lists()
            except Exception as e:
                messagebox.showerror("Erreur de téléchargement", str(e))
                self.status_label.config(text="Échec du téléchargement.")
            finally:
                self.download_btn.config(state="normal")

        threading.Thread(target=worker, daemon=True).start()


# ---------------------------------------------------------------------------
# Onglet 2 : Shorts automatiques
# ---------------------------------------------------------------------------
class AutoShortsTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=20)
        self.app = app

        ttk.Label(self, text="Vidéo source :", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.video_combo = ttk.Combobox(self, state="readonly")
        self.video_combo.pack(fill="x", pady=(4, 15))

        options_frame = ttk.Frame(self)
        options_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(options_frame, text="Nombre de shorts :").grid(row=0, column=0, sticky="w")
        self.n_clips = tk.IntVar(value=3)
        ttk.Spinbox(options_frame, from_=1, to=10, textvariable=self.n_clips, width=6).grid(
            row=0, column=1, padx=(6, 20))

        ttk.Label(options_frame, text="Durée par short (sec) :").grid(row=0, column=2, sticky="w")
        self.duration = tk.IntVar(value=30)
        ttk.Spinbox(options_frame, from_=5, to=90, textvariable=self.duration, width=6).grid(
            row=0, column=3, padx=(6, 20))

        ttk.Label(options_frame, text="Format :").grid(row=0, column=4, sticky="w")
        self.ratio = tk.StringVar(value="9:16")
        ttk.Combobox(
            options_frame, textvariable=self.ratio, state="readonly", width=6,
            values=["9:16", "1:1", "4:5", "16:9"]
        ).grid(row=0, column=5, padx=(6, 0))

        self.generate_btn = ttk.Button(
            self, text="🔍 Analyser et générer les shorts", command=self.start_generation
        )
        self.generate_btn.pack(anchor="w", pady=(0, 10))

        self.status_label = ttk.Label(self, text="", foreground="#555")
        self.status_label.pack(anchor="w")

        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill="x", pady=(6, 20))

        ttk.Label(self, text="Shorts générés :", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.result_list = tk.Listbox(self, height=10)
        self.result_list.pack(fill="both", expand=True, pady=(8, 8))

        ttk.Button(
            self, text="Ouvrir le dossier des résultats", command=self.open_outputs_folder
        ).pack(anchor="w")

        self.refresh_videos()

    def refresh_videos(self):
        videos = downloader.list_downloaded_videos()
        self.video_combo["values"] = videos
        if videos and not self.video_combo.get():
            self.video_combo.current(0)

    def open_outputs_folder(self):
        path = editor.ensure_output_dir()
        try:
            os.startfile(path)
        except AttributeError:
            os.system(f'open "{path}"' if os.uname().sysname == "Darwin" else f'xdg-open "{path}"')

    def start_generation(self):
        video_name = self.video_combo.get()
        if not video_name:
            messagebox.showwarning("Aucune vidéo", "Choisis d'abord une vidéo téléchargée.")
            return

        source_path = os.path.join(downloader.DOWNLOADS_DIR, video_name)
        n_clips = self.n_clips.get()
        duration = self.duration.get()
        ratio = self.ratio.get()

        self.generate_btn.config(state="disabled")
        self.progress.start(10)
        self.status_label.config(text="Analyse audio en cours...")

        def worker():
            try:
                segments = highlight_detector.find_highlights(
                    source_path, clip_duration=duration, max_clips=n_clips
                )
                base_name = os.path.splitext(video_name)[0]

                for i, (start, end) in enumerate(segments, start=1):
                    self.status_label.config(
                        text=f"Génération du short {i}/{len(segments)} "
                             f"({start:.0f}s → {end:.0f}s)..."
                    )
                    output_name = f"{base_name}_short{i}.mp4"
                    editor.create_short(
                        source_path, start, end, output_name, ratio=ratio
                    )
                    self.result_list.insert(tk.END, output_name)

                self.status_label.config(text=f"{len(segments)} short(s) généré(s) avec succès !")
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
                self.status_label.config(text="Échec de la génération.")
            finally:
                self.progress.stop()
                self.generate_btn.config(state="normal")

        threading.Thread(target=worker, daemon=True).start()


# ---------------------------------------------------------------------------
# Onglet 3 : Montage manuel
# ---------------------------------------------------------------------------
class ManualEditTab(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=20)
        self.app = app
        self.music_path = None

        ttk.Label(self, text="Vidéo source :", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.video_combo = ttk.Combobox(self, state="readonly")
        self.video_combo.pack(fill="x", pady=(4, 15))

        time_frame = ttk.Frame(self)
        time_frame.pack(fill="x", pady=(0, 15))
        ttk.Label(time_frame, text="Début (sec) :").grid(row=0, column=0, sticky="w")
        self.start_var = tk.DoubleVar(value=0)
        ttk.Entry(time_frame, textvariable=self.start_var, width=8).grid(row=0, column=1, padx=(6, 20))

        ttk.Label(time_frame, text="Fin (sec) :").grid(row=0, column=2, sticky="w")
        self.end_var = tk.DoubleVar(value=15)
        ttk.Entry(time_frame, textvariable=self.end_var, width=8).grid(row=0, column=3, padx=(6, 20))

        ttk.Label(time_frame, text="Format :").grid(row=0, column=4, sticky="w")
        self.ratio = tk.StringVar(value="9:16")
        ttk.Combobox(
            time_frame, textvariable=self.ratio, state="readonly", width=6,
            values=["9:16", "1:1", "4:5", "16:9"]
        ).grid(row=0, column=5, padx=(6, 0))

        ttk.Label(self, text="Texte à incruster (optionnel) :", font=("Segoe UI", 11, "bold")).pack(
            anchor="w", pady=(10, 4))
        self.text_entry = ttk.Entry(self)
        self.text_entry.pack(fill="x")

        pos_frame = ttk.Frame(self)
        pos_frame.pack(fill="x", pady=(8, 15))
        ttk.Label(pos_frame, text="Position du texte :").pack(side="left")
        self.text_pos = tk.StringVar(value="bottom")
        ttk.Combobox(
            pos_frame, textvariable=self.text_pos, state="readonly", width=10,
            values=["top", "center", "bottom"]
        ).pack(side="left", padx=(6, 0))

        music_frame = ttk.Frame(self)
        music_frame.pack(fill="x", pady=(0, 15))
        ttk.Button(music_frame, text="🎵 Choisir une musique (optionnel)",
                   command=self.choose_music).pack(side="left")
        self.music_label = ttk.Label(music_frame, text="Aucune musique sélectionnée", foreground="#555")
        self.music_label.pack(side="left", padx=(10, 0))

        self.export_btn = ttk.Button(self, text="🎬 Exporter le short", command=self.start_export)
        self.export_btn.pack(anchor="w", pady=(0, 10))

        self.status_label = ttk.Label(self, text="", foreground="#555")
        self.status_label.pack(anchor="w")

        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill="x", pady=(6, 10))

        ttk.Button(
            self, text="Ouvrir le dossier des résultats", command=self.open_outputs_folder
        ).pack(anchor="w")

        self.refresh_videos()

    def refresh_videos(self):
        videos = downloader.list_downloaded_videos()
        self.video_combo["values"] = videos
        if videos and not self.video_combo.get():
            self.video_combo.current(0)

    def choose_music(self):
        path = filedialog.askopenfilename(
            title="Choisir un fichier audio",
            filetypes=[("Fichiers audio", "*.mp3 *.wav *.m4a *.aac")]
        )
        if path:
            self.music_path = path
            self.music_label.config(text=os.path.basename(path))

    def open_outputs_folder(self):
        path = editor.ensure_output_dir()
        try:
            os.startfile(path)
        except AttributeError:
            os.system(f'open "{path}"' if os.uname().sysname == "Darwin" else f'xdg-open "{path}"')

    def start_export(self):
        video_name = self.video_combo.get()
        if not video_name:
            messagebox.showwarning("Aucune vidéo", "Choisis d'abord une vidéo téléchargée.")
            return

        source_path = os.path.join(downloader.DOWNLOADS_DIR, video_name)
        start, end = self.start_var.get(), self.end_var.get()
        if end <= start:
            messagebox.showwarning("Durée invalide", "Le temps de fin doit être après le début.")
            return

        text = self.text_entry.get().strip() or None
        ratio = self.ratio.get()
        text_pos = self.text_pos.get()
        music_path = self.music_path

        self.export_btn.config(state="disabled")
        self.progress.start(10)

        def worker():
            try:
                def on_progress(msg):
                    self.status_label.config(text=msg)

                base_name = os.path.splitext(video_name)[0]
                output_name = f"{base_name}_manuel_{int(start)}-{int(end)}.mp4"

                editor.create_short(
                    source_path, start, end, output_name,
                    ratio=ratio, text=text, text_position=text_pos,
                    music_path=music_path, progress_callback=on_progress
                )
                self.status_label.config(text=f"Export terminé : {output_name}")
                messagebox.showinfo("Succès", f"Short exporté :\n{output_name}")
            except Exception as e:
                messagebox.showerror("Erreur", str(e))
                self.status_label.config(text="Échec de l'export.")
            finally:
                self.progress.stop()
                self.export_btn.config(state="normal")

        threading.Thread(target=worker, daemon=True).start()


if __name__ == "__main__":
    app = ShortsStudioApp()
    app.mainloop()
