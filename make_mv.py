from __future__ import annotations

import argparse
import math
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import moderngl
import numpy as np
from PIL import Image

from film.handwriting import signature
from film.kinetic.renderer import Stage
from film.lettering import SUBTITLES
from ocean import swell_volume

WIDTH, HEIGHT = 1920, 1080
FPS = 60
ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Lyric:
    start: float
    end: float
    japanese: str
    chinese: str
    answer: float = 0.0


# The MP3 contains separate bilingual LRC blocks. Retain their instrumental gaps.
TITLE = Lyric(9.70, 19.25, "PLANETES", "EGOIST")
LYRICS = [Lyric(*row) for row in SUBTITLES.get("lines", [])]


def sand_writing() -> np.ndarray:
    """Trace 'Hello' with a fingertip. Store groove depth and first contact time."""
    path, times = (np.concatenate(parts) for parts in zip(*signature()))
    field = np.zeros((512, 1536, 2), np.float32)
    field[:, :, 1] = 1
    for (x, y), progress in zip(path*2, times):
        ix, iy = round(x), round(y)
        patch = field[iy-20:iy+21, ix-20:ix+21]
        yy, xx = np.ogrid[iy-20:iy+21, ix-20:ix+21]
        radius = 13.1+1.38*math.sin(39*progress)+.79*math.cos(72*progress)
        depth = np.maximum(0, 1-((xx-x)**2+(yy-y)**2)/radius**2)
        patch[..., 0] = np.maximum(patch[..., 0], depth)
        patch[..., 1] = np.where(depth > 0, np.minimum(patch[..., 1], progress), patch[..., 1])
    # Premultiply so filtering cannot pull a future stroke into a completed letter.
    field[..., 1] *= field[..., 0]
    return field.astype('f2')


def receiver(samples: np.ndarray) -> np.ndarray:
    """Track the keyed 600 Hz tone separately from the broadband static, at 240 Hz."""
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(samples[:240000], 360), 720)[::100]
    fft = abs(np.fft.rfft(frames * np.hanning(720)))
    carrier = np.clip((fft[:, 18] - 1.8) / 17, 0, 1)
    carrier[2040:] = 0
    onset = np.maximum(0., np.diff(carrier, prepend=0))
    attack = np.convolve(onset, np.exp(-np.arange(64) / 15), 'full')[:len(frames)]
    static = np.linalg.norm(fft[:, 36:106], axis=1)
    noise = np.clip(static / np.percentile(static[:2010], 96), 0, 1)
    return np.stack([carrier, attack, noise], axis=1).astype('f4')


def audio_levels(path: Path, seconds: float) -> tuple[np.ndarray, np.ndarray]:
    """Return bass, level and transients at 60 Hz plus the opening transmission."""
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1",
        "-ar", "24000", "-f", "f32le", "pipe:1",
    ]
    samples = np.frombuffer(subprocess.check_output(cmd), dtype="<f4")
    count = math.ceil(seconds * FPS)
    frames = np.lib.stride_tricks.sliding_window_view(np.pad(samples, (800, 1200)), 1600)[::400][:count]
    power = np.empty((len(frames), 3), dtype=np.float32)
    window = np.hanning(1600).astype(np.float32)
    for first in range(0, len(frames), 384):
        group = frames[first:first + 384]
        fft = abs(np.fft.rfft(group * window)) ** 2
        power[first:first + len(group)] = np.stack([
            fft[:, 2:11].sum(1), fft.sum(1), fft[:, 240:].sum(1)
        ], axis=1)
    low, high = np.quantile(power, (.09, .979), axis=0)
    levels = np.sqrt(np.clip((power - low) / np.maximum(high - low, 1e-6), 0, 1))
    for i, span in enumerate((13, 31, 9)):
        kernel = np.hanning(span)
        levels[:, i] = np.convolve(levels[:, i], kernel / kernel.sum(), "same")
    return levels, receiver(samples)


class Movie:
    def __init__(self, width: int, height: int, audio_path: Path):
        self.size = width, height
        self.audio_path = audio_path
        self.duration = get_duration(audio_path)
        self.levels, radio = audio_levels(audio_path, self.duration)
        self.gl = moderngl.create_standalone_context(require=330)
        print(self.gl.info["GL_RENDERER"], flush=True)
        self.stage = Stage(self.gl, self.size, radio, sand_writing(), swell_volume(),
                           [TITLE, *LYRICS], supersample=True)
        self.final_buffer = self.stage.output

    def draw(self, seconds: float, sound: tuple[float, float, float]) -> None:
        self.stage.draw(seconds, sound)

    def render(self, time: float, energy: float | None = None) -> Image.Image:
        sound = self.levels[min(round(time * FPS), len(self.levels) - 1)]
        if energy is not None:
            sound = (energy, energy, energy)
        self.draw(time, tuple(sound))
        return Image.frombytes("RGBA", self.size, self.final_buffer.read(components=4))

    def render_video(self, output_path: Path, duration: float, crf: int, preset: str, encoder: str) -> None:
        frames = math.ceil(duration * FPS)
        if encoder == "h264_nvenc":
            codec = [
                "-c:v", encoder, "-preset", "p6", "-rc", "vbr", "-cq", str(crf), "-b:v", "0",
                "-spatial-aq", "1", "-aq-strength", "7", "-bf", "3", "-rc-lookahead", "24",
            ]
        else:
            # Keep fine spray and high-motion ice from being quantized more
            # heavily than quiet close-ups. AQ also protects the dark skies.
            codec = [
                "-c:v", encoder, "-preset", preset, "-crf", str(crf),
                "-x264-params", "ref=4:qcomp=0.74:aq-mode=3:aq-strength=0.78",
            ]
        width, height = self.size
        with tempfile.TemporaryDirectory(dir=output_path.parent, prefix="mv-") as folder:
            movie_path = Path(folder) / output_path.name
            args = [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo",
                "-pix_fmt", "rgba", "-s", f"{width}x{height}", "-r", str(FPS), "-i", "pipe:0",
                # Trim only the audio input. Keep the frame covering the last fractional interval.
                "-t", f"{duration:.6f}", "-i", str(self.audio_path),
                "-map", "0:v:0", "-map", "1:a:0", "-map_metadata", "-1",
                "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                *codec, "-g", "180", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
                "-color_primaries", "bt709", "-color_trc", "bt709",
                "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
                "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart",
                "-metadata", "title=Planetes", "-metadata", "artist=EGOIST", str(movie_path),
            ]
            start = time.monotonic()
            with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
                with process.stdin as pipe:
                    for i in range(frames):
                        self.draw(i / FPS, tuple(self.levels[i]))
                        pixels = self.final_buffer.read(components=4)
                        error = self.gl.error
                        if error != "GL_NO_ERROR":
                            raise RuntimeError(f"OpenGL frame {i} at {i/FPS:.3f}s: {error}")
                        pipe.write(pixels)
                        if (i + 1) % (FPS * 10) == 0 or i + 1 == frames:
                            speed = (i + 1) / (time.monotonic() - start)
                            print(f"{i+1}/{frames} frames | {speed:.1f} fps | {(frames-i-1)/speed:.0f}s left", flush=True)
                process.wait()
                if process.returncode:
                    raise subprocess.CalledProcessError(process.returncode, args)
            movie_path.replace(output_path)
        print(f"Saved {output_path}")


def get_duration(audio_path: Path) -> float:
    command = [
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path),
    ]
    return float(subprocess.check_output(command).strip())


def main() -> int:
    parser = argparse.ArgumentParser(description="Render the Planetes music video.")
    parser.add_argument("--audio", type=Path, default=ROOT / "Planetes - EGOIST.mp3")
    parser.add_argument("--output", type=Path, default=ROOT / "Planetes - EGOIST MV.mp4")
    parser.add_argument("--duration", type=float, help="Render the first N seconds as a preview")
    parser.add_argument("--encoder", choices=["libx264", "h264_nvenc"], default="libx264")
    parser.add_argument("--crf", type=int, default=16)
    parser.add_argument("--preset", default="veryfast", help="libx264 preset")
    args = parser.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        parser.error("ffmpeg and ffprobe must be available on PATH")
    if not args.audio.is_file():
        parser.error(f"Audio file not found: {args.audio}")
    if args.audio.resolve() == args.output.resolve():
        parser.error("Choose a separate video output path")
    if args.duration is not None and not (0 < args.duration < math.inf):
        parser.error("Duration must be positive and finite")
    movie = Movie(WIDTH, HEIGHT, args.audio.resolve())
    duration = min(args.duration or movie.duration, movie.duration)
    movie.render_video(args.output.resolve(), duration, args.crf, args.preset, args.encoder)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        print("Rendering stopped", file=sys.stderr)
        raise SystemExit(130)
