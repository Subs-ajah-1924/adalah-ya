#!/usr/bin/env python3
"""Generate crisp UI hover SFX and 3 seamlessly-looping musical BGM tracks
for Journey To The Uninu:
  1. assets/audio/sfx/ui/sfx_ui_hover.wav
  2. assets/audio/bgm/bgm_village.wav   (Main Menu & Level 1 - sunny Indonesian pentatonic adventure)
  3. assets/audio/bgm/bgm_dusk.wav      (Level 2 Intro - atmospheric twilight suspense)
  4. assets/audio/bgm/bgm_haunted.wav   (Level 2 - spooky minor music-box + haunted adventure)
"""

import os
import wave
import numpy as np

ROOT = "/home/subahehe/Documents/Game/journey-to-uninu"
SR = 44100


def save_wav(path: str, samples: np.ndarray, peak: float = 0.82) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.asarray(samples, dtype=np.float64)
    # Remove DC offset
    x = x - np.mean(x)
    m = np.max(np.abs(x))
    if m > 1e-6:
        x = x * (peak / m)
    pcm = np.clip(x * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Saved {os.path.relpath(path, ROOT):42s} ({len(pcm)/SR:.2f}s)")


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def add_marimba_note(buf: np.ndarray, start_s: float, dur_s: float, midi: float, amp: float = 0.25) -> None:
    """Warm wooden marimba / angklung-inspired plucked tone."""
    n = int(dur_s * SR)
    i0 = int(start_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    # Warm fundamental + woody 4th harmonic + soft 2nd harmonic
    sig = (
        0.72 * np.sin(2.0 * np.pi * f * t)
        + 0.20 * np.sin(2.0 * np.pi * f * 2.0 * t) * np.exp(-t * 14.0)
        + 0.08 * np.sin(2.0 * np.pi * f * 3.98 * t) * np.exp(-t * 28.0)
    )
    attack = np.minimum(t / 0.006, 1.0)
    decay = np.exp(-t * (4.2 / max(0.18, dur_s)))
    note = sig * attack * decay * amp
    end = min(len(buf), i0 + n)
    buf[i0:end] += note[: end - i0]


def add_bass_note(buf: np.ndarray, start_s: float, dur_s: float, midi: float, amp: float = 0.28) -> None:
    """Soft rounded acoustic bass pluck."""
    n = int(dur_s * SR)
    i0 = int(start_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    sig = 0.80 * np.sin(2.0 * np.pi * f * t) + 0.20 * np.sin(2.0 * np.pi * f * 2.0 * t) * np.exp(-t * 7.0)
    attack = np.minimum(t / 0.012, 1.0)
    rel = np.minimum((dur_s - t) / 0.04, 1.0)
    env = attack * np.clip(rel, 0.0, 1.0) * np.exp(-t * 2.1)
    end = min(len(buf), i0 + n)
    buf[i0:end] += (sig * env * amp)[: end - i0]


def add_pad_chord(buf: np.ndarray, start_s: float, dur_s: float, midis: list[float], amp: float = 0.09, detune: float = 0.003) -> None:
    """Warm airy string/synth pad chord."""
    n = int(dur_s * SR)
    i0 = int(start_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)
    for m in midis:
        f = midi_to_hz(m)
        sig += (
            0.45 * np.sin(2.0 * np.pi * f * t)
            + 0.28 * np.sin(2.0 * np.pi * f * (1.0 + detune) * t + 0.4)
            + 0.27 * np.sin(2.0 * np.pi * f * (1.0 - detune) * t + 1.1)
        )
    sig /= max(1, len(midis))
    attack = np.minimum(t / min(0.35, dur_s * 0.3), 1.0)
    release = np.minimum((dur_s - t) / min(0.45, dur_s * 0.35), 1.0)
    env = np.clip(attack, 0.0, 1.0) * np.clip(release, 0.0, 1.0)
    end = min(len(buf), i0 + n)
    buf[i0:end] += (sig * env * amp)[: end - i0]


def add_celesta_note(buf: np.ndarray, start_s: float, dur_s: float, midi: float, amp: float = 0.20) -> None:
    """Haunting bell-like celesta / music-box tone for Level 2."""
    n = int(dur_s * SR)
    i0 = int(start_s * SR)
    if i0 >= len(buf) or n <= 0:
        return
    t = np.arange(n, dtype=np.float64) / SR
    f = midi_to_hz(midi)
    sig = (
        0.65 * np.sin(2.0 * np.pi * f * t)
        + 0.24 * np.sin(2.0 * np.pi * f * 2.0 * t) * np.exp(-t * 3.8)
        + 0.11 * np.sin(2.0 * np.pi * f * 3.01 * t) * np.exp(-t * 7.5)
    )
    attack = np.minimum(t / 0.004, 1.0)
    decay = np.exp(-t * 2.6)
    end = min(len(buf), i0 + n)
    buf[i0:end] += (sig * attack * decay * amp)[: end - i0]


def add_soft_shaker(buf: np.ndarray, start_s: float, amp: float = 0.05, seed: int = 0) -> None:
    """Gentle acoustic shaker / percussion tick."""
    n = int(0.055 * SR)
    i0 = int(start_s * SR)
    if i0 >= len(buf):
        return
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n)
    # Simple high-pass difference for airy shaker sound
    hp = np.diff(noise, prepend=0.0)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(t / 0.005, 1.0) * np.exp(-t * 65.0)
    end = min(len(buf), i0 + n)
    buf[i0:end] += (hp * env * amp)[: end - i0]


def make_seamless_loop(buf: np.ndarray, tail_overlap_s: float = 0.25) -> np.ndarray:
    """Wrap the decay tail cleanly onto the start so the loop is 100% click-free."""
    ov = int(tail_overlap_s * SR)
    out = buf[:-ov].copy()
    out[:ov] += buf[-ov:]
    return out


def gen_ui_hover() -> None:
    dur = 0.065
    t = np.arange(int(dur * SR), dtype=np.float64) / SR
    # Soft wooden pop tick (crisp, non-fatiguing)
    f = 820.0 + 260.0 * np.exp(-t * 55.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    sig = 0.75 * np.sin(phase) + 0.25 * np.sin(phase * 2.0) * np.exp(-t * 70.0)
    env = np.minimum(t / 0.003, 1.0) * np.exp(-t * 58.0)
    save_wav(os.path.join(ROOT, "assets/audio/sfx/ui/sfx_ui_hover.wav"), sig * env, peak=0.45)


def gen_bgm_village() -> None:
    """16-bar cheerful sunny village adventure loop (C major pentatonic, 116 BPM, ~16.55s)."""
    bpm = 116.0
    beat = 60.0 / bpm
    total_beats = 32  # 8 bars of 4/4
    loop_dur = total_beats * beat
    tail = 0.6
    buf = np.zeros(int((loop_dur + tail) * SR), dtype=np.float64)

    # Chord progression (8 bars): C - G - Am - F | C - G - F - G
    chords = [
        ([60, 64, 67], 48),  # C
        ([59, 62, 67], 43),  # G
        ([57, 60, 64], 45),  # Am
        ([57, 60, 65], 41),  # F
        ([60, 64, 67], 48),  # C
        ([59, 62, 67], 43),  # G
        ([57, 60, 65], 41),  # F
        ([59, 62, 67], 43),  # G
    ]
    for bar, (notes, bass) in enumerate(chords):
        t0 = bar * 4.0 * beat
        add_pad_chord(buf, t0, 4.1 * beat, notes, amp=0.11)
        # Bouncy acoustic bass (root on 1 & 3, fifth on 2.5 & 4)
        add_bass_note(buf, t0, 1.2 * beat, bass, amp=0.28)
        add_bass_note(buf, t0 + 1.5 * beat, 0.8 * beat, bass + 7, amp=0.19)
        add_bass_note(buf, t0 + 2.0 * beat, 1.2 * beat, bass, amp=0.25)
        add_bass_note(buf, t0 + 3.0 * beat, 0.9 * beat, bass + 7, amp=0.20)
        # Light upbeat marimba accompaniment + shaker
        for step in range(8):
            ts = t0 + step * 0.5 * beat
            if step % 2 == 1:
                add_soft_shaker(buf, ts, amp=0.045, seed=bar * 10 + step)
            else:
                add_soft_shaker(buf, ts, amp=0.022, seed=bar * 10 + step)

    # Bright cheerful marimba melody (Indonesian sunny village adventure feel)
    # (beat_offset, dur_beats, midi_note)
    melody = [
        # Bar 0 (C)
        (0.0, 0.5, 72), (0.5, 0.5, 74), (1.0, 1.0, 76), (2.0, 0.5, 79), (2.5, 0.5, 76), (3.0, 1.0, 74),
        # Bar 1 (G)
        (4.0, 0.5, 74), (4.5, 0.5, 76), (5.0, 1.0, 79), (6.0, 1.0, 74), (7.0, 1.0, 71),
        # Bar 2 (Am)
        (8.0, 0.5, 72), (8.5, 0.5, 74), (9.0, 1.0, 76), (10.0, 0.5, 81), (10.5, 0.5, 79), (11.0, 1.0, 76),
        # Bar 3 (F)
        (12.0, 0.5, 77), (12.5, 0.5, 76), (13.0, 1.0, 74), (14.0, 1.5, 72), (15.5, 0.5, 74),
        # Bar 4 (C)
        (16.0, 0.5, 76), (16.5, 0.5, 79), (17.0, 1.0, 84), (18.0, 0.5, 81), (18.5, 0.5, 79), (19.0, 1.0, 76),
        # Bar 5 (G)
        (20.0, 0.5, 79), (20.5, 0.5, 76), (21.0, 1.0, 74), (22.0, 1.0, 76), (23.0, 1.0, 79),
        # Bar 6 (F)
        (24.0, 0.5, 81), (24.5, 0.5, 79), (25.0, 1.0, 77), (26.0, 0.5, 76), (26.5, 0.5, 74), (27.0, 1.0, 72),
        # Bar 7 (G -> turnaround to C)
        (28.0, 0.5, 74), (28.5, 0.5, 76), (29.0, 1.0, 79), (30.0, 1.0, 76), (31.0, 1.0, 74),
    ]
    for b_off, dur_b, midi in melody:
        add_marimba_note(buf, b_off * beat, dur_b * beat * 1.15, midi, amp=0.28)
        # Subtle harmony a third/sixth below on strong beats
        if b_off % 2.0 == 0.0:
            add_marimba_note(buf, b_off * beat, dur_b * beat * 1.1, midi - 5, amp=0.10)

    loop = make_seamless_loop(buf, tail_overlap_s=tail)
    save_wav(os.path.join(ROOT, "assets/audio/bgm/bgm_village.wav"), loop, peak=0.78)


def gen_bgm_dusk() -> None:
    """Atmospheric twilight-to-eerie dusk loop for Level 2 Intro (A minor, 78 BPM, ~12.3s)."""
    bpm = 78.0
    beat = 60.0 / bpm
    total_beats = 16  # 4 slow bars
    loop_dur = total_beats * beat
    tail = 0.8
    buf = np.zeros(int((loop_dur + tail) * SR), dtype=np.float64)

    # Slow melancholic dusk chords: Am9 -> Fmaj7 -> Dm9 -> E7sus4
    chords = [
        ([57, 60, 64, 71], 45),
        ([53, 57, 60, 64], 41),
        ([50, 53, 57, 64], 38),
        ([52, 57, 59, 64], 40),
    ]
    for bar, (notes, bass) in enumerate(chords):
        t0 = bar * 4.0 * beat
        add_pad_chord(buf, t0, 4.4 * beat, notes, amp=0.18, detune=0.0045)
        add_bass_note(buf, t0, 3.8 * beat, bass, amp=0.22)

    # Sparse wistful evening chimes
    chimes = [
        (0.0, 2.0, 76), (2.5, 1.5, 72),
        (4.0, 2.0, 76), (6.5, 1.5, 79),
        (8.0, 2.0, 77), (10.5, 1.5, 76),
        (12.0, 2.0, 74), (14.0, 2.0, 71),
    ]
    for b_off, dur_b, midi in chimes:
        add_celesta_note(buf, b_off * beat, dur_b * beat * 1.2, midi, amp=0.16)

    loop = make_seamless_loop(buf, tail_overlap_s=tail)
    save_wav(os.path.join(ROOT, "assets/audio/bgm/bgm_dusk.wav"), loop, peak=0.72)


def gen_bgm_haunted() -> None:
    """Spooky yet adventurous haunted ghost-world loop for Level 2 (D harmonic minor, 104 BPM, ~18.46s)."""
    bpm = 104.0
    beat = 60.0 / bpm
    total_beats = 32  # 8 bars
    loop_dur = total_beats * beat
    tail = 0.8
    buf = np.zeros(int((loop_dur + tail) * SR), dtype=np.float64)

    # Haunted progression (D harmonic minor): Dm - Bb - Gm - A7 | Dm - C - Bb - A7
    chords = [
        ([50, 53, 57], 38),  # Dm
        ([46, 50, 53], 34),  # Bb
        ([43, 46, 50], 43),  # Gm
        ([45, 49, 52], 45),  # A (C# leading tone!)
        ([50, 53, 57], 38),  # Dm
        ([48, 52, 55], 36),  # C
        ([46, 50, 53], 34),  # Bb
        ([45, 49, 52], 45),  # A
    ]
    for bar, (notes, bass) in enumerate(chords):
        t0 = bar * 4.0 * beat
        # Eerie low midnight pad
        add_pad_chord(buf, t0, 4.3 * beat, notes, amp=0.14, detune=0.0055)
        # Creeping staccato bass pulse (classic spooky platformer tension!)
        add_bass_note(buf, t0, 0.9 * beat, bass, amp=0.28)
        add_bass_note(buf, t0 + 1.0 * beat, 0.7 * beat, bass + 12, amp=0.14)
        add_bass_note(buf, t0 + 2.0 * beat, 0.9 * beat, bass, amp=0.26)
        add_bass_note(buf, t0 + 3.0 * beat, 0.7 * beat, bass + 7, amp=0.18)
        for step in range(4):
            add_soft_shaker(buf, t0 + (step + 0.5) * beat, amp=0.032, seed=200 + bar * 8 + step)

    # Spooky haunted music-box / celesta melody (D harmonic minor: D E F G A Bb C#)
    melody = [
        # Bar 0 (Dm)
        (0.0, 1.0, 74), (1.0, 0.5, 77), (1.5, 0.5, 76), (2.0, 1.0, 74), (3.0, 1.0, 69),
        # Bar 1 (Bb)
        (4.0, 1.0, 70), (5.0, 0.5, 74), (5.5, 0.5, 72), (6.0, 1.5, 70), (7.5, 0.5, 69),
        # Bar 2 (Gm)
        (8.0, 1.0, 67), (9.0, 0.5, 70), (9.5, 0.5, 74), (10.0, 1.0, 72), (11.0, 1.0, 70),
        # Bar 3 (A7 - spooky C#!)
        (12.0, 1.5, 69), (13.5, 0.5, 70), (14.0, 1.0, 73), (15.0, 1.0, 76),
        # Bar 4 (Dm high)
        (16.0, 1.0, 77), (17.0, 0.5, 81), (17.5, 0.5, 79), (18.0, 1.0, 77), (19.0, 1.0, 74),
        # Bar 5 (C)
        (20.0, 1.0, 76), (21.0, 0.5, 79), (21.5, 0.5, 77), (22.0, 1.5, 76), (23.5, 0.5, 74),
        # Bar 6 (Bb)
        (24.0, 1.0, 74), (25.0, 0.5, 77), (25.5, 0.5, 76), (26.0, 1.0, 74), (27.0, 1.0, 70),
        # Bar 7 (A7 turnaround)
        (28.0, 1.0, 69), (29.0, 1.0, 73), (30.0, 1.0, 76), (31.0, 1.0, 73),
    ]
    for b_off, dur_b, midi in melody:
        add_celesta_note(buf, b_off * beat, dur_b * beat * 1.4, midi, amp=0.25)
        # Subtle ghostly octave shimmer on half-bar beats
        if b_off % 4.0 == 0.0:
            add_celesta_note(buf, (b_off + 0.03) * beat, dur_b * beat * 1.6, midi + 12, amp=0.07)

    loop = make_seamless_loop(buf, tail_overlap_s=tail)
    save_wav(os.path.join(ROOT, "assets/audio/bgm/bgm_haunted.wav"), loop, peak=0.76)


def main() -> None:
    gen_ui_hover()
    gen_bgm_village()
    gen_bgm_dusk()
    gen_bgm_haunted()


if __name__ == "__main__":
    main()
