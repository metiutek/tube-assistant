"""Scelta della traccia prima di chiamare un servizio vocale."""
import os
import re
import subprocess
import tempfile
from pathlib import Path

from moduli.ffmpeg_utils import ffmpeg_path


def anticipa_clip():
    from moduli.video_ai import sorgente_video
    mode = os.getenv("VIDEO_AUDIO", "auto").strip().lower()
    if mode not in ("auto", "native", "tts"):
        raise ValueError("VIDEO_AUDIO deve essere auto, native o tts")
    return mode == "native" or (mode == "auto" and sorgente_video() != "pexels")


def udibile(path):
    # Anche un file muto può contenere una traccia AAC di soli zeri.
    result = subprocess.run(
        [ffmpeg_path(), "-nostdin", "-hide_banner", "-i", path, "-map", "0:a:0?",
         "-vn", "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, timeout=120)
    log = result.stderr.decode(errors="replace")
    if "Audio:" not in log and "Video:" in log:
        return False
    peak = re.search(r"max_volume: ([-.0-9]+) dB", log)
    if result.returncode or not peak:
        raise RuntimeError(f"Impossibile verificare l'audio di {path}")
    return float(peak[1]) > -70


def scegli_native(clips):
    native = {k: p for k, p in clips.items() if k.startswith("ai#") and udibile(p)}
    if not native and os.getenv("VIDEO_AUDIO", "").strip().lower() == "native":
        raise RuntimeError("Nessuna clip AI con audio udibile. Verifica il modello o scegli auto.")
    if native:
        print(f"Audio originale di {len(native)} clip AI su {len(clips)}. "
              "Escludo clip mute e stock, voce sintetica e musica.", flush=True)
    return native


def monta_native(clips, output):
    from moduli.montaggio import OUTPUT_W, OUTPUT_H, OUTPUT_FPS, FFMPEG_THREADS, _media_duration
    size = f"{OUTPUT_W}:{OUTPUT_H}"
    vf = (f"scale={size}:force_original_aspect_ratio=decrease,"
          f"pad={size}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={OUTPUT_FPS},format=yuv420p")
    cmd = [ffmpeg_path(), "-nostdin", "-loglevel", "error", "-y"]
    with tempfile.TemporaryDirectory(dir=Path(output).parent) as tmp:
        playlist = Path(tmp, "clips.txt")
        with playlist.open("w", encoding="utf8") as file:
            for i, path in enumerate(clips.values()):
                # PCM intermedio evita il ritardo introdotto da ogni encoder AAC.
                part = Path(tmp, f"{i}.mov")
                subprocess.run(cmd + ["-i", path, "-map", "0:v:0", "-map", "0:a:0",
                    "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                    "-threads", str(FFMPEG_THREADS), "-c:a", "pcm_s16le", "-ar", "48000",
                    "-ac", "2", "-af", "apad", "-t", str(_media_duration(path)), str(part)],
                    check=True, timeout=600)
                file.write(f"file '{part.name}'\n")
        final = Path(tmp, "final.mp4")
        subprocess.run(cmd + ["-f", "concat", "-i", str(playlist), "-c:v", "copy", "-c:a", "aac",
                              "-movflags", "+faststart", str(final)], check=True, timeout=600)
        os.replace(final, output)
