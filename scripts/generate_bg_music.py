import numpy as np
import wave
import struct

SAMPLE_RATE = 44100
DURATION = 84.0 # 84 seconds

total_samples = int(SAMPLE_RATE * DURATION)
t = np.linspace(0, DURATION, total_samples, endpoint=False)

# Chords: C minor 7 (C, Eb, G, Bb) -> Ab maj 7 (Ab, C, Eb, G) -> Fm 7 (F, Ab, C, Eb) -> Gm 7 (G, Bb, D, F)
# Each chord lasts 4 beats (approx 2.4 seconds at 100 BPM)
BPM = 100
beat_len = 60.0 / BPM
bar_len = beat_len * 4 # 2.4s

chords = [
    [130.81, 155.56, 196.00, 233.08], # Cm7
    [103.83, 130.81, 155.56, 196.00], # Abmaj7
    [87.31, 103.83, 130.81, 155.56],  # Fm7
    [98.00, 116.54, 146.83, 174.61],  # Gm7
]

signal = np.zeros(total_samples, dtype=np.float32)

# Generate warm electric piano / pad chords
num_bars = int(np.ceil(DURATION / bar_len))
for bar in range(num_bars):
    chord = chords[bar % len(chords)]
    bar_start_idx = int(bar * bar_len * SAMPLE_RATE)
    bar_end_idx = min(total_samples, int((bar + 1) * bar_len * SAMPLE_RATE))
    bar_samples = bar_end_idx - bar_start_idx
    if bar_samples <= 0:
        continue
        
    t_bar = np.linspace(0, bar_samples / SAMPLE_RATE, bar_samples, endpoint=False)
    # Envelope: gentle attack (0.2s), slow decay
    env = np.ones(bar_samples, dtype=np.float32)
    att_samples = int(0.2 * SAMPLE_RATE)
    if bar_samples > att_samples:
        env[:att_samples] = np.linspace(0, 1, att_samples)
        env[att_samples:] = np.exp(-t_bar[att_samples:] * 0.4)
        
    for freq in chord:
        # Fundamental + gentle 2nd and 3rd harmonics (low-passed warm tone)
        tone = (
            0.6 * np.sin(2 * np.pi * freq * t_bar) +
            0.25 * np.sin(2 * np.pi * freq * 2 * t_bar) +
            0.1 * np.sin(2 * np.pi * freq * 3 * t_bar)
        )
        signal[bar_start_idx:bar_end_idx] += (tone * env * 0.15).astype(np.float32)

# Add a soft, low-key sub bass
for bar in range(num_bars):
    bass_freq = chords[bar % len(chords)][0] / 2.0 # root octave down
    bar_start_idx = int(bar * bar_len * SAMPLE_RATE)
    bar_end_idx = min(total_samples, int((bar + 1) * bar_len * SAMPLE_RATE))
    bar_samples = bar_end_idx - bar_start_idx
    if bar_samples <= 0:
        continue
    t_bar = np.linspace(0, bar_samples / SAMPLE_RATE, bar_samples, endpoint=False)
    env = np.exp(-t_bar * 0.3)
    signal[bar_start_idx:bar_end_idx] += (0.18 * np.sin(2 * np.pi * bass_freq * t_bar) * env).astype(np.float32)

# Soft kick/hi-hat groove
for beat in range(int(DURATION / beat_len)):
    idx = int(beat * beat_len * SAMPLE_RATE)
    if idx < total_samples:
        # Soft kick on beats 1 and 3
        if beat % 4 in (0, 2):
            k_len = min(int(0.15 * SAMPLE_RATE), total_samples - idx)
            t_k = np.linspace(0, k_len / SAMPLE_RATE, k_len, endpoint=False)
            kick = 0.22 * np.sin(2 * np.pi * (80 - 45 * t_k) * t_k) * np.exp(-t_k * 25)
            signal[idx:idx+k_len] += kick.astype(np.float32)
        # Soft hi-hat tick every beat
        h_len = min(int(0.04 * SAMPLE_RATE), total_samples - idx)
        t_h = np.linspace(0, h_len / SAMPLE_RATE, h_len, endpoint=False)
        hat = 0.04 * (np.random.rand(h_len) - 0.5) * np.exp(-t_h * 80)
        signal[idx:idx+h_len] += hat.astype(np.float32)

# Normalize and convert to 16-bit PCM
signal = signal / (np.max(np.abs(signal)) + 1e-6) * 0.35 # Peak at 35% (-9dB)
pcm16 = (signal * 32767).astype(np.int16)

with wave.open("audio/bg_music.wav", "wb") as wf:
    wf.setnchannels(2)
    wf.setsampwidth(2)
    wf.setframerate(SAMPLE_RATE)
    # Interleave stereo
    interleaved = np.empty((2 * total_samples,), dtype=np.int16)
    interleaved[0::2] = pcm16
    interleaved[1::2] = pcm16
    wf.writeframes(interleaved.tobytes())

print(f"Generated clean ambient background track: audio/bg_music.wav ({DURATION}s)")
