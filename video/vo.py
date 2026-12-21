"""Generate the voiceover with Piper (local TTS) and place each line in its scene slot.
Writes out/vo/track.wav (48 kHz mono) and out/vo/lines.json. Needs: pip install piper-tts,
and en_US-ryan-high.onnx(.json) from huggingface.co/rhasspy/piper-voices in out/vo/."""
import json, subprocess, wave, numpy as np
VOICE = "out/vo/en_US-ryan-high.onnx"
SR = 48000
# (start s, must end by s, text). Slots come from the scene timing in scene.html.
LINES = [
    (0.40, 4.75, "Your AI bill. Every month."),
    (5.15, 8.80, "Could a smaller model do this work? Nobody can prove it."),
    (9.30, 12.80, "Pord starts with the logs you already have."),
    (13.20, 14.95, "Every request your product made."),
    (15.10, 17.40, "Three hundred held out. Never trained on."),
    (17.60, 19.45, "First, the model you pay for today."),
    (19.65, 23.00, "Then every cheaper option. Same test."),
    (24.40, 27.80, "And pord tells you the truth."),
    # music drops at 28.0, hit at 28.5: this gap is left empty on purpose (#04, #13)
    (29.60, 31.80, "Even when the answer is no."),
    (32.20, 35.80, "When one passes, pord writes the rollout. With a fallback."),
    (36.30, 39.80, "Your bill goes down. And the model is yours."),
    (40.60, 45.30, "Pord. Own your intelligence. Stop renting it."),
]
D = 46.0
track = np.zeros(int(D * SR)); out = []
for i, (a, b, text) in enumerate(LINES):
    f = f"out/vo/line{i:02d}.wav"
    for ls in (1.0, 0.92, 0.85, 0.8):   # speed up only if the line overruns its slot
        subprocess.run(["python3", "-m", "piper", "-m", VOICE, "-f", f, "--length-scale", str(ls), "--sentence-silence", "0.15"],
                       input=text.encode(), check=True, capture_output=True)
        with wave.open(f) as w:
            sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767
        nz = np.where(np.abs(x) > 0.01)[0]; x = x[max(0, nz[0] - 200): nz[-1] + 2400]   # trim
        dur = len(x) / sr
        if a + dur <= b: break
    # resample to 48 kHz (linear is fine for speech at this ratio), level-match lines
    xi = np.interp(np.arange(int(dur * SR)) / SR, np.arange(len(x)) / sr, x)
    xi *= 0.16 / np.sqrt((xi ** 2).mean())
    s = int(a * SR); track[s:s + len(xi)] += xi[: len(track) - s]
    out.append({"start": a, "end": round(a + dur, 3), "slot_end": b, "length_scale": ls, "text": text, "fits": a + dur <= b})
with wave.open("out/vo/track.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
json.dump(out, open("out/vo/lines.json", "w"), indent=1)
for o in out: print(f"{o['start']:5.2f}-{o['end']:6.2f} (slot {o['slot_end']:5.2f}) x{o['length_scale']} {'ok ' if o['fits'] else 'OVER'} {o['text']}")
