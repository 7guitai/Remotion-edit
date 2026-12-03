"""曲（オリジナル）: D メジャー、8分音符 64 個のオルゴール風アルペジオ。1音 = ビー玉が1回バーに当たる。"""
BEAT = 0.32   # 8分音符の長さ（秒）≒ 94 BPM

BARS = [
    "D5 F#5 A5 D6 E6 D6 A5 F#5",    # D
    "G5 B5 D6 G6 F#6 D6 B5 G5",     # G
    "E5 G5 B5 E6 F#6 E6 B5 G5",     # Em
    "A5 C#6 E6 A6 G6 E6 C#6 A5",    # A
    "B5 D6 F#6 B6 A6 F#6 D6 B5",    # Bm
    "G5 B5 D6 G6 A6 G6 D6 B5",      # G
    "E5 G5 B5 E6 A5 C#6 E6 G6",     # Em → A
    "F#6 E6 D6 C#6 D6 A5 F#5 D5",   # D
]
NOTES = " ".join(BARS).split()
_NAMES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}


def midi_of(n):
    name, octv = n[:-1], int(n[-1])
    return 12 * (octv + 1) + _NAMES[name]


def note_freq(n):
    return 440.0 * 2 ** ((midi_of(n) - 69) / 12)
