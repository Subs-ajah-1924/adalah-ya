#!/usr/bin/env python3
"""
Generate 8 additional high-quality WAV SFX (44.1 kHz, 16-bit PCM) for Journey To The Uninu:
  Player:
    - assets/audio/sfx/player/sfx_camera_flash.wav   (&"camera_flash")
    - assets/audio/sfx/player/sfx_bag_attack.wav     (&"bag_attack")
  Enemies:
    - assets/audio/sfx/enemies/sfx_crow_caw.wav         (&"crow_caw")
    - assets/audio/sfx/enemies/sfx_dog_bark_chase.wav   (&"dog_bark_chase")
    - assets/audio/sfx/enemies/sfx_tuyul_hurt.wav       (&"tuyul_hurt")
    - assets/audio/sfx/enemies/sfx_kuntilanak_hurt.wav  (&"kuntilanak_hurt")
    - assets/audio/sfx/enemies/sfx_hantu_api_hurt.wav   (&"hantu_api_hurt")
    - assets/audio/sfx/enemies/sfx_pocong_hurt.wav      (&"pocong_hurt")
"""

import math
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfx_gen import (
    SR,
    TAU,
    make_time,
    noise,
    fft_filter,
    bandpass,
    sweep_sine,
    adsr,
    exp_decay,
    add_reverb,
    finalize,
    save_wav,
)


def saw_harmonics(phase: np.ndarray, n_harm: int = 8) -> np.ndarray:
    out = np.zeros_like(phase)
    for k in range(1, n_harm + 1):
        out += np.sin(k * phase) / float(k)
    return out


def gen_camera_flash() -> None:
    t = make_time(0.42)
    # 1) Crisp double mechanical/digital shutter click (0.000s & 0.014s)
    c1 = fft_filter(noise(len(t), 201), 1800, 9500) * exp_decay(t, 0.0045, 0.0006) * 0.85
    c1 += np.sin(TAU * 2850.0 * t) * exp_decay(t, 0.004, 0.0005) * 0.45
    dt2 = np.maximum(0.0, t - 0.014)
    m2 = (t >= 0.014).astype(np.float64)
    c2 = (
        fft_filter(noise(len(t), 202), 2400, 11000) * exp_decay(dt2, 0.005, 0.0006) * 0.90
        + np.sin(TAU * 3600.0 * dt2) * exp_decay(dt2, 0.004, 0.0005) * 0.40
    ) * m2

    # 2) Bright xenon flash pop + dazzling high shimmer burst (0.016s)
    dtf = np.maximum(0.0, t - 0.016)
    mf = (t >= 0.016).astype(np.float64)
    flash_air = fft_filter(noise(len(t), 203), 1600, 12000) * exp_decay(dtf, 0.042, 0.002) * 0.95 * mf
    flash_zing = (
        sweep_sine(dtf, 2200, 5600, 0.45) * exp_decay(dtf, 0.045, 0.002) * 0.42
        + sweep_sine(dtf, 1100, 420, 0.65) * exp_decay(dtf, 0.028, 0.0015) * 0.35
    ) * mf

    # 3) Authentic subtle flash-capacitor recharge whine (0.055s -> 0.40s)
    dtr = np.maximum(0.0, t - 0.055)
    mr = (t >= 0.055).astype(np.float64)
    u_r = np.clip(dtr / 0.34, 0.0, 1.0)
    f_r = 1550.0 + 2850.0 * (u_r ** 0.72)
    ph_r = TAU * np.cumsum(f_r) / SR
    env_r = np.sin(math.pi * u_r) ** 0.9 * np.exp(-dtr / 0.22)
    whine = np.sin(ph_r) * env_r * 0.16 * mr

    sig = c1 + c2 + flash_air + flash_zing + whine
    save_wav("player/sfx_camera_flash.wav", finalize(add_reverb(sig, 0.12, 0.12, 204), peak_db=-1.5))


def gen_bag_attack() -> None:
    t = make_time(0.36)
    # 1) Sweeping heavy canvas air-whoosh (two frequency-shaped layers peaking around 0.10s)
    n1 = noise(len(t), 211)
    w_low = fft_filter(n1, 180, 950, order=2.5) * adsr(t, 0.055, 0.07, 0.22, 0.15) * 0.95
    w_mid = fft_filter(noise(len(t), 212), 650, 2600, order=2.5) * adsr(t, 0.075, 0.06, 0.15, 0.12) * 0.85
    w_hi = fft_filter(noise(len(t), 213), 2400, 6200, order=2.5) * exp_decay(np.maximum(0.0, t - 0.07), 0.045, 0.012) * (t >= 0.07) * 0.45

    # 2) Heavy backpack momentum body punch (warm low-mid swoosh)
    dt_p = np.maximum(0.0, t - 0.045)
    mp = (t >= 0.045).astype(np.float64)
    body = (
        sweep_sine(dt_p, 210, 72, 0.65) * exp_decay(dt_p, 0.075, 0.010) * 0.78
        + sweep_sine(dt_p, 380, 145, 0.75) * exp_decay(dt_p, 0.055, 0.008) * 0.38
    ) * mp

    # 3) Snappy canvas/strap whip crack at peak swing (0.095s)
    dt_s = np.maximum(0.0, t - 0.095)
    ms = (t >= 0.095).astype(np.float64)
    snap = fft_filter(noise(len(t), 214), 1400, 5400) * exp_decay(dt_s, 0.018, 0.002) * 0.65 * ms

    sig = w_low + w_mid + w_hi + body + snap
    save_wav("player/sfx_bag_attack.wav", finalize(add_reverb(sig, 0.10, 0.10, 215), peak_db=-1.5, saturate=0.25))


def gen_crow_caw() -> None:
    t = make_time(0.68)

    def single_caw(start: float, dur: float, f_start: float, f_peak: float, f_end: float, amp: float, seed: int) -> np.ndarray:
        dt = t - start
        m = (dt >= 0.0) & (dt <= dur)
        out = np.zeros_like(t)
        x = dt[m]
        u = x / dur
        # Classic crow pitch arch: quick rise then gravelly downward drag
        f = np.where(u < 0.24, f_start + (f_peak - f_start) * (u / 0.24), f_peak + (f_end - f_peak) * ((u - 0.24) / 0.76))
        # Harsh syrinx jitter
        f *= 1.0 + 0.035 * np.sin(TAU * 42.0 * x) + 0.018 * noise(len(x), seed)
        ph = TAU * np.cumsum(f) / SR
        raw = saw_harmonics(ph, 11)
        # Signature crow rattle amplitude modulation (36 Hz + 72 Hz)
        rattle = 0.62 + 0.26 * np.sin(TAU * 36.0 * x) + 0.12 * np.sin(TAU * 73.0 * x)
        rasp = noise(len(x), seed + 1) * 0.35
        voice = (raw * rattle + rasp) * (np.sin(math.pi * u) ** 0.55) * amp
        out[m] = voice
        return out

    raw_caws = (
        single_caw(0.02, 0.24, 275.0, 345.0, 225.0, 0.95, 221)
        + single_caw(0.32, 0.28, 295.0, 365.0, 215.0, 1.00, 223)
    )
    # Sculpt through harsh nasal avian formants (~980 Hz, ~1620 Hz, ~2500 Hz)
    f1 = bandpass(raw_caws, 980.0, q=2.2) * 1.15
    f2 = bandpass(raw_caws, 1620.0, q=2.5) * 0.95
    f3 = bandpass(raw_caws, 2520.0, q=2.8) * 0.65
    sig = fft_filter(f1 + f2 + f3 + raw_caws * 0.15, low=360.0, high=4200.0, order=2.5)
    save_wav("enemies/sfx_crow_caw.wav", finalize(add_reverb(sig, 0.16, 0.16, 225), peak_db=-1.5, saturate=0.45))


def gen_dog_bark_chase() -> None:
    t = make_time(0.95)

    def bark(start: float, dur: float, f0: float, f_peak: float, f_end: float, amp: float, seed: int) -> np.ndarray:
        dt = t - start
        m = (dt >= 0.0) & (dt <= dur)
        out = np.zeros_like(t)
        x = dt[m]
        u = x / dur
        # Fierce barking pitch contour ("GUK!"): sharp explosive jump up then growling fall
        f = np.where(u < 0.22, f0 + (f_peak - f0) * (u / 0.22), f_peak + (f_end - f_peak) * (np.maximum(0.0, (u - 0.22) / 0.78) ** 0.7))
        # Growly vocal cord roughness
        growl_am = 0.72 + 0.28 * np.sin(TAU * 34.0 * x + 0.4)
        ph = TAU * np.cumsum(f) / SR
        glottal = saw_harmonics(ph, 10) * growl_am
        # Breath/snarl burst right at attack
        snarl = noise(len(x), seed) * (0.45 * np.exp(-x / 0.025) + 0.14)
        env = np.clip(x / 0.008, 0.0, 1.0) * np.exp(-np.maximum(0.0, x - 0.025) / (dur * 0.34))
        env *= np.clip((dur - x) / 0.015, 0.0, 1.0)
        out[m] = (glottal + snarl) * env * amp
        return out

    raw_barks = (
        bark(0.02, 0.19, 170.0, 350.0, 130.0, 0.95, 231)
        + bark(0.28, 0.18, 185.0, 385.0, 135.0, 1.00, 232)
        + bark(0.54, 0.24, 165.0, 340.0, 118.0, 0.92, 233)
    )
    # Canine chest + snout formants (460 Hz chest, 1120 Hz bark, 2250 Hz bite)
    b_body = bandpass(raw_barks, 460.0, q=1.8) * 1.15
    b_mid = bandpass(raw_barks, 1120.0, q=2.1) * 1.05
    b_bite = bandpass(raw_barks, 2250.0, q=2.4) * 0.55
    barks_shaped = fft_filter(b_body + b_mid + b_bite, low=150.0, high=4200.0, order=2.5)

    # Subtle rhythmic chasing paw thuds & panting breaths underneath
    paws = np.zeros_like(t)
    for step_idx, st in enumerate([0.08, 0.22, 0.36, 0.50, 0.64, 0.78]):
        dt = np.maximum(0.0, t - st)
        ms = (t >= st).astype(np.float64)
        thud = sweep_sine(dt, 115.0, 48.0, 0.6) * exp_decay(dt, 0.024, 0.003) * 0.24 * ms
        grass = fft_filter(noise(len(t), 235 + step_idx), 700, 2800) * exp_decay(dt, 0.022, 0.004) * 0.10 * ms
        paws += thud + grass

    sig = barks_shaped + paws
    save_wav("enemies/sfx_dog_bark_chase.wav", finalize(add_reverb(sig, 0.14, 0.14, 239), peak_db=-1.5, saturate=0.40))


def gen_tuyul_hurt() -> None:
    t = make_time(0.42)
    # Impact smack at 0.00s
    hit = sweep_sine(t, 240, 85, 0.55) * exp_decay(t, 0.032, 0.002) * 0.65
    hit += fft_filter(noise(len(t), 241), 1000, 4500) * exp_decay(t, 0.018, 0.0015) * 0.45

    # High-pitched startled mischievous imp squeal/yelp ("iiik-ekh!")
    dt = np.maximum(0.0, t - 0.012)
    m = (t >= 0.012).astype(np.float64)
    u = np.clip(dt / 0.32, 0.0, 1.0)
    # Pitch shoots up high then tumbles rapidly with panicked vibrato
    f = np.where(u < 0.28, 720.0 + 620.0 * (u / 0.28), 1340.0 - 820.0 * (np.maximum(0.0, (u - 0.28) / 0.72) ** 0.85))
    f *= 1.0 + 0.045 * np.sin(TAU * 22.0 * dt)
    ph = TAU * np.cumsum(f) / SR
    voice = (np.sin(ph) + 0.65 * np.sin(2.0 * ph) + 0.45 * np.sin(3.0 * ph) + 0.25 * np.sin(4.0 * ph))
    env = np.clip(dt / 0.012, 0.0, 1.0) * np.exp(-dt / 0.125) * m
    squeal = bandpass(voice * env, 1450.0, q=1.5) * 0.95 + bandpass(voice * env, 2750.0, q=2.0) * 0.45

    sig = hit + squeal
    save_wav("enemies/sfx_tuyul_hurt.wav", finalize(add_reverb(sig, 0.24, 0.20, 242), peak_db=-1.5, saturate=0.25))


def gen_kuntilanak_hurt() -> None:
    t = make_time(0.65)
    # Initial sharp ghostly impact + cold wind recoil
    hit = sweep_sine(t, 190, 62, 0.5) * exp_decay(t, 0.045, 0.003) * 0.55
    chill = fft_filter(noise(len(t), 251), 1200, 6200) * exp_decay(t, 0.16, 0.008) * 0.50

    # Eerie descending spectral female shriek with shimmering detuned harmonics
    dt = np.maximum(0.0, t - 0.015)
    m = (t >= 0.015).astype(np.float64)
    u = np.clip(dt / 0.56, 0.0, 1.0)
    f = np.where(u < 0.15, 880.0 + 260.0 * (u / 0.15), 1140.0 - 690.0 * (np.maximum(0.0, (u - 0.15) / 0.85) ** 0.75))
    vib = 1.0 + 0.032 * np.sin(TAU * 8.2 * dt)
    ph1 = TAU * np.cumsum(f * vib) / SR
    ph2 = TAU * np.cumsum(f * 1.505 * vib) / SR
    ph3 = TAU * np.cumsum(f * 2.015 * vib) / SR
    trem = 0.78 + 0.22 * np.sin(TAU * 11.5 * dt)
    env = np.clip(dt / 0.018, 0.0, 1.0) * np.exp(-dt / 0.20) * trem * m
    shriek = (0.72 * np.sin(ph1) + 0.42 * np.sin(ph2) + 0.28 * np.sin(ph3)) * env
    shriek = fft_filter(shriek, low=350.0, high=5200.0, order=2.5)

    sig = hit + chill + shriek
    save_wav("enemies/sfx_kuntilanak_hurt.wav", finalize(add_reverb(sig, 0.42, 0.34, 252), peak_db=-1.5, saturate=0.22))


def gen_hantu_api_hurt() -> None:
    t = make_time(0.52)
    # 1) Fiery blast recoil thump
    boom = sweep_sine(t, 165, 46, 0.55) * exp_decay(t, 0.085, 0.003) * 0.90

    # 2) Roaring flame flare + sizzling steam-like hiss recoil
    n_roar = noise(len(t), 261)
    flutter = 0.70 + 0.30 * np.sin(TAU * 28.0 * t)
    roar = fft_filter(n_roar, 260, 1850, order=2.5) * exp_decay(t, 0.15, 0.008) * flutter * 0.95
    sizzle = fft_filter(noise(len(t), 262), 2600, 9200, order=2.5) * exp_decay(t, 0.17, 0.006) * 0.78

    # 3) Sharp ember crackle pops scattered through the tail
    rng = np.random.default_rng(263)
    crackles = np.zeros_like(t)
    for _ in range(14):
        st = float(rng.uniform(0.015, 0.38))
        dt = np.maximum(0.0, t - st)
        mc = (t >= st).astype(np.float64)
        cf = float(rng.uniform(2200.0, 6200.0))
        amp = float(rng.uniform(0.22, 0.50)) * math.exp(-st / 0.24)
        crackles += np.sin(TAU * cf * dt) * exp_decay(dt, 0.0035, 0.0005) * amp * mc

    # 4) Brief fiery spectral hiss-growl tone
    growl = sweep_sine(t, 340, 140, 0.7) * exp_decay(t, 0.11, 0.006) * 0.38

    sig = boom + roar + sizzle + crackles + growl
    save_wav("enemies/sfx_hantu_api_hurt.wav", finalize(add_reverb(sig, 0.22, 0.18, 264), peak_db=-1.5, saturate=0.35))


def gen_pocong_hurt() -> None:
    t = make_time(0.48)
    # 1) Muffled cloth-bound body thump (heavy wrapped impact + fabric rustle)
    thump = sweep_sine(t, 185, 58, 0.55) * exp_decay(t, 0.055, 0.003) * 0.95
    cloth = fft_filter(noise(len(t), 271), 320, 1450, order=2.5) * exp_decay(t, 0.075, 0.006) * 0.55

    # 2) Hollow muffled spectral groan (as if groaning through tied shroud cloth)
    dt = np.maximum(0.0, t - 0.020)
    m = (t >= 0.020).astype(np.float64)
    u = np.clip(dt / 0.38, 0.0, 1.0)
    f = 225.0 - 95.0 * (u ** 0.75)
    f *= 1.0 + 0.025 * np.sin(TAU * 6.0 * dt)
    ph = TAU * np.cumsum(f) / SR
    raw_groan = saw_harmonics(ph, 7) * np.clip(dt / 0.020, 0.0, 1.0) * np.exp(-dt / 0.16) * m
    # Tight muffled formants (380 Hz & 780 Hz, steep lowpass above 1150 Hz for cloth muffling!)
    groan = bandpass(raw_groan, 380.0, q=2.4) * 1.10 + bandpass(raw_groan, 780.0, q=2.6) * 0.60
    groan = fft_filter(groan, low=110.0, high=1180.0, order=3.0)

    sig = thump + cloth + groan
    save_wav("enemies/sfx_pocong_hurt.wav", finalize(add_reverb(sig, 0.30, 0.26, 272), peak_db=-1.5, saturate=0.25))


def main() -> None:
    print("Generating 8 new SFX for Journey To The Uninu...")
    gen_camera_flash()
    gen_bag_attack()
    gen_crow_caw()
    gen_dog_bark_chase()
    gen_tuyul_hurt()
    gen_kuntilanak_hurt()
    gen_hantu_api_hurt()
    gen_pocong_hurt()
    print("All 8 new SFX generated cleanly!")


if __name__ == "__main__":
    main()
