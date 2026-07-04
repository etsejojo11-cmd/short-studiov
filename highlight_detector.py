"""
Détection automatique de "highlights" (passages les plus intenses) dans une vidéo,
en se basant sur l'énergie audio (volume). Les pics de volume correspondent souvent
aux moments les plus intenses/drôles/marquants d'une vidéo (cris, rires, punchlines,
musique qui monte, effets sonores...).

C'est une heuristique simple mais efficace et rapide, qui ne nécessite pas de
modèle d'IA ni de connexion internet.
"""

import numpy as np
from moviepy.editor import VideoFileClip


def _to_soundarray_safe(audio, fps=22050):
    """
    Remplace audio.to_soundarray(), qui plante avec numpy >= 2.0 à cause d'un
    np.vstack appelé sur un générateur (incompatibilité moviepy 1.0.3 / numpy 2.x).
    On reproduit la même logique manuellement, en forçant une vraie liste.
    """
    chunks = list(audio.iter_chunks(fps=fps, quantize=False, nbytes=2, chunksize=fps))
    if not chunks:
        return np.zeros((0,))
    return np.vstack(chunks)


def _compute_audio_energy(audio, fps=22050, window_sec=1.0):
    """Calcule l'énergie (RMS) du son sur des fenêtres de `window_sec` secondes."""
    array = _to_soundarray_safe(audio, fps=fps)
    if array.ndim == 2:
        array = array.mean(axis=1)  # mono

    window_size = int(fps * window_sec)
    n_windows = max(1, len(array) // window_size)

    energies = np.zeros(n_windows)
    for i in range(n_windows):
        chunk = array[i * window_size:(i + 1) * window_size]
        energies[i] = np.sqrt(np.mean(chunk.astype(np.float64) ** 2))

    return energies  # une valeur d'énergie par seconde (environ)


def find_highlights(video_path, clip_duration=30, max_clips=3, min_gap=15):
    """
    Analyse la vidéo et retourne une liste de segments (start, end) en secondes,
    correspondant aux passages les plus "intenses" du point de vue audio.

    - clip_duration : durée en secondes de chaque short généré
    - max_clips : nombre maximum de shorts à proposer
    - min_gap : écart minimum (en secondes) entre deux highlights, pour éviter
      les doublons trop proches
    """
    clip = VideoFileClip(video_path)
    try:
        duration = clip.duration
        if clip.audio is None:
            # Pas de son -> on répartit uniformément
            clip.close()
            return _fallback_uniform_segments(duration, clip_duration, max_clips)

        energies = _compute_audio_energy(clip.audio)
    finally:
        clip.close()

    if len(energies) == 0:
        return _fallback_uniform_segments(duration, clip_duration, max_clips)

    # On trie les secondes par énergie décroissante
    order = np.argsort(energies)[::-1]

    chosen_centers = []
    for idx in order:
        second = float(idx)
        if all(abs(second - c) >= min_gap for c in chosen_centers):
            chosen_centers.append(second)
        if len(chosen_centers) >= max_clips:
            break

    segments = []
    for center in sorted(chosen_centers):
        half = clip_duration / 2
        start = max(0, center - half)
        end = min(duration, start + clip_duration)
        start = max(0, end - clip_duration)  # recolle au bord si on est en fin de vidéo
        segments.append((round(start, 2), round(end, 2)))

    return segments


def _fallback_uniform_segments(duration, clip_duration, max_clips):
    """Si l'analyse audio échoue, on répartit les shorts uniformément dans la vidéo."""
    segments = []
    if duration <= clip_duration:
        return [(0, duration)]

    step = duration / (max_clips + 1)
    for i in range(1, max_clips + 1):
        center = step * i
        start = max(0, center - clip_duration / 2)
        end = min(duration, start + clip_duration)
        start = max(0, end - clip_duration)
        segments.append((round(start, 2), round(end, 2)))
    return segments
