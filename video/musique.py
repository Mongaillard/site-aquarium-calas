# Bande-son originale du film (synthèse numérique, 120 BPM), calée sur les scènes de video/scene.html.
# Usage : python3 video/musique.py video/sortie/musique.wav
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, sawtooth
from scipy.io import wavfile

SR = 44100
DUREE = 86.6
N = int(SR * DUREE)
G = np.zeros((2, N))        # bus sec
REV = np.zeros((2, N))      # envoi réverbération
SC = np.zeros((2, N))       # bus soumis au « pompage » (basse, nappe)
rng = np.random.default_rng(3)
BEAT = 0.5


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def filt(x, kind, f, order=2):
    sos = butter(order, f, btype=kind, fs=SR, output='sos')
    return sosfilt(sos, x)


def put(bus, t0, sig, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i + len(sig) <= 0:
        return
    if i < 0:
        sig = sig[-i:]; i = 0
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    bus[0, i:i + len(sig)] += sig * gain * l * 1.414
    bus[1, i:i + len(sig)] += sig * gain * r * 1.414


def tt(d):
    return np.arange(int(d * SR)) / SR


# ——— Instruments ———
def kick():
    t = tt(0.5)
    f = 45 + 95 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 7.5)
    s[:200] += rng.normal(0, .25, 200) * np.linspace(1, 0, 200)
    return np.tanh(s * 1.6)


def clap():
    t = tt(0.35)
    n = rng.normal(0, 1, len(t))
    env = np.zeros(len(t))
    for d in (0, .011, .022):
        k = t >= d
        env[k] = np.maximum(env[k], np.exp(-(t[k] - d) * (55 if d < .02 else 16)))
    return filt(n * env, 'band', [900, 4200]) * 1.6


def hat(ouvert=False):
    t = tt(0.45 if ouvert else 0.08)
    n = rng.normal(0, 1, len(t))
    return filt(n, 'high', 7500) * np.exp(-t * (9 if ouvert else 70))


def basse(m, d):
    t = tt(d)
    f = hz(m)
    s = sawtooth(2 * np.pi * f * t) * .55 + np.sin(2 * np.pi * f * t)
    s = filt(s, 'low', 520)
    env = np.minimum(1, t / .006) * np.exp(-t * 3) * np.clip((d - t) / .02, 0, 1)
    return s * env


def nappe(notes, d, att=.35, rel=.8, clair=1700):
    t = tt(d + rel)
    s = np.zeros(len(t))
    for m in notes:
        f = hz(m)
        for det in (-0.08, 0, 0.09):
            s += sawtooth(2 * np.pi * f * (1 + det / 100 * 6) * t + rng.uniform(0, 6))
    s = filt(s / (len(notes) * 3), 'low', clair)
    env = np.minimum(1, t / att) * np.clip(1 - (t - d) / rel, 0, 1)
    return s * env


def cloche(m, d=.6):
    t = tt(d)
    f = hz(m)
    s = np.sin(2 * np.pi * f * t) + .28 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 9) + .12 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 14)
    return s * np.minimum(1, t / .003) * np.exp(-t * 6.5)


def stab(notes):
    return nappe(notes, .18, att=.004, rel=.25, clair=3200) * 1.4


def crash(d=2.6):
    t = tt(d)
    n = rng.normal(0, 1, len(t))
    return filt(n, 'high', 3800) * np.exp(-t * 2.2) * .9


def montee(d, f0=300, f1=6000):
    t = tt(d)
    n = rng.normal(0, 1, len(t))
    out = np.zeros(len(t))
    seg = 8
    for k in range(seg):
        a, b = int(k * len(t) / seg), int((k + 1) * len(t) / seg)
        fc = f0 * (f1 / f0) ** (k / seg)
        out[a:b] = filt(n, 'band', [fc * .7, min(fc * 1.4, 20000)])[a:b]
    sweep = np.sin(2 * np.pi * np.cumsum(200 * (8 ** (t / d))) / SR) * .25
    return (out + sweep) * (t / d) ** 2.2


def souffle(d=.7):
    t = tt(d)
    n = filt(rng.normal(0, 1, len(t)), 'band', [400, 3000])
    return n * np.sin(np.pi * t / d) ** 2 * .7


def declencheur():
    s = np.zeros(int(.25 * SR))
    for d, g in ((0, 1), (.075, .7)):
        i = int(d * SR)
        t = tt(.03)
        c = filt(rng.normal(0, 1, len(t)), 'band', [1800, 6500]) * np.exp(-t * 180) * g
        s[i:i + len(c)] += c
    t = tt(.25)
    s += filt(rng.normal(0, 1, len(t)), 'band', [500, 1500]) * np.exp(-t * 40) * .25
    return s * 1.8


def boom(d=2.2):
    t = tt(d)
    f = 38 + 60 * np.exp(-t * 6)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)


def bip(m):
    t = tt(.16)
    return np.sin(2 * np.pi * hz(m) * t) * np.minimum(1, t / .004) * np.exp(-t * 18)


# ——— Harmonie : la mineur, i – VI – III – VII ———
ACCORDS = [
    (45, [57, 60, 64, 67]),   # Am7
    (41, [53, 57, 60, 64]),   # Fmaj7
    (48, [55, 60, 64, 71]),   # Cmaj7
    (43, [55, 59, 62, 69]),   # G add9
]


def accord(t):
    return ACCORDS[int(t // 2) % 4]


KICK, CLAP, HATF, HATO = kick(), clap(), hat(), hat(True)


def groove(a, b, kicks=True, demi=False, arp=True, hats16=False, arp_oct=0):
    t = a
    while t < b - 1e-6:
        mesure_pos = round((t % 2) / BEAT)  # 0..3
        if kicks and (not demi or mesure_pos in (0, 2)):
            put(G, t, KICK, .95)
            SCK.append(t)
        if mesure_pos in (1, 3) and not demi:
            put(G, t, CLAP, .42, -.05); put(REV, t, CLAP, .18)
        put(G, t + .25, HATF, .30, .25)
        if hats16:
            put(G, t + .125, HATF, .14, -.3); put(G, t + .375, HATF, .14, -.3)
        if mesure_pos == 3:
            put(G, t + .25, HATO, .16, .3)
        racine, notes = accord(t)
        for k in (0, 1):
            put(SC, t + k * .25, basse(racine + (12 if (k == 1 and mesure_pos == 3) else 0), .22), .55)
        if arp:
            ordre = [0, 2, 1, 3, 2, 1, 3, 2]
            for k in range(2):
                m = notes[ordre[(mesure_pos * 2 + k) % 8]] + 12 + arp_oct
                put(G, t + k * .25, cloche(m), .12, .4 if k else -.4)
                put(REV, t + k * .25, cloche(m), .12)
        t += BEAT


SCK = []

# Nappes sur tout le morceau (sauf silences dramatiques)
for t0 in np.arange(0, 86, 2.0):
    if 79 <= t0 < 80:
        continue
    racine, notes = accord(t0 if t0 >= 8 else 0)
    g = .30 if t0 >= 8 else .34 * min(1, (t0 + 2) / 4)
    if 60 <= t0 < 62:
        g = .38
    sig = nappe(notes, 2.0, clair=1100 if t0 < 8 or 60 <= t0 < 62 or t0 >= 80 else 1700)
    put(SC, t0, sig, g, -.2); put(SC, t0 + .012, sig, g * .9, .2)
    put(REV, t0, sig, g * .35)

# Introduction : bips du compte à rebours, montée, flash
for t0, m in ((1, 81), (2, 81), (3, 81), (4, 88)):
    put(G, t0, bip(m), .32); put(REV, t0, bip(m), .2)
put(G, 2.0, montee(2.5, 400, 9000), .22)
put(G, 4.5, declencheur(), .55); put(REV, 4.5, declencheur(), .3)
put(G, 4.5, boom(), .7); put(G, 4.5, crash(3.5), .35); put(REV, 4.5, crash(3.5), .2)
for k, m in enumerate([69, 72, 76, 79, 81, 84, 88]):
    put(G, 4.6 + k * .25, cloche(m, 1.2), .14, (k % 2) * .6 - .3); put(REV, 4.6 + k * .25, cloche(m, 1.2), .2)
put(G, 6.0, montee(2.0, 300, 12000), .32)
for k in range(16):  # roulement de claps accéléré
    tk = 7.0 + (1 - (1 - k / 16) ** 1.6) * 0.98
    put(G, tk, CLAP, .12 + .3 * k / 16)

# Groove principal
put(G, 8.0, crash(), .38); put(REV, 8.0, crash(), .2)
groove(8, 16)
groove(16, 22, arp=False)
groove(22, 30, arp_oct=0)
groove(30, 38, arp_oct=12)
groove(38, 46, demi=True, arp=True, arp_oct=12)
groove(46, 52)
groove(52, 58.5, hats16=True)
put(G, 58.0, montee(2.0, 300, 12000), .34)
for k in range(16):
    tk = 59.0 + (1 - (1 - k / 16) ** 1.6) * 0.98
    put(G, tk, CLAP, .12 + .3 * k / 16)
# Coulisses : flash, cassure
put(G, 60.0, declencheur(), .55); put(G, 60.0, boom(), .75); put(G, 60.0, crash(3), .35); put(REV, 60.0, crash(3), .25)
put(G, 61.0, montee(1.0, 500, 10000), .25)
put(G, 62.0, crash(), .3)
groove(62, 70.5, arp_oct=0)
groove(70.5, 76, hats16=True, arp_oct=12)
# Récapitulatif : un accent par mot
for k in range(6):
    t0 = 76 + k * .5
    racine, notes = accord(t0)
    put(G, t0, KICK, .95); put(G, t0, CLAP, .35); put(G, t0, stab([n + 12 for n in notes]), .38)
    put(REV, t0, stab([n + 12 for n in notes]), .25)
    put(SC, t0, basse(racine, .4), .6)
    put(G, t0 + .25, HATF, .3)
put(G, 79.0, montee(1.0, 300, 14000), .38)
# Final
put(G, 80.0, declencheur(), .5); put(G, 80.0, boom(3), .85); put(G, 80.0, crash(4), .45); put(REV, 80.0, crash(4), .3)
put(G, 80.0, KICK, 1.0)
for k, m in enumerate([57, 64, 69, 72, 76, 81, 84, 88, 93]):
    put(G, 80.2 + k * .18, cloche(m, 1.6), .13, (k % 2) * .6 - .3); put(REV, 80.2 + k * .18, cloche(m, 1.6), .22)
# Souffles de transition
for t0 in (16, 22, 30, 38, 46, 52, 70.5):
    put(G, t0 - .5, souffle(.75), .3); put(REV, t0 - .5, souffle(.75), .15)

# ——— « Pompage » de la basse et de la nappe par la grosse caisse ———
gain = np.ones(N)
t = np.arange(N) / SR
for k in SCK:
    i = int(k * SR); j = min(N, i + int(.4 * SR))
    gain[i:j] = np.minimum(gain[i:j], 1 - .55 * np.exp(-(t[i:j] - k) * 9))
G += SC * gain

# ——— Réverbération (réponse impulsionnelle synthétique) ———
ri_t = tt(2.4)
for c in range(2):
    ri = rng.normal(0, 1, len(ri_t)) * np.exp(-ri_t * 2.6)
    ri = filt(ri, 'low', 6000) * .05
    G[c] += fftconvolve(REV[c], ri)[:N]

# ——— Mastering ———
G = filt(G, 'high', 28)
G[:, -int(3.0 * SR):] *= np.linspace(1, 0, int(3.0 * SR)) ** 1.5
G /= np.max(np.abs(G)) + 1e-9
G = np.tanh(G * 1.5) / np.tanh(1.5)
G *= .89 / np.max(np.abs(G))
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'musique.wav', SR, (G.T * 32767).astype(np.int16))
print('ok', DUREE, 's')
