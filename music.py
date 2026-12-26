import numpy as np

SR = 44100
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

TUNE = [
    (0.0, "E5", 0.5), (0.5, "E5", 0.5), (1.0, "E5", 1.0),
    (2.0, "E5", 0.5), (2.5, "E5", 0.5), (3.0, "E5", 1.0),
    (4.0, "E5", 0.5), (4.5, "G5", 0.5), (5.0, "C5", 0.75), (5.75, "D5", 0.25),
    (6.0, "E5", 2.0),
    (8.0, "F5", 0.5), (8.5, "F5", 0.5), (9.0, "F5", 0.75), (9.75, "F5", 0.25),
    (10.0, "F5", 0.5), (10.5, "E5", 0.5), (11.0, "E5", 0.5), (11.5, "E5", 0.5),
    (12.0, "E5", 0.5), (12.5, "D5", 0.5), (13.0, "D5", 0.5), (13.5, "E5", 0.5),
    (14.0, "D5", 1.0), (15.0, "G5", 1.0),
]


def hz(name):
    semi = STEPS[name[0]] + (1 if "#" in name else 0) + 12 * (int(name[-1]) - 4)
    return 440.0 * (2.0 ** ((semi - 9) / 12.0))


def tine(freq, dur=2.2):
    t = np.arange(int(SR * dur)) / SR
    w = 2.0 * np.pi * freq * t
    y = (
        np.sin(w) * np.exp(-t / 1.1)
        + 0.28 * np.sin(2.0 * w) * np.exp(-t / 0.45)
        + 0.12 * np.sin(3.0 * w) * np.exp(-t / 0.22)
    )
    return (y * 0.25).astype(np.float32)


def generate_music_box():
    beat_sec = 0.48
    total_len = int(SR * (18.0 * beat_sec + 2.5))
    out = np.zeros(total_len, dtype=np.float32)
    cache = {}

    for beat, note, _ in TUNE:
        f = hz(note)
        if f not in cache:
            cache[f] = tine(f)
        y = cache[f]
        idx = int(beat * beat_sec * SR)
        end = min(total_len, idx + len(y))
        out[idx:end] += y[:end - idx]

    out = np.clip(out, -0.95, 0.95)
    stereo = np.stack([out, out], axis=1)
    return (stereo * 32767).astype(np.int16)