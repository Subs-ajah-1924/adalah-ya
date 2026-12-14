"""
Procedural High-Quality Game SFX Synthesizer — Journey To The Uninu
===================================================================
Menghasilkan 25 file SFX WAV (44.1 kHz, 16-bit PCM) terorganisir rapi di
assets/audio/sfx/{player,collectibles,environment,enemies,ui}/.

Teknik sintesis:
  - Multi-layer (attack transient + pitched harmonic body + filtered tail)
  - Filter FFT lowpass / highpass / bandpass + formant resonant
  - Warm soft-saturation (tanh), micro reverb tail, anti-click fade in/out,
    dan normalisasi peak bersih (-1.5 dBFS) tanpa clipping.

Jalankan ulang kapan saja:  python3 tools/sfx_gen.py
"""

import math
import os
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX_ROOT = os.path.join(ROOT, "assets/audio/sfx")
SR = 44100
TAU = math.pi * 2.0


# ------------------------------------------------------------------ DSP core
def make_time(dur):
    n = int(round(dur * SR))
    return np.arange(n, dtype=np.float64) / SR


def noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n)


def fft_filter(sig, low=None, high=None, order=4.0):
    """Smooth zero-phase Butterworth-like frequency-domain filter."""
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    gain = np.ones_like(freqs)
    if low is not None and low > 0:
        gain *= 1.0 / np.sqrt(1.0 + (low / np.maximum(freqs, 1e-3)) ** (2.0 * order))
        gain[0] = 0.0
    if high is not None and high > 0:
        gain *= 1.0 / np.sqrt(1.0 + (freqs / high) ** (2.0 * order))
    return np.fft.irfft(spec * gain, n=n)


def bandpass(sig, center, q=3.0):
    lo = max(20.0, center / (1.0 + 0.5 / q))
    hi = min(SR * 0.48, center * (1.0 + 0.5 / q))
    return fft_filter(sig, low=lo, high=hi, order=3.0)


def sweep_sine(t, f0, f1, curve=1.0, phase0=0.0):
    """Sine wave with smooth frequency glide f0 -> f1 over duration t[-1]."""
    dur = max(1e-6, t[-1])
    u = np.clip(t / dur, 0.0, 1.0)
    freqs = f0 + (f1 - f0) * (u ** curve)
    phase = phase0 + TAU * np.cumsum(freqs) / SR
    return np.sin(phase)


def sweep_tri(t, f0, f1, curve=1.0):
    dur = max(1e-6, t[-1])
    u = np.clip(t / dur, 0.0, 1.0)
    freqs = f0 + (f1 - f0) * (u ** curve)
    phase = np.cumsum(freqs) / SR
    return 2.0 * np.abs(2.0 * (phase - np.floor(phase + 0.5))) - 1.0


def adsr(t, a=0.005, d=0.08, s=0.3, r=0.05):
    dur = t[-1]
    env = np.zeros_like(t)
    t_r = max(a + d, dur - r)
    for i, x in enumerate(t):
        if x < a:
            env[i] = x / max(1e-6, a)
        elif x < a + d:
            u = (x - a) / max(1e-6, d)
            env[i] = 1.0 - (1.0 - s) * u
        elif x < t_r:
            env[i] = s
        else:
            u = (x - t_r) / max(1e-6, dur - t_r)
            env[i] = s * max(0.0, 1.0 - u)
    return env


def exp_decay(t, tau, attack=0.004):
    att = np.clip(t / max(1e-6, attack), 0.0, 1.0)
    return att * np.exp(-t / max(1e-6, tau))


def add_reverb(sig, wet=0.18, decay=0.18, seed=101):
    """Warm algorithmic short room tail."""
    ir_len = int(SR * min(0.8, decay * 4.0))
    t_ir = np.arange(ir_len, dtype=np.float64) / SR
    ir = noise(ir_len, seed) * np.exp(-t_ir / max(1e-3, decay))
    ir = fft_filter(ir, low=180.0, high=5200.0, order=2.0)
    ir /= np.max(np.abs(ir)) + 1e-9
    out_len = len(sig) + ir_len - 1
    n_fft = 1 << (out_len - 1).bit_length()
    conv = np.fft.irfft(np.fft.rfft(sig, n_fft) * np.fft.rfft(ir, n_fft), n_fft)[:len(sig)]
    conv /= np.max(np.abs(conv)) + 1e-9
    sig_pk = np.max(np.abs(sig)) + 1e-9
    return sig + conv * (sig_pk * wet)


def marimba_note(t, start, freq, dur=0.25, gain=1.0):
    """Warm wooden marimba/kalimba note with crisp mallet transient & 4th harmonic."""
    dt = t - start
    m = dt >= 0.0
    out = np.zeros_like(t)
    x = dt[m]
    body = (
        1.00 * np.sin(TAU * freq * x) * np.exp(-x / (dur * 0.45))
        + 0.28 * np.sin(TAU * freq * 3.98 * x) * np.exp(-x / (dur * 0.14))
        + 0.10 * np.sin(TAU * freq * 2.0 * x) * np.exp(-x / (dur * 0.28))
    )
    attack = np.clip(x / 0.003, 0.0, 1.0)
    click = np.sin(TAU * freq * 6.5 * x) * np.exp(-x / 0.006) * 0.18
    out[m] = (body * attack + click) * gain
    return out


def bell_note(t, start, freq, dur=0.55, gain=1.0):
    """Crystalline celesta/bell note with gentle shimmer."""
    dt = t - start
    m = dt >= 0.0
    out = np.zeros_like(t)
    x = dt[m]
    attack = np.clip(x / 0.004, 0.0, 1.0)
    sig = (
        1.00 * np.sin(TAU * freq * x) * np.exp(-x / (dur * 0.55))
        + 0.42 * np.sin(TAU * freq * 2.003 * x) * np.exp(-x / (dur * 0.36))
        + 0.22 * np.sin(TAU * freq * 2.997 * x) * np.exp(-x / (dur * 0.22))
        + 0.12 * np.sin(TAU * freq * 4.01 * x) * np.exp(-x / (dur * 0.15))
    )
    out[m] = sig * attack * gain
    return out


def bubble_pop(t, start, f0, f1, dur=0.05, gain=1.0):
    dt = t - start
    m = (dt >= 0.0) & (dt <= dur)
    out = np.zeros_like(t)
    x = dt[m]
    if len(x) == 0:
        return out
    env = np.sin(math.pi * x / dur) ** 0.8
    out[m] = sweep_sine(x, f0, f1, curve=0.7) * env * gain
    return out


def finalize(sig, peak_db=-1.5, fade_in=0.003, fade_out=0.012, saturate=0.25):
    sig = sig - np.mean(sig)
    if saturate > 0:
        pk = np.max(np.abs(sig)) + 1e-9
        sig = np.tanh(sig / pk * (1.0 + saturate * 2.0)) / math.tanh(1.0 + saturate * 2.0)
    # Anti-click fades
    fi = min(len(sig) // 4, max(1, int(SR * fade_in)))
    fo = min(len(sig) // 3, max(1, int(SR * fade_out)))
    sig[:fi] *= np.linspace(0.0, 1.0, fi)
    sig[-fo:] *= np.linspace(1.0, 0.0, fo)
    pk = np.max(np.abs(sig)) + 1e-9
    target = 10.0 ** (peak_db / 20.0)
    return np.clip(sig * (target / pk), -1.0, 1.0)


def save_wav(rel_path, sig):
    full = os.path.join(SFX_ROOT, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    pcm = (np.clip(sig, -1.0, 1.0) * 32767.0).astype(np.int16)
    with wave.open(full, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(sig ** 2))) + 1e-9)
    pk_db = 20.0 * math.log10(float(np.max(np.abs(sig))) + 1e-9)
    print(f"  {rel_path:38s}  dur={len(sig)/SR:4.2f}s  rms={rms_db:5.1f}dB  peak={pk_db:5.1f}dB")


# --------------------------------------------------------------- SFX Recipes
def gen_all():
    # ==================== 1. PLAYER ====================
    # Jump: crisp spring pop + airy upward whoosh
    t = make_time(0.21)
    body = sweep_sine(t, 210, 580, 0.55) * exp_decay(t, 0.075, 0.004)
    harm = sweep_tri(t, 420, 960, 0.65) * exp_decay(t, 0.055, 0.005) * 0.25
    air = fft_filter(noise(len(t), 1), 900, 3800) * exp_decay(t, 0.05, 0.008) * 0.22
    save_wav("player/sfx_jump.wav", finalize(body + harm + air, peak_db=-2.0))

    # Land: soft sneaker thump + light grass rustle
    t = make_time(0.15)
    thump = sweep_sine(t, 135, 52, 0.5) * exp_decay(t, 0.038, 0.002)
    rustle = fft_filter(noise(len(t), 2), 600, 3200) * exp_decay(t, 0.032, 0.004) * 0.35
    save_wav("player/sfx_land.wav", finalize(thump + rustle, peak_db=-3.0))

    # Footstep grass: subtle crisp grass/earth step
    t = make_time(0.095)
    tap = sweep_sine(t, 120, 62, 0.5) * exp_decay(t, 0.022, 0.002) * 0.65
    grass = fft_filter(noise(len(t), 3), 1100, 4600) * exp_decay(t, 0.024, 0.003) * 0.45
    save_wav("player/sfx_footstep_grass.wav", finalize(tap + grass, peak_db=-5.0))

    # Hurt: tactile punch + cartoon wince downward sweep
    t = make_time(0.32)
    punch = sweep_sine(t, 190, 55, 0.45) * exp_decay(t, 0.06, 0.002) * 0.9
    wince = (
        sweep_tri(t, 460, 175, 0.75) * exp_decay(t, 0.12, 0.005) * 0.55
        + sweep_sine(t, 310, 120, 0.8) * exp_decay(t, 0.14, 0.005) * 0.45
    )
    slap = fft_filter(noise(len(t), 4), 450, 2600) * exp_decay(t, 0.035, 0.002) * 0.55
    save_wav("player/sfx_hurt.wav", finalize(punch + wince + slap, peak_db=-1.5, saturate=0.45))

    # Death: descending tumble + soft thud
    t = make_time(0.75)
    tumble = (
        sweep_tri(t, 520, 120, 0.85) * exp_decay(t, 0.28, 0.008) * 0.55
        + sweep_sine(t, 260, 68, 0.9) * exp_decay(t, 0.32, 0.008) * 0.60
    )
    dt_thud = np.maximum(0.0, t - 0.36)
    m_thud = t >= 0.36
    thud = np.zeros_like(t)
    thud[m_thud] = sweep_sine(dt_thud[m_thud], 125, 42, 0.5) * exp_decay(dt_thud[m_thud], 0.07, 0.003) * 0.9
    thud += fft_filter(noise(len(t), 5), 180, 1400) * (m_thud * exp_decay(dt_thud, 0.06, 0.004)) * 0.45
    save_wav("player/sfx_death.wav", finalize(add_reverb(tumble + thud, 0.14, 0.16, 15), peak_db=-1.5))

    # Respawn: airy rising sparkle pop
    t = make_time(0.38)
    s = (
        bell_note(t, 0.00, 523.25, 0.25, 0.65)
        + bell_note(t, 0.06, 659.25, 0.26, 0.70)
        + bell_note(t, 0.12, 783.99, 0.30, 0.80)
        + fft_filter(noise(len(t), 6), 1600, 6000) * exp_decay(t, 0.10, 0.02) * 0.14
    )
    save_wav("player/sfx_respawn.wav", finalize(add_reverb(s, 0.20, 0.18, 16), peak_db=-2.0))

    # ==================== 2. COLLECTIBLES ====================
    # Campus item pickup: cheerful marimba+bell major arpeggio (C5-E5-G5-C6)
    t = make_time(0.52)
    s = (
        marimba_note(t, 0.00, 523.25, 0.22, 0.80)
        + marimba_note(t, 0.06, 659.25, 0.22, 0.85)
        + marimba_note(t, 0.12, 783.99, 0.26, 0.90)
        + bell_note(t, 0.18, 1046.50, 0.38, 0.95)
        + bell_note(t, 0.18, 1567.98, 0.30, 0.30)
    )
    save_wav("collectibles/sfx_pickup_item.wav", finalize(add_reverb(s, 0.20, 0.20, 21), peak_db=-1.5))

    # Spirit item pickup: mystical shimmering ethereal chime (D minor/9th sparkle)
    t = make_time(0.72)
    s = (
        bell_note(t, 0.00, 587.33, 0.55, 0.70)
        + bell_note(t, 0.07, 880.00, 0.58, 0.80)
        + bell_note(t, 0.15, 1174.66, 0.60, 0.85)
        + bell_note(t, 0.22, 1318.51, 0.52, 0.65)
        + fft_filter(noise(len(t), 7), 2200, 7500) * adsr(t, 0.04, 0.25, 0.15, 0.35) * 0.15
    )
    save_wav("collectibles/sfx_pickup_spirit.wav", finalize(add_reverb(s, 0.32, 0.30, 22), peak_db=-1.5))

    # ==================== 3. ENVIRONMENT ====================
    # Water splash: plunge thump + wideband spray + 6 lively water bubbles
    t = make_time(0.52)
    plunge = sweep_sine(t, 260, 75, 0.55) * exp_decay(t, 0.06, 0.003) * 0.65
    spray = (
        fft_filter(noise(len(t), 8), 550, 5400) * exp_decay(t, 0.14, 0.008) * 0.75
        + fft_filter(noise(len(t), 9), 1800, 8200) * exp_decay(t, 0.09, 0.004) * 0.45
    )
    bubbles = (
        bubble_pop(t, 0.04, 340, 820, 0.055, 0.45)
        + bubble_pop(t, 0.09, 480, 1150, 0.045, 0.42)
        + bubble_pop(t, 0.15, 380, 960, 0.050, 0.38)
        + bubble_pop(t, 0.22, 560, 1280, 0.042, 0.32)
        + bubble_pop(t, 0.29, 420, 1020, 0.048, 0.24)
    )
    save_wav("environment/sfx_water_splash.wav", finalize(plunge + spray + bubbles, peak_db=-1.5))

    # Puddle squelch: wet muddy step + quick double bubble
    t = make_time(0.28)
    wet = fft_filter(noise(len(t), 10), 420, 2800) * exp_decay(t, 0.075, 0.005) * 0.65
    squelch = (
        bubble_pop(t, 0.01, 220, 560, 0.065, 0.55)
        + bubble_pop(t, 0.06, 360, 780, 0.055, 0.45)
        + bubble_pop(t, 0.12, 290, 620, 0.050, 0.30)
    )
    save_wav("environment/sfx_puddle_squelch.wav", finalize(wet + squelch, peak_db=-2.5))

    # Tree bounce: leafy rustle + soft elastic woody boing
    t = make_time(0.28)
    wood = sweep_sine(t, 145, 220, 0.6) * exp_decay(t, 0.065, 0.003) * 0.65
    leaves = fft_filter(noise(len(t), 11), 1400, 6200) * exp_decay(t, 0.09, 0.008) * 0.55
    leaves2 = fft_filter(noise(len(t), 12), 2000, 7000) * adsr(t, 0.02, 0.08, 0.2, 0.14) * 0.25
    save_wav("environment/sfx_tree_bounce.wav", finalize(wood + leaves + leaves2, peak_db=-2.5))

    # Spike hit: sharp metallic/wooden stab transient + low punch
    t = make_time(0.24)
    stab = fft_filter(noise(len(t), 13), 1400, 7500) * exp_decay(t, 0.032, 0.001) * 0.85
    ring = (
        np.sin(TAU * 1380 * t) * exp_decay(t, 0.055, 0.001) * 0.32
        + np.sin(TAU * 2140 * t) * exp_decay(t, 0.04, 0.001) * 0.22
    )
    low = sweep_sine(t, 220, 70, 0.45) * exp_decay(t, 0.05, 0.002) * 0.75
    save_wav("environment/sfx_spike_hit.wav", finalize(stab + ring + low, peak_db=-1.5, saturate=0.4))

    # Gate locked: friendly double wood/iron knock (not harsh buzz)
    t = make_time(0.36)
    s = (
        marimba_note(t, 0.00, 196.0, 0.14, 0.90)
        + marimba_note(t, 0.13, 155.56, 0.18, 0.90)
        + fft_filter(noise(len(t), 14), 300, 1500) * exp_decay(t, 0.02, 0.001) * 0.35
    )
    save_wav("environment/sfx_gate_locked.wav", finalize(s, peak_db=-2.0))

    # Portal open: deep resonant mystical swell + glowing harmonic chord
    t = make_time(1.15)
    whoosh = fft_filter(noise(len(t), 15), 220, 2600) * adsr(t, 0.22, 0.30, 0.35, 0.45) * 0.38
    drone = (
        sweep_sine(t, 110, 220, 0.7) * adsr(t, 0.18, 0.25, 0.45, 0.45) * 0.55
        + sweep_sine(t, 165, 330, 0.7) * adsr(t, 0.22, 0.25, 0.40, 0.45) * 0.35
    )
    chime = (
        bell_note(t, 0.25, 440.0, 0.75, 0.45)
        + bell_note(t, 0.36, 659.25, 0.75, 0.55)
        + bell_note(t, 0.48, 880.0, 0.75, 0.65)
        + bell_note(t, 0.60, 1108.73, 0.65, 0.55)
    )
    save_wav("environment/sfx_portal_open.wav", finalize(add_reverb(whoosh + drone + chime, 0.35, 0.35, 31), peak_db=-1.5))

    # Portal enter: bright ascending teleport swirl
    t = make_time(0.95)
    swirl = (
        sweep_sine(t, 240, 1320, 1.3) * adsr(t, 0.05, 0.25, 0.55, 0.35) * 0.55
        + sweep_sine(t, 360, 1980, 1.3) * adsr(t, 0.08, 0.25, 0.45, 0.35) * 0.30
    ) * (0.85 + 0.15 * np.sin(TAU * 11.0 * t))
    sparkle = (
        bell_note(t, 0.05, 587.33, 0.5, 0.45)
        + bell_note(t, 0.18, 880.0, 0.55, 0.55)
        + bell_note(t, 0.32, 1174.66, 0.60, 0.65)
        + bell_note(t, 0.46, 1760.0, 0.50, 0.55)
    )
    air = fft_filter(noise(len(t), 16), 900, 6500) * adsr(t, 0.10, 0.25, 0.30, 0.40) * 0.22
    save_wav("environment/sfx_portal_enter.wav", finalize(add_reverb(swirl + sparkle + air, 0.32, 0.30, 32), peak_db=-1.5))

    # ==================== 4. ENEMIES ====================
    # Chicken alert: funny lively cartoon double-squawk ("bawk-BAAWK!")
    t = make_time(0.40)
    def cluck(start, dur, f0, f1, f2, amp):
        dt = t - start
        m = (dt >= 0.0) & (dt <= dur)
        out = np.zeros_like(t)
        x = dt[m]
        u = x / dur
        # Pitch rises sharply then drops (classic nasal cluck contour)
        f = np.where(u < 0.38, f0 + (f1 - f0) * (u / 0.38), f1 + (f2 - f1) * ((u - 0.38) / 0.62))
        ph = TAU * np.cumsum(f) / SR
        # Nasal formant-rich voice (saw-like harmonics filtered through avian formant 900-2400Hz)
        raw = np.sin(ph) + 0.75 * np.sin(2 * ph) + 0.55 * np.sin(3 * ph) + 0.35 * np.sin(4 * ph)
        env = np.sin(math.pi * u) ** 0.75
        out[m] = raw * env * amp
        return out
    s = cluck(0.01, 0.11, 520, 880, 480, 0.75) + cluck(0.14, 0.22, 560, 1080, 440, 1.0)
    s = fft_filter(s, 420, 3200, order=2.5)
    s += fft_filter(noise(len(t), 17), 1200, 3600) * exp_decay(np.maximum(0, t - 0.14), 0.04, 0.004) * (t >= 0.14) * 0.25
    save_wav("enemies/sfx_chicken_alert.wav", finalize(s, peak_db=-1.5, saturate=0.35))

    # Fish leap: crisp water break + quick rising swoosh + 3 splash bubbles
    t = make_time(0.32)
    swoosh = sweep_sine(t, 220, 620, 0.6) * exp_decay(t, 0.085, 0.006) * 0.55
    spray = fft_filter(noise(len(t), 18), 800, 5600) * exp_decay(t, 0.095, 0.005) * 0.72
    bubs = (
        bubble_pop(t, 0.02, 420, 980, 0.045, 0.45)
        + bubble_pop(t, 0.07, 520, 1240, 0.040, 0.40)
        + bubble_pop(t, 0.13, 390, 890, 0.045, 0.30)
    )
    save_wav("enemies/sfx_fish_leap.wav", finalize(swoosh + spray + bubs, peak_db=-2.0))

    # Ghost whisper: eerie spectral sigh with gentle vibrato
    t = make_time(0.70)
    vib = 1.0 + 0.025 * np.sin(TAU * 6.5 * t)
    breath = fft_filter(noise(len(t), 19), 500, 2200) * adsr(t, 0.14, 0.18, 0.35, 0.30) * 0.45
    sigh = (
        np.sin(TAU * np.cumsum(380 * vib * (1.0 - 0.25 * t / 0.70)) / SR) * adsr(t, 0.12, 0.20, 0.4, 0.32) * 0.45
        + np.sin(TAU * np.cumsum(572 * vib * (1.0 - 0.22 * t / 0.70)) / SR) * adsr(t, 0.16, 0.20, 0.3, 0.30) * 0.25
    )
    save_wav("enemies/sfx_ghost_whisper.wav", finalize(add_reverb(breath + sigh, 0.40, 0.35, 41), peak_db=-2.5))

    # Ghost attack: spooky phantom swoop + eerie bass hit
    t = make_time(0.46)
    swoop = fft_filter(noise(len(t), 20), 650, 4200) * exp_decay(t, 0.14, 0.012) * 0.70
    shriek = sweep_sine(t, 760, 240, 0.65) * exp_decay(t, 0.16, 0.008) * 0.55
    sub = sweep_sine(t, 130, 48, 0.55) * exp_decay(t, 0.11, 0.004) * 0.75
    save_wav("enemies/sfx_ghost_attack.wav", finalize(add_reverb(swoop + shriek + sub, 0.28, 0.22, 42), peak_db=-1.5, saturate=0.3))

    # ==================== 5. UI ====================
    # UI click: crisp tactile warm wood-bubble pop
    t = make_time(0.09)
    pop = sweep_sine(t, 520, 860, 0.45) * exp_decay(t, 0.022, 0.002) * 0.75
    tick = marimba_note(t, 0.0, 980.0, 0.06, 0.55)
    save_wav("ui/sfx_ui_click.wav", finalize(pop + tick, peak_db=-3.0))

    # UI back: slightly softer lower click
    t = make_time(0.10)
    pop = sweep_sine(t, 540, 330, 0.55) * exp_decay(t, 0.028, 0.002) * 0.75
    tick = marimba_note(t, 0.0, 620.0, 0.07, 0.50)
    save_wav("ui/sfx_ui_back.wav", finalize(pop + tick, peak_db=-3.0))

    # UI pause: descending warm two-note chime
    t = make_time(0.22)
    s = marimba_note(t, 0.00, 659.25, 0.14, 0.8) + marimba_note(t, 0.07, 493.88, 0.18, 0.8)
    save_wav("ui/sfx_ui_pause.wav", finalize(add_reverb(s, 0.15, 0.14, 51), peak_db=-2.5))

    # UI resume: ascending warm two-note chime
    t = make_time(0.22)
    s = marimba_note(t, 0.00, 493.88, 0.14, 0.8) + marimba_note(t, 0.07, 659.25, 0.18, 0.85)
    save_wav("ui/sfx_ui_resume.wav", finalize(add_reverb(s, 0.15, 0.14, 52), peak_db=-2.5))

    # Level complete: bright celebratory 5-note adventure fanfare (C5-E5-G5-A5-C6 + chord!)
    t = make_time(1.45)
    s = (
        marimba_note(t, 0.00, 523.25, 0.25, 0.75)
        + marimba_note(t, 0.11, 659.25, 0.25, 0.80)
        + marimba_note(t, 0.22, 783.99, 0.25, 0.85)
        + marimba_note(t, 0.33, 880.00, 0.28, 0.85)
        + bell_note(t, 0.45, 1046.50, 0.95, 0.95)
        + bell_note(t, 0.45, 523.25, 0.90, 0.55)
        + bell_note(t, 0.45, 659.25, 0.90, 0.48)
        + bell_note(t, 0.45, 783.99, 0.90, 0.45)
    )
    save_wav("ui/sfx_level_complete.wav", finalize(add_reverb(s, 0.26, 0.30, 53), peak_db=-1.5))

    # Game over: gentle empathetic descending cadence (E4-D4-C4-B3-A3)
    t = make_time(1.25)
    s = (
        bell_note(t, 0.00, 329.63, 0.35, 0.75)
        + bell_note(t, 0.18, 293.66, 0.35, 0.72)
        + bell_note(t, 0.36, 261.63, 0.38, 0.70)
        + bell_note(t, 0.56, 220.00, 0.72, 0.85)
        + bell_note(t, 0.56, 164.81, 0.70, 0.45)
    )
    save_wav("ui/sfx_game_over.wav", finalize(add_reverb(s, 0.28, 0.32, 54), peak_db=-2.0))


if __name__ == "__main__":
    print("Generating 25 SFX for Journey To The Uninu...")
    gen_all()
    print("All 25 SFX generated cleanly!")
