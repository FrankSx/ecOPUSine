#!/usr/bin/env python3
"""
ecOPUSine::APCO25_WAVEFORM v6.0 Generator
Creates C4FM-encoded video files with dual-channel (audio+visual) payload transport.

Usage:
    python generator.py "your payload text" output.mp4

Requirements: ffmpeg, numpy, scipy, matplotlib
"""
import sys, os, subprocess, numpy as np
from scipy.spatial import Voronoi
from matplotlib.patches import Polygon
import matplotlib.pyplot as plt

class P25C4FM:
    SYMBOL_LEVELS = np.array([-3.0, -1.0, 1.0, 3.0])

    def __init__(self, sample_rate=48000, symbol_rate=15, carrier=6000, deviation=1200):
        self.sample_rate = sample_rate
        self.symbol_rate = symbol_rate
        self.carrier = carrier
        self.deviation = deviation
        self.samples_per_symbol = int(sample_rate / symbol_rate)

    def modulate(self, symbols):
        total_samples = len(symbols) * self.samples_per_symbol
        waveform = np.zeros(total_samples, dtype=np.float64)
        phase = 0.0
        dt = 1.0 / self.sample_rate

        for i, sym in enumerate(symbols):
            level = self.SYMBOL_LEVELS[sym % 4]
            freq = self.carrier + level * self.deviation / 3.0
            for j in range(self.samples_per_symbol):
                idx = i * self.samples_per_symbol + j
                waveform[idx] = np.sin(phase)
                phase += 2 * np.pi * freq * dt

        max_val = np.max(np.abs(waveform))
        if max_val > 0:
            waveform = waveform / max_val * 0.85
        return waveform.astype(np.float32)

def hamming_encode(data_bits):
    encoded = []
    for i in range(0, len(data_bits), 4):
        chunk = data_bits[i:i+4]
        if len(chunk) < 4:
            chunk = chunk + [0]*(4-len(chunk))
        p1 = chunk[0] ^ chunk[1] ^ chunk[3]
        p2 = chunk[0] ^ chunk[2] ^ chunk[3]
        p3 = chunk[1] ^ chunk[2] ^ chunk[3]
        encoded.extend([p1, p2, chunk[0], p3, chunk[1], chunk[2], chunk[3]])
    return encoded

def generate_frames(symbols, output_dir, fps=30):
    os.makedirs(output_dir, exist_ok=True)

    np.random.seed(42)
    points = np.random.rand(80, 2)
    points = np.vstack([points, [[0,0], [1,0], [0,1], [1,1], [0.5,0], [0.5,1], [0,0.5], [1,0.5]]])
    vor = Voronoi(points)
    valid_regions = [r for r in vor.regions if r and -1 not in r]

    symbol_to_gray = {0: 0.03, 1: 0.08, 2: 0.15, 3: 0.25}
    total_frames = len(symbols) * (fps // 15)

    for frame_idx in range(total_frames):
        sym_idx = frame_idx // 2
        sym = symbols[sym_idx] if sym_idx < len(symbols) else 0

        fig, ax = plt.subplots(1, 1, figsize=(9.42, 10.8), dpi=100)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect('equal')
        ax.axis('off')
        fig.patch.set_facecolor('#050505')
        ax.set_facecolor('#050505')

        for i in range(21):
            ax.axhline(y=i/20, color='#0a0a0a', linewidth=0.2, alpha=0.3)
            ax.axvline(x=i/20, color='#0a0a0a', linewidth=0.2, alpha=0.3)

        center_gray = symbol_to_gray.get(sym % 4, 0.05)

        for ridx, region in enumerate(valid_regions):
            polygon = [vor.vertices[i] for i in region]
            cx = np.mean([p[0] for p in polygon])
            cy = np.mean([p[1] for p in polygon])
            dist = np.sqrt((cx - 0.5)**2 + (cy - 0.5)**2)

            if dist < 0.15:
                gray = center_gray
                edge = '#00ff41'
                lw = 1.2
                alpha = 0.95
            elif dist < 0.35:
                gray = 0.02 + (np.sin(ridx * 0.5 + frame_idx * 0.05) * 0.5 + 0.5) * 0.04
                edge = '#1a1a1a'
                lw = 0.3
                alpha = 0.7
            else:
                gray = 0.01 + np.random.random() * 0.02
                edge = '#0f0f0f'
                lw = 0.2
                alpha = 0.5

            poly = Polygon(polygon, facecolor=(gray, gray, gray), 
                           edgecolor=edge, linewidth=lw, alpha=alpha)
            ax.add_patch(poly)

        ax.text(0.02, 0.98, f"S{sym:01d}", color='#00ff41', fontsize=8, 
                fontfamily='monospace', alpha=0.5, transform=ax.transAxes, fontweight='bold')

        const_x, const_y = 0.5, 0.05
        for ci in range(4):
            cx = const_x + (ci - 1.5) * 0.03
            color = '#00ff41' if ci == sym else '#1a1a1a'
            alpha = 0.8 if ci == sym else 0.3
            circle = plt.Circle((cx, const_y), 0.008, color=color, alpha=alpha)
            ax.add_patch(circle)

        plt.tight_layout(pad=0)
        plt.savefig(f'{output_dir}/frame_{frame_idx:04d}.png', dpi=100, 
                    facecolor='#050505', pad_inches=0)
        plt.close()

    return total_frames

def encode_payload(payload_str):
    payload = payload_str.encode('utf-8')

    bits = []
    for b in payload:
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)

    lfsr = 0x1FF
    scrambled = []
    for bit in bits:
        feedback = ((lfsr >> 11) ^ (lfsr >> 4)) & 1
        lfsr = ((lfsr << 1) | feedback) & 0xFFF
        scrambled.append(bit ^ feedback)

    hamming_bits = hamming_encode(scrambled)

    preamble = [1, 0] * 16
    length_bits = []
    length = len(payload)
    for i in range(15, -1, -1):
        length_bits.append((length >> i) & 1)

    full_bits = preamble + length_bits + hamming_bits

    bits_needed = 300 * 2
    if len(full_bits) < bits_needed:
        full_bits = full_bits + [0] * (bits_needed - len(full_bits))

    symbols = []
    for i in range(0, len(full_bits), 2):
        pair = full_bits[i:i+2]
        symbols.append((pair[0] << 1) | pair[1])

    return symbols, payload

def main():
    if len(sys.argv) < 3:
        print("Usage: python generator.py \"payload text\" output.mp4")
        sys.exit(1)

    payload_str = sys.argv[1]
    output_file = sys.argv[2]

    print("=" * 60)
    print("ecOPUSine::APCO25_WAVEFORM v6.0 Generator")
    print("=" * 60)

    symbols, payload = encode_payload(payload_str)
    print(f"Payload: {payload.decode()} ({len(payload)} bytes)")
    print(f"Symbols: {len(symbols)}")

    print("Generating C4FM waveform...")
    mod = P25C4FM()
    waveform = mod.modulate(symbols)

    stereo = np.zeros((len(waveform), 2), dtype=np.int16)
    stereo[:, 0] = (waveform * 32767).astype(np.int16)
    stereo[:, 1] = (waveform * 32767).astype(np.int16)

    pcm_path = '/tmp/c4fm_gen_temp.raw'
    stereo.tofile(pcm_path)

    print("Generating Voronoi frames...")
    frames_dir = '/tmp/c4fm_frames'
    total_frames = generate_frames(symbols, frames_dir)

    print("Encoding video...")
    cmd = [
        'ffmpeg', '-y',
        '-framerate', '30',
        '-i', f'{frames_dir}/frame_%04d.png',
        '-f', 's16le', '-ar', '48000', '-ac', '2',
        '-i', pcm_path,
        '-c:v', 'libx264',
        '-pix_fmt', 'yuv420p',
        '-crf', '23',
        '-preset', 'medium',
        '-vf', 'scale=720:826',
        '-c:a', 'aac',
        '-b:a', '256k',
        '-shortest',
        output_file
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"\n{'=' * 60}")
        print(f"SUCCESS: {output_file}")
        print(f"{'=' * 60}")
        print(f"Duration: {len(waveform)/48000:.1f}s")
        print(f"Upload to YouTube, download, then run decoder.py")
    else:
        print(f"Error: {result.stderr[-300:]}")

if __name__ == '__main__':
    main()
