"""Original sound design for the 7-second intro, synced to the animation timings in intro.html.
Everything is synthesized here (noise, sine tones), so there is no licensing issue."""
import wave
import numpy as np

SR = 44100
DUR = 8.1  # a little longer than the video so the last tail is not cut
N = int(SR * DUR)
out = np.zeros(N)
rng = np.random.default_rng(3)
t_all = np.arange(N) / SR


def add(sig, start, length=None):
    i0 = int(start * SR)
    if i0 >= N:
        return
    n = min(len(sig), N - i0)
    out[i0:i0 + n] += sig[:n]


def env_exp(n, decay):
    return np.exp(-np.arange(n) / SR * decay)


def fade(sig, a=0.01, b=0.08):
    n = len(sig)
    f = np.ones(n)
    na, nb = int(a * SR), int(b * SR)
    if na:
        f[:na] = np.linspace(0, 1, na)
    if nb:
        f[-nb:] *= np.linspace(1, 0, nb)
    return sig * f


def tone(freq, dur, decay=4.0, harm=(1, 0.35, 0.12)):
    t = np.arange(int(dur * SR)) / SR
    s = sum(a * np.sin(2 * np.pi * freq * (k + 1) * t) for k, a in enumerate(harm))
    return fade(s * np.exp(-t * decay), 0.003, 0.05)


def chime(freq, dur=1.1, vol=1.0):
    return vol * tone(freq, dur, decay=3.2)


def noise_sweep(start, dur, f0, f1, vol, q=0.9):
    """Band-passed noise whose centre moves f0 -> f1, with a swell in and out."""
    n = int(dur * SR)
    x = rng.standard_normal(n)
    out_sig = np.zeros(n)
    # simple state-variable band-pass, frequency swept per block
    low = band = 0.0
    block = 256
    for b0 in range(0, n, block):
        p = b0 / n
        f = f0 + (f1 - f0) * (p * p * (3 - 2 * p))  # smoothstep
        g = 2 * np.sin(np.pi * f / SR)
        for i in range(b0, min(b0 + block, n)):
            high = x[i] - low - q * band
            band += g * high
            low += g * band
            out_sig[i] = band
    swell = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.6
    return vol * out_sig * swell / (np.max(np.abs(out_sig)) + 1e-9)


# 1. whoosh as the 3D mark flies in (0.2 -> 1.8 s)
add(noise_sweep(0.2, 1.6, 300, 2600, 0.6), 0.2)
# 2. soft rising tick while the S draws (0.75 -> 1.75 s)
sweep_t = np.arange(int(1.0 * SR)) / SR
ph = 2 * np.pi * np.cumsum(420 + 480 * (sweep_t / 1.0)) / SR
add(0.08 * np.sin(ph) * np.sin(np.pi * np.linspace(0, 1, len(sweep_t))), 0.9)
# 3. landing pop + bright chime when the badge settles (1.15 s)
add(chime(880, 1.4, 0.55), 1.8)
add(chime(1320, 1.1, 0.25), 1.83)
# 4. slide-left swoosh as the badge moves to the left (2.0 -> 2.9 s)
add(noise_sweep(2.9, 1.0, 900, 3200, 0.42), 2.9)
# 5. one light click per letter as the wordmark rises (2.45 + i*0.055 s)
for i in range(11):
    t0 = 3.35 + i * 0.05
    click = fade(rng.standard_normal(int(0.03 * SR)) * env_exp(int(0.03 * SR), 90), 0.001, 0.01)
    add(0.18 * click, t0)
# 6. light sweep across the wordmark (3.55 -> 4.25 s)
add(noise_sweep(2.2, 1.0, 1800, 5200, 0.22, q=1.4), 2.2)
# 7. tagline: two soft notes (3.75 s), URL pill: bright note (4.35 s)
add(chime(659.25, 1.0, 0.32), 4.5)  # E5
add(chime(880.0, 1.0, 0.26), 4.7)   # A5
add(chime(1046.5, 1.0, 0.30), 5.0)  # C6
# 8. closing pad under the settle, fading out 4.6 -> 7.6 s
pad_len = int(3.0 * SR)
pt = np.arange(pad_len) / SR
pad = sum(np.sin(2 * np.pi * f * pt) for f in (220.0, 277.18, 329.63)) / 3
pad = pad * np.minimum(1, pt / 0.8) * np.linspace(1, 0, pad_len) ** 1.5
add(0.10 * pad, 5.2)

# gentle master: soft clip + normalise to about -2 dBFS, then a short fade at the very end
out = np.tanh(out * 1.2) / np.tanh(1.2)
peak = np.max(np.abs(out))
out = out / peak * 0.8
out[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))

pcm = (np.clip(out, -1, 1) * 32767).astype('<i2')
stereo = np.repeat(pcm[:, None], 2, axis=1)
with wave.open('logo3d/intro3d_sound.wav', 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(stereo.tobytes())
print('ok, seconds:', round(len(out) / SR, 2), 'peak before norm:', round(float(peak), 3))
