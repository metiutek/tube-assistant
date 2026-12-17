import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from moduli import audio, audio_nativo, montaggio, thumbnail
from moduli.ffmpeg_utils import ffmpeg_path


class Media(unittest.TestCase):
    def test_native_required(self):
        with patch.dict(os.environ, VIDEO_AUDIO="native"):
            with self.assertRaises(RuntimeError):
                audio_nativo.scegli_native({"stock": "x"})

    def test_local_failure_stays_local(self):
        with patch.dict(os.environ, IMAGE_PROVIDER="local"), tempfile.TemporaryDirectory() as tmp:
            with patch("requests.post", side_effect=RuntimeError), patch("requests.get") as get, \
                    patch.object(thumbnail, "_fetch_image_da_clip", side_effect=RuntimeError):
                thumbnail.genera_thumbnail("Test", str(Path(tmp, "cover.jpg")))
                get.assert_not_called()

    def test_voice_settings(self):
        with patch.dict(os.environ, TTS_PROVIDER="compatible", TTS_BASE_URL="http://localhost/v1/",
                        TTS_MODEL="test", TTS_VOICE="it", TTS_API_KEY="key"), \
                patch("requests.post", side_effect=RuntimeError) as post, patch.object(audio, "_edge_tts") as edge:
            with self.assertRaises(RuntimeError):
                audio.genera_audio("Ciao", "voice.mp3")
            edge.assert_not_called()
            self.assertEqual(post.call_args.args[0], "http://localhost/v1/audio/speech")
            self.assertEqual(post.call_args.kwargs["json"]["voice"], "it")
            self.assertEqual(post.call_args.kwargs["json"]["model"], "test")

    def test_render(self):
        try:
            ff = ffmpeg_path()
        except FileNotFoundError:
            self.skipTest("FFmpeg mancante")
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, VIDEO_AUDIO="auto"), \
                patch.multiple(montaggio, OUTPUT_W=160, OUTPUT_H=90, OUTPUT_FPS=24):
            clips = {}
            for i, source in enumerate(["sine=frequency=440", "anullsrc", None, "sine=frequency=880"]):
                path = str(Path(tmp, f"{i}.mp4"))
                cmd = [ff, "-v", "error", "-f", "lavfi", "-i", "color=s=160x90"]
                if source:
                    cmd += ["-f", "lavfi", "-i", source]
                subprocess.run(cmd + ["-t", "0.5", path], check=True, timeout=30)
                clips[f"ai#{i}"] = path
            selected = audio_nativo.scegli_native(clips)
            self.assertEqual(list(selected), ["ai#0", "ai#3"])
            dest = str(Path(tmp, "output.mp4"))
            montaggio.monta_video(None, list(selected), selected, dest)
            self.assertTrue(audio_nativo.udibile(dest))
            self.assertAlmostEqual(montaggio._media_duration(dest), 1, delta=.15)
            cover = str(Path(tmp, "cover.jpg"))
            with patch.dict(os.environ, IMAGE_PROVIDER="frame"), patch("requests.post") as post:
                thumbnail.genera_thumbnail("Test", cover, video_path=dest)
                post.assert_not_called()
                self.assertTrue(Path(cover).is_file())
            response = Mock(content=subprocess.check_output(
                [ff, "-v", "error", "-i", dest, "-vn", "-f", "mp3", "-"]))
            with patch.dict(os.environ, TTS_PROVIDER="local"), patch("requests.post", return_value=response):
                voice = str(Path(tmp, "test.mp3"))
                audio.genera_audio("Ciao mondo", voice)
                self.assertTrue(audio_nativo.udibile(voice))
