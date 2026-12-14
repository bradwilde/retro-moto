"""Record 30 seconds of Retro Moto from six button-driven PyBoy takes.

Run python design/demo.py from the project root after building RetroMoto.gbc.
Uses PyBoy 2.7, NumPy and FFmpeg with libx264. Set FFMPEG to choose the binary.
No save files, emulator memory writes or debugger input are used.
"""
from io import BytesIO
from hashlib import sha256
import os
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import numpy as np
from pyboy import PyBoy

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build"
FPS, HZ = 60, 48000
SAMPLES = HZ // FPS
# Course index, first frame, length, and button taps (frame, button, duration).
# Negative frames on the first race include the tail of the starting lights.
TAKES = (
    ("Title", None, 88, 112, ()),
    ("Sunspoke", 0, -24, 408, ((0, "b", 67), (294, "down", 4))),
    ("Pinecrest", 1, 88, 208, ((0, "b", 60), (25, "down", 4),
                                (184, "up", 4), (255, "b", 101))),
    ("Neon Pier", 2, 90, 348, ((200, "b", 66), (205, "down", 4), (284, "up", 4))),
    ("Skyway", 4, 110, 420, ((0, "b", 66), (28, "down", 4), (310, "b", 93),
                              (424, "left", 2), (458, "up", 4))),
    ("Ember Pass", 3, 2067, 304, ((18, "down", 4), (2144, "left", 24))),
)


def text_row(game, start):
    cells = game.memory[start:start + 20]
    return "".join(chr(i - 160) if i >= 192 else " " for i in cells).strip()


def capture(rom, name, course, start, length, buttons, video, audio):
    gb = PyBoy(BytesIO(rom), window="null", sound_emulated=True, sound_sample_rate=HZ)
    gb.set_emulation_speed(0)
    samples, events = [], set()
    ranks = []
    previous = None
    try:
        if course is not None:
            gb.tick(180)
            for key in ["start", "a", "down", "a"] + ["right"] * course + ["a"]:
                gb.button(key, delay=4)
                gb.tick(18)
            gb.tick((80 if course == 0 else 105) + min(0, start))
        for f in range(min(0, start), start + length):
            if course is not None and f == 0:
                gb.button_press("a")
            if course == 3 and f <= 2100 and f % 150 == 0:
                gb.button("b", delay=72)
            for when, key, duration in buttons:
                if f == when:
                    gb.button(key, delay=duration)
            gb.tick(1, True, True)
            if f < start:
                continue
            hud = text_row(gb, 0x9c40)
            if hud[1:3] == "/4":
                events.add(hud[4:].strip())
                if not ranks or hud[0] != ranks[-1]:
                    ranks.append(hud[0])
            frame = gb.screen.ndarray[:, :, :3].copy()
            # Keep the last full frame through LCD-off scene changes.
            if frame.std() < 2:
                assert previous is not None
                frame = previous
            previous = frame
            video.write(frame.tobytes())
            samples.append(gb.sound.ndarray[:SAMPLES].copy())
        if name == "Ember Pass":
            assert "YOU WIN" in text_row(gb, 0x9800 + 6*32)
            assert "GOLD" in text_row(gb, 0x9800 + 8*32)
    finally:
        gb.stop(save=False)

    required = {
        "Sunspoke": {"DRAFT READY", "SLINGSHOT!"},
        "Pinecrest": {"CLEAN LANDING"},
        "Neon Pier": {"LOOP BONUS", "SPEED BOOST"},
        "Skyway": {"SKIMMING WHOOPS", "TRIPLE BOOST!"},
        "Ember Pass": {"WHEELIE", "TRIPLE BOOST!"},
    }
    assert required.get(name, set()) <= events, (name, sorted(events))
    if course == 0:
        assert "4321" in "".join(ranks), ranks
    data = np.concatenate(samples).astype("<f4") / 128
    # The LCD transition into the results can produce one short audio block.
    # Add the missing fraction of a frame after the final fade.
    padding = length * SAMPLES - len(data)
    assert 0 <= padding < SAMPLES and data.shape[1] == 2 and data.std() > .003
    # Short de-click envelopes at the cuts, and a longer release on the podium.
    fade = HZ // 125
    tail = HZ // 3 if course == 3 else fade
    data[:fade] *= np.linspace(0, 1, fade)[:, None]
    data[-tail:] *= np.linspace(1, 0, tail)[:, None]
    audio.write(data.tobytes())
    audio.write(bytes(padding * 2 * data.itemsize))
    print(name, length, "frames", " ".join(ranks))


def main():
    rom = (OUT / "RetroMoto.gbc").read_bytes()
    print("Cartridge SHA-256", sha256(rom).hexdigest())
    with TemporaryDirectory(dir=OUT) as temp:
        video, audio = Path(temp) / "video.rgb", Path(temp) / "audio.f32"
        with video.open("wb") as v, audio.open("wb") as a:
            for take in TAKES:
                capture(rom, *take, v, a)
        assert video.stat().st_size == 160 * 144 * 3 * FPS * 30
        assert audio.stat().st_size == HZ * 2 * 4 * 30
        cuts = np.cumsum([0] + [t[3] for t in TAKES[:-1]]) / FPS
        run([
            os.getenv("FFMPEG", "ffmpeg"), "-hide_banner", "-loglevel", "error", "-y",
            "-f", "rawvideo", "-pixel_format", "rgb24", "-s", "160x144",
            "-r", str(FPS), "-i", str(video),
            "-f", "f32le", "-ar", str(HZ), "-ac", "2", "-i", str(audio),
            "-vf", "scale=1280:1152:flags=neighbor:out_color_matrix=bt709,format=yuv420p",
            "-c:v", "libx264", "-threads", "5", "-preset", "fast", "-crf", "16",
            "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
            "-color_trc", "bt709", "-force_key_frames", ",".join(map(str, cuts)),
            "-af", "highpass=f=30,volume=15dB,alimiter=limit=0.88:level=0:latency=1",
            "-c:a", "aac", "-ar", str(HZ), "-b:a", "192k", "-movflags", "+faststart",
            "-metadata", "title=Retro Moto | Five tracks in 30 seconds",
            "-metadata", "artist=Brad Wilde", "-t", "30", str(OUT / "Retro-Moto-Demo.mp4"),
        ], check=True)


if __name__ == "__main__":
    main()
