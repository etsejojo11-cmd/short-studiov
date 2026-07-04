"""
Module de téléchargement de vidéos depuis YouTube, TikTok, Instagram, etc.
Utilise yt-dlp (open-source, gère des centaines de sites).
"""

import os
import yt_dlp


DOWNLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


def ensure_downloads_dir():
    os.makedirs(DOWNLOADS_DIR, exist_ok=True)
    return DOWNLOADS_DIR


def download_video(url, progress_callback=None):
    """
    Télécharge une vidéo depuis une URL (YouTube, TikTok, Instagram, ...).

    progress_callback(percent: float, status_text: str) est appelé régulièrement
    pour permettre de mettre à jour une barre de progression dans l'interface.

    Retourne le chemin complet du fichier vidéo téléchargé.
    """
    ensure_downloads_dir()

    def hook(d):
        if progress_callback is None:
            return
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate")
            downloaded = d.get("downloaded_bytes", 0)
            if total:
                percent = downloaded / total * 100
            else:
                percent = 0
            speed = d.get("speed")
            speed_txt = f"{speed / 1024 / 1024:.1f} Mo/s" if speed else ""
            progress_callback(percent, f"Téléchargement... {speed_txt}")
        elif d["status"] == "finished":
            progress_callback(100, "Conversion en cours...")

    ydl_opts = {
        "outtmpl": os.path.join(DOWNLOADS_DIR, "%(title).80s.%(ext)s"),
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "progress_hooks": [hook],
        "noplaylist": True,
        "restrictfilenames": True,
        "quiet": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        filepath = ydl.prepare_filename(info)
        # Si le merge a changé l'extension en .mp4
        base, _ = os.path.splitext(filepath)
        mp4_path = base + ".mp4"
        if os.path.exists(mp4_path):
            return mp4_path
        return filepath


def list_downloaded_videos():
    ensure_downloads_dir()
    exts = (".mp4", ".mkv", ".webm", ".mov")
    return sorted(
        f for f in os.listdir(DOWNLOADS_DIR) if f.lower().endswith(exts)
    )
