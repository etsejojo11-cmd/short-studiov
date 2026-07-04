"""
Fonctions de montage vidéo : découpe, recadrage vertical, ajout de texte,
ajout de musique de fond, export final.

Le texte est dessiné avec Pillow (pas besoin d'ImageMagick, contrairement au
TextClip par défaut de moviepy), ce qui évite des soucis d'installation.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import (
    VideoFileClip,
    ImageClip,
    CompositeVideoClip,
    CompositeAudioClip,
    AudioFileClip,
    afx,
)

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")


def ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    return OUTPUT_DIR


def crop_to_vertical(clip, target_ratio=9 / 16):
    """Recadre (centre) une vidéo au format vertical 9:16 (ou autre ratio)."""
    w, h = clip.size
    current_ratio = w / h

    if abs(current_ratio - target_ratio) < 1e-2:
        return clip  # déjà au bon ratio

    if current_ratio > target_ratio:
        # trop large -> on rogne les côtés
        new_w = int(h * target_ratio)
        x1 = (w - new_w) // 2
        return clip.crop(x1=x1, y1=0, x2=x1 + new_w, y2=h)
    else:
        # trop haut/étroit -> on rogne haut/bas
        new_h = int(w / target_ratio)
        y1 = (h - new_h) // 2
        return clip.crop(x1=0, y1=y1, x2=w, y2=y1 + new_h)


def crop_to_ratio(clip, ratio_name="9:16"):
    ratios = {"9:16": 9 / 16, "1:1": 1.0, "16:9": 16 / 9, "4:5": 4 / 5}
    return crop_to_vertical(clip, ratios.get(ratio_name, 9 / 16))


def _make_text_image(text, video_width, font_size=60, color="white",
                      stroke_color="black", stroke_width=3, max_width_ratio=0.9):
    """Dessine le texte (avec retour à la ligne automatique) sur une image transparente."""
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", font_size)
    except Exception:
        font = ImageFont.load_default()

    max_width = int(video_width * max_width_ratio)

    # Découpage en lignes pour respecter la largeur max
    words = text.split()
    lines = []
    current_line = ""
    dummy_img = Image.new("RGBA", (10, 10))
    draw = ImageDraw.Draw(dummy_img)

    for word in words:
        test_line = (current_line + " " + word).strip()
        bbox = draw.textbbox((0, 0), test_line, font=font, stroke_width=stroke_width)
        if bbox[2] - bbox[0] <= max_width or not current_line:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    line_height = font_size + 14
    img_height = line_height * len(lines) + 20
    img = Image.new("RGBA", (video_width, img_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    y = 10
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font, stroke_width=stroke_width)
        text_w = bbox[2] - bbox[0]
        x = (video_width - text_w) // 2
        draw.text((x, y), line, font=font, fill=color,
                   stroke_width=stroke_width, stroke_fill=stroke_color)
        y += line_height

    return np.array(img)


def add_text_overlay(clip, text, position="bottom", font_size=60, color="white"):
    """Ajoute un texte (sous-titre / accroche) incrusté sur toute la durée du clip."""
    if not text:
        return clip

    text_array = _make_text_image(text, clip.w, font_size=font_size, color=color)
    text_clip = ImageClip(text_array).set_duration(clip.duration)

    if position == "top":
        text_clip = text_clip.set_position(("center", int(clip.h * 0.08)))
    elif position == "center":
        text_clip = text_clip.set_position("center")
    else:  # bottom
        text_clip = text_clip.set_position(("center", int(clip.h * 0.78)))

    return CompositeVideoClip([clip, text_clip])


def add_background_music(clip, music_path, music_volume=0.25, original_volume=1.0):
    """Mixe une musique de fond avec l'audio original de la vidéo."""
    if not music_path or not os.path.exists(music_path):
        return clip

    music = AudioFileClip(music_path).fx(afx.audio_loop, duration=clip.duration)
    music = music.volumex(music_volume)

    if clip.audio is not None:
        original = clip.audio.volumex(original_volume)
        final_audio = CompositeAudioClip([original, music])
    else:
        final_audio = music

    return clip.set_audio(final_audio)


def create_short(
    source_path,
    start,
    end,
    output_name,
    ratio="9:16",
    text=None,
    text_position="bottom",
    music_path=None,
    music_volume=0.25,
    progress_callback=None,
):
    """
    Fonction principale : découpe un segment, le recadre, ajoute texte/musique,
    et exporte le résultat en .mp4 dans le dossier outputs/.
    """
    ensure_output_dir()
    if progress_callback:
        progress_callback("Chargement de la vidéo...")

    clip = VideoFileClip(source_path).subclip(start, end)

    if progress_callback:
        progress_callback("Recadrage au format vertical...")
    clip = crop_to_ratio(clip, ratio)

    if text:
        if progress_callback:
            progress_callback("Ajout du texte...")
        clip = add_text_overlay(clip, text, position=text_position)

    if music_path:
        if progress_callback:
            progress_callback("Ajout de la musique...")
        clip = add_background_music(clip, music_path, music_volume=music_volume)

    output_path = os.path.join(OUTPUT_DIR, output_name)

    if progress_callback:
        progress_callback("Export final (cela peut prendre un moment)...")

    clip.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=clip.fps or 30,
        preset="medium",
        threads=4,
        logger=None,
    )
    clip.close()

    if progress_callback:
        progress_callback("Terminé !")

    return output_path


def get_video_duration(path):
    clip = VideoFileClip(path)
    d = clip.duration
    clip.close()
    return d
