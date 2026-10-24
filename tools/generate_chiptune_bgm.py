import math
import struct
import wave
import os

sample_rate = 22050
bpm = 120
beat_duration = 60.0 / bpm  # 0.5s per beat
sixteenth = beat_duration / 4.0 # 0.125s

def midi_to_freq(m):
    if m == 0: return 0.0
    return 440.0 * (2.0 ** ((m - 69) / 12.0))

# All standard note names from octave 2 to 6
NOTE_MAP = {'R': 0}
names = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
for octave in range(1, 7):
    for i, name in enumerate(names):
        NOTE_MAP[f'{name}{octave}'] = (octave + 1) * 12 + i

# 16-bar progression in C Major / A Minor (Cozy 8-bit Village CTF Theme):
chord_prog = [
    ('C', 4), ('G', 4), ('Am', 4), ('Em', 4),
    ('F', 4), ('C', 4), ('F', 4), ('G', 4),
    ('C', 4), ('G', 4), ('Am', 4), ('Em', 4),
    ('F', 4), ('G', 4), ('C', 4), ('C', 4)
]

total_beats = sum(b for _, b in chord_prog) # 64 beats = 32.0s
total_duration = total_beats * beat_duration
total_samples = int(total_duration * sample_rate)

# Melody notes (note, duration in sixteenths)
melody_score = [
    # Bar 1 (C)
    ('E5', 2), ('G5', 2), ('C6', 4), ('B5', 2), ('A5', 2), ('G5', 4),
    # Bar 2 (G)
    ('D5', 2), ('F5', 2), ('B5', 4), ('A5', 2), ('G5', 2), ('F5', 4),
    # Bar 3 (Am)
    ('C5', 2), ('E5', 2), ('A5', 4), ('G5', 2), ('F5', 2), ('E5', 4),
    # Bar 4 (Em)
    ('B4', 2), ('D5', 2), ('G5', 4), ('F5', 2), ('E5', 2), ('D5', 4),
    # Bar 5 (F)
    ('A4', 2), ('C5', 2), ('F5', 4), ('E5', 2), ('D5', 2), ('C5', 4),
    # Bar 6 (C)
    ('G4', 2), ('C5', 2), ('E5', 4), ('D5', 2), ('C5', 2), ('E5', 4),
    # Bar 7 (F)
    ('F5', 2), ('A5', 2), ('C6', 4), ('B5', 2), ('A5', 2), ('G5', 2), ('F5', 2),
    # Bar 8 (G)
    ('G5', 4), ('B5', 4), ('D6', 4), ('R', 4),

    # Bar 9 (C - variation)
    ('C6', 2), ('B5', 2), ('A5', 2), ('G5', 2), ('E5', 4), ('G5', 4),
    # Bar 10 (G)
    ('B5', 2), ('A5', 2), ('G5', 2), ('F5', 2), ('D5', 4), ('G5', 4),
    # Bar 11 (Am)
    ('A5', 2), ('G5', 2), ('F5', 2), ('E5', 2), ('C5', 4), ('E5', 4),
    # Bar 12 (Em)
    ('G5', 2), ('F5', 2), ('E5', 2), ('D5', 2), ('B4', 4), ('D5', 4),
    # Bar 13 (F)
    ('F5', 2), ('A5', 2), ('C6', 2), ('A5', 2), ('F5', 4), ('A5', 4),
    # Bar 14 (G)
    ('G5', 2), ('B5', 2), ('D6', 2), ('B5', 2), ('G5', 4), ('B5', 4),
    # Bar 15-16 (C - resolution)
    ('C6', 8), ('E6', 4), ('D6', 4),
    ('C6', 12), ('R', 4)
]

def pulse_wave(phase, duty=0.5):
    return 1.0 if (phase % 1.0) < duty else -1.0

def triangle_wave(phase):
    p = phase % 1.0
    return 4.0 * p - 1.0 if p < 0.5 else 3.0 - 4.0 * p

samples = [0.0] * total_samples

# 1. Render Melody
cur_sample = 0
for note, dur_sixteenth in melody_score:
    note_samples = int(dur_sixteenth * sixteenth * sample_rate)
    if note != 'R':
        freq = midi_to_freq(NOTE_MAP[note])
        for s in range(note_samples):
            idx = cur_sample + s
            if idx >= total_samples: break
            t = s / sample_rate
            env = min(1.0, s / (0.01 * sample_rate)) * max(0.2, 1.0 - (s / note_samples) * 0.3)
            if s > note_samples * 0.88:
                env *= max(0.0, 1.0 - (s - note_samples * 0.88) / (note_samples * 0.12))
            val = pulse_wave(freq * t, duty=0.25) * env * 0.22
            samples[idx] += val
    cur_sample += note_samples

# 2. Render Bass
bass_patterns = {
    'C': ['C3', 'G3', 'C4', 'G3'],
    'G': ['G2', 'D3', 'G3', 'D3'],
    'Am': ['A2', 'E3', 'A3', 'E3'],
    'Em': ['E2', 'B2', 'E3', 'B2'],
    'F': ['F2', 'C3', 'F3', 'C3']
}

cur_beat = 0
for chord, beats in chord_prog:
    pat = bass_patterns[chord]
    for b in range(beats):
        note = pat[b % len(pat)]
        freq = midi_to_freq(NOTE_MAP[note])
        beat_s = int(beat_duration * sample_rate)
        start_s = int(cur_beat * beat_duration * sample_rate)
        for s in range(beat_s):
            idx = start_s + s
            if idx >= total_samples: break
            t = s / sample_rate
            env = min(1.0, s / (0.015 * sample_rate)) * max(0.3, 1.0 - (s / beat_s) * 0.3)
            val = triangle_wave(freq * t) * env * 0.26
            samples[idx] += val
        cur_beat += 1

# 3. Render Arpeggio
chord_notes = {
    'C': ['C4', 'E4', 'G4', 'C5'],
    'G': ['G3', 'B3', 'D4', 'G4'],
    'Am': ['A3', 'C4', 'E4', 'A4'],
    'Em': ['E3', 'G3', 'B3', 'E4'],
    'F': ['F3', 'A3', 'C4', 'F4']
}

cur_beat = 0
for chord, beats in chord_prog:
    arp = chord_notes[chord]
    for b in range(beats):
        for sub in range(4):
            n = arp[sub % len(arp)]
            freq = midi_to_freq(NOTE_MAP[n])
            sub_s = int(sixteenth * sample_rate)
            start_s = int((cur_beat * beat_duration + sub * sixteenth) * sample_rate)
            for s in range(sub_s):
                idx = start_s + s
                if idx >= total_samples: break
                t = s / sample_rate
                env = min(1.0, s / (0.008 * sample_rate)) * max(0.1, 1.0 - (s / sub_s) * 0.5)
                val = pulse_wave(freq * t, duty=0.5) * env * 0.08
                samples[idx] += val
        cur_beat += 1

# Normalize and convert to 16-bit PCM WAV
max_amp = max(abs(s) for s in samples) or 1.0
scale = 0.85 / max_amp

os.makedirs("CTFd/themes/tecart/static/sounds", exist_ok=True)
wav_path = "CTFd/themes/tecart/static/sounds/tecart-bgm.wav"

with wave.open(wav_path, "wb") as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(sample_rate)
    data = bytearray()
    for s in samples:
        int_val = int(s * scale * 32767.0)
        int_val = max(-32767, min(32767, int_val))
        data.extend(struct.pack("<h", int_val))
    wf.writeframes(data)

print(f"Generated {wav_path} (Duration: {total_duration:.2f}s, Samples: {total_samples})")
