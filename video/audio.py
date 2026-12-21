"""Synthesise the launch soundtrack from out/events.json (written by render.js).
Rules from the video-editing-craft skill: steady pulse under uneven cuts (#14),
music drops before the verdict (#13), reverb on the tail only (#15),
one continuous whoosh per dot move (#16)."""
import json, wave, sys
import numpy as np
SR = 48000
M = json.load(open("out/events.json"))
D, S, EV = M["D"], M["S"], M["EVENTS"]
BEAT = 0.5
n = int(D * SR)
music = np.zeros(n); sfx = np.zeros(n)
rng = np.random.default_rng(3)

def add(buf, t, sig, g=1.0):
    i = int(t * SR)
    if i >= n: return
    j = min(n, i + len(sig)); buf[i:j] += g * sig[: j - i]
def env(L, a=0.005, d=None):
    t = np.arange(int(L * SR)) / SR
    e = np.minimum(1, t / a)
    return e * (np.exp(-t / d) if d else 1)
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    # vectorised one-pole via lfilter-like loop in chunks is slow; use FFT lowpass instead
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))
def hp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(X * (f / fc) ** 2 / np.sqrt(1 + (f / fc) ** 4), len(x))
def conv(x, ir):
    L = len(x) + len(ir) - 1; N = 1 << (L - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:L]

t_ = lambda L: np.arange(int(L * SR)) / SR
def kick():
    t = t_(.35); f = 45 + 95 * np.exp(-t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(.35, .001, .12)
def hat():
    return hp(rng.standard_normal(int(.05 * SR)), 7000) * env(.05, .0005, .012)
def saw(f, L):
    t = t_(L); return 2 * ((t * f) % 1) - 1
def note(f, L, cut=600):
    return lp(saw(f, L) + .5 * saw(f * 1.005, L), cut) * env(L, .004, L * .45)
def pad(fs, L):
    t = t_(L); s = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t) for f in fs) / len(fs)
    e = np.minimum(1, t / .4) * np.minimum(1, (L - t) / .4); return s * e

# Am - F - C - G, one chord per bar (2 s)
CH = [(110.0, [220, 261.63, 329.63]), (87.31, [174.61, 220, 261.63]), (130.81, [261.63, 329.63, 392]), (98.0, [196, 246.94, 293.66])]
drop_t = next(e["t"] for e in EV if e["type"] == "drop")
hit_t = next(e["t"] for e in EV if e["type"] == "hit")
back_t = S["rollout"]; end_t = S["end"]

def beat_section(a, b, kick_on=True, g=1.0):
    k0 = int(np.ceil(a / BEAT - 1e-6))
    for k in range(k0, int(b / BEAT + 1e-6)):
        bt = k * BEAT
        if bt >= b: break
        root, ch = CH[(k // 4) % 4]
        if kick_on: add(music, bt, kick(), .9 * g)
        add(music, bt + BEAT / 2, hat(), .18 * g)
        for e in (0, BEAT / 2):  # bass in 8ths: the steady pulse
            add(music, bt + e, note(root, .24, 500), .32 * g)
        if k % 4 == 0: add(music, bt, pad(ch, 2.0), .12 * g)

# intro: drone pad only, rising under the counter
for k in range(0, 10, 4):
    add(music, k * BEAT, pad(CH[0][1], 2.0) * np.linspace(.3, 1, int(2 * SR)), .1)
beat_section(S["question"] + 2 / 30, drop_t)                      # full groove
add(music, back_t + 2 / 30, pad(CH[2][1], 2.0), .14)               # music returns softly
beat_section(back_t + 2 / 30 + 2 * BEAT, end_t, kick_on=True, g=.85)
# end: final chord, long, no beat (hold still)
add(music, end_t, pad([220, 261.63, 329.63, 440], D - end_t), .16)
add(music, end_t, note(55, 3.0, 300), .35)

# riser into the drop point, then silence
L = 1.6; r = hp(rng.standard_normal(int(L * SR)), 2000) * np.linspace(0, 1, int(L * SR)) ** 3
add(sfx, drop_t - L, r, .12)

# ---- sound effects ----
ir = rng.standard_normal(int(2.2 * SR)) * np.exp(-t_(2.2) / .55)
ir = lp(ir, 5000); ir /= np.abs(ir).sum() ** .5 * 4
for e in EV:
    t, ty = e["t"], e["type"]
    if ty == "key":
        c = hp(rng.standard_normal(int(.012 * SR)), 2500) * env(.012, .0003, .003)
        add(sfx, t + rng.uniform(-.006, .006), c, .09 + .03 * rng.random())
    elif ty == "enter":
        add(sfx, t, hp(rng.standard_normal(int(.03 * SR)), 1200) * env(.03, .0005, .008), .15)
        add(sfx, t, np.sin(2 * np.pi * 880 * t_(.12)) * env(.12, .001, .03), .25)
    elif ty in ("whoosh", "pour"):
        L = e.get("len", .8); x = rng.standard_normal(int(L * SR))
        # sweep: blend low- and high-passed noise across the move, one continuous sound
        w = np.linspace(0, 1, len(x)); x = (1 - w) * lp(x, 900) + w * hp(x, 1800)
        e_ = np.sin(np.pi * w) ** 2
        add(sfx, t, x * e_, .22 if ty == "whoosh" else .14)
    elif ty == "blip":
        f = [660, 587, 440][e["c"]]
        add(sfx, t, np.sin(2 * np.pi * f * t_(.18)) * env(.18, .001, .05), .22)
    elif ty == "tick-run":
        L = e["len"]; k = 0; tt = 0
        while tt < L:
            add(sfx, t + tt, np.sin(2 * np.pi * 3200 * t_(.01)) * env(.01, .0002, .002), .12 * (1 - .5 * tt / L))
            tt += .045 + .06 * (tt / L) ** 2  # slows as it lands
    elif ty == "step":
        add(sfx, t, np.sin(2 * np.pi * (440 + 110 * e["i"]) * t_(.25)) * env(.25, .001, .07), .25)
    elif ty == "cut-hit":
        add(sfx, t, hp(rng.standard_normal(int(.02 * SR)), 1500) * env(.02, .0003, .006), .15)
    elif ty == "hit":
        # dry transient stays sharp; reverb is fed only from the tail, 40 ms later (#15)
        body = (np.sin(2 * np.pi * np.cumsum(40 + 80 * np.exp(-t_(1.2) / .04)) / SR) * env(1.2, .0005, .35))
        click = hp(rng.standard_normal(int(.015 * SR)), 1000) * env(.015, .0002, .004)
        add(sfx, t, body, .9); add(sfx, t, click, .6)
        tail_src = body[int(.04 * SR):] * .5
        add(sfx, t + .04, conv(tail_src, ir), .35)
    elif ty == "flash":
        L = 1.2; x = hp(rng.standard_normal(int(L * SR)), 3000) * np.linspace(0, 1, int(L * SR)) ** 4
        add(sfx, t - L, x, .18)
        add(sfx, t, conv(np.sin(2 * np.pi * 1760 * t_(.3)) * env(.3, .001, .08), ir)[: int(2 * SR)], .2)
    elif ty == "end":
        add(sfx, t, kick(), .8)

# counter ticks in the opening (bill climbing)
tt = 1.6
while tt < 4.6:
    add(sfx, tt, np.sin(2 * np.pi * 2600 * t_(.008)) * env(.008, .0002, .002), .08)
    tt += .07
# sidechain-ish: duck music slightly under the verdict tail
room = lp(rng.standard_normal(n), 300) * .004
# voiceover: duck music (and a little of the effects) under the voice
import os
vo = np.zeros(n)
if os.path.exists("out/vo/track.wav"):
    with wave.open("out/vo/track.wav") as w:
        v = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767
    vo[: len(v)] = v[:n]
    k = int(.03 * SR); e = np.convolve(np.abs(vo), np.ones(k) / k, "same")
    e = np.clip(e / .05, 0, 1)
    att = int(.12 * SR); rel = int(.35 * SR)             # smooth: fast down, slow up
    sm = np.convolve(e, np.ones(att) / att, "same"); sm = np.maximum(sm, np.convolve(e, np.ones(rel) / rel, "same"))
    sm = np.clip(sm * 1.5, 0, 1)
    music *= 1 - .6 * sm; sfx *= 1 - .3 * sm
mix = music * .5 + sfx + room + vo * 1.6
fade = np.ones(n); fe = int((D - .6) * SR); fade[fe:] = np.linspace(1, 0, n - fe)
mix *= fade
mix = np.tanh(mix * 1.4) / np.tanh(1.4)
mix *= .89 / np.abs(mix).max()
# light stereo: tiny delay on one side for width
L_ = mix; R_ = np.concatenate([np.zeros(int(.008 * SR)), mix[: -int(.008 * SR)]]) * .9 + mix * .1
st = (np.stack([L_, R_], 1) * 32767).astype(np.int16)
with wave.open(sys.argv[1] if len(sys.argv) > 1 else "out/soundtrack.wav", "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
# stems for the solo-effects test (#12)
with wave.open("out/sfx-solo.wav", "wb") as w:
    s = sfx * fade; s = (np.tanh(s) * .89 / max(1e-9, np.abs(np.tanh(s)).max()) * 32767).astype(np.int16)
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes())
print("ok", D)
