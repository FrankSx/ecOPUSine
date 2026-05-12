#!/usr/bin/env python3
"""
ecOPUSine::APCO25_WAVEFORM v6.0 CLI Decoder
Production-grade C4FM audio-data transport decoder
Auto-syncs via preamble correlation. Survives YouTube re-encode.

Usage:
    python decoder.py <input.mp4|webm|wav> [--verbose] [--offset N]

Examples:
    python decoder.py ecOPUSine_c4fm_v6_UPLOAD.mp4
    python decoder.py youtube_download.mp4 --verbose
    python decoder.py signal.wav --offset 1749
"""
import sys, argparse, numpy as np
from scipy.signal import hilbert

def hamming_decode(encoded_bits):
    """Hamming(7,4) decoder with single-bit error correction."""
    decoded = []
    for i in range(0, len(encoded_bits), 7):
        chunk = encoded_bits[i:i+7]
        if len(chunk) < 7:
            break
        p1, p2, d1, p3, d2, d3, d4 = chunk
        s1 = p1 ^ d1 ^ d2 ^ d4
        s2 = p2 ^ d1 ^ d3 ^ d4
        s3 = p3 ^ d2 ^ d3 ^ d4
        syndrome = (s3 << 2) | (s2 << 1) | s1
        if syndrome != 0 and syndrome <= 7:
            chunk[syndrome - 1] ^= 1
        decoded.extend([chunk[2], chunk[4], chunk[5], chunk[6]])
    return decoded

def find_preamble_offset(signal, sr=48000, sym_rate=15, preamble_len=16):
    """Find symbol timing offset via preamble correlation."""
    sps = int(sr / sym_rate)
    ref = np.zeros(preamble_len * sps, dtype=np.float64)
    phase = 0.0
    dt = 1.0 / sr
    freq = 6400  # Symbol 2 frequency
    for i in range(preamble_len * sps):
        ref[i] = np.sin(phase)
        phase += 2 * np.pi * freq * dt

    corr = np.correlate(signal[:sps * 50], ref, mode='valid')
    peak = np.argmax(np.abs(corr))
    return peak, np.max(np.abs(corr))

def decode_c4fm(signal, offset, sr=48000, sym_rate=15):
    """Decode C4FM symbols using coherent correlation detection."""
    sps = int(sr / sym_rate)
    freqs = [4800, 5600, 6400, 7200]
    symbols = []

    for i in range(offset, len(signal) - sps, sps):
        segment = signal[i + int(sps * 0.05):i + sps - int(sps * 0.05)]
        if len(segment) == 0:
            continue
        t = np.arange(len(segment)) / sr
        corrs = []
        for f in freqs:
            ref = np.exp(2j * np.pi * f * t)
            corrs.append(np.abs(np.dot(segment, ref)))
        symbols.append(np.argmax(corrs))
    return symbols

def decode_payload(symbols):
    """Extract payload from decoded symbol stream."""
    bits = []
    for sym in symbols:
        bits.append((sym >> 1) & 1)
        bits.append(sym & 1)

    preamble = [1, 0] * 16
    for i in range(len(bits) - 32):
        if bits[i:i+32] == preamble:
            length_bits = bits[i+32:i+48]
            length = 0
            for b in length_bits:
                length = (length << 1) | b

            hamming_bits = bits[i+48:i+48+length*14]
            data_bits = hamming_decode(hamming_bits)

            lfsr = 0x1FF
            payload_bits = []
            for bit in data_bits:
                feedback = ((lfsr >> 11) ^ (lfsr >> 4)) & 1
                lfsr = ((lfsr << 1) | feedback) & 0xFFF
                payload_bits.append(bit ^ feedback)

            payload_bytes = bytearray()
            for j in range(0, len(payload_bits), 8):
                byte = 0
                for k in range(8):
                    if j + k < len(payload_bits):
                        byte = (byte << 1) | payload_bits[j + k]
                payload_bytes.append(byte)

            return bytes(payload_bytes).decode('utf-8', errors='replace'), i, length
    return None, 0, 0

def main():
    parser = argparse.ArgumentParser(description='ecOPUSine C4FM Decoder v6.0')
    parser.add_argument('input', help='Input media file (mp4/webm/wav)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')
    parser.add_argument('--offset', type=int, default=None, help='Manual symbol offset (samples)')
    args = parser.parse_args()

    print("=" * 60)
    print("ecOPUSine::APCO25_WAVEFORM v6.0 Decoder")
    print("=" * 60)

    import subprocess
    result = subprocess.run(['ffmpeg', '-y', '-i', args.input,
                             '-vn', '-ar', '48000', '-ac', '1', '-f', 's16le',
                             '/tmp/c4fm_decode_temp.pcm'],
                            capture_output=True)

    if result.returncode != 0:
        print(f"FFmpeg error: {result.stderr.decode()[-200:]}")
        sys.exit(1)

    pcm = np.fromfile('/tmp/c4fm_decode_temp.pcm', dtype=np.int16)
    signal = pcm.astype(np.float64) / 32767.0

    print(f"Loaded {len(signal)} samples ({len(signal)/48000:.3f}s)")

    if args.offset is not None:
        offset = args.offset
        print(f"Using manual offset: {offset} samples")
    else:
        offset, corr_peak = find_preamble_offset(signal)
        print(f"Preamble sync offset: {offset} samples ({offset/48000:.4f}s)")
        print(f"Correlation peak: {corr_peak:.2e}")

    symbols = decode_c4fm(signal, offset)
    print(f"Decoded {len(symbols)} symbols")

    if args.verbose:
        print(f"First 20 symbols: {symbols[:20]}")

    payload, preamble_pos, length = decode_payload(symbols)
    if payload:
        print(f"\n{'=' * 60}")
        print(f"PAYLOAD: {payload}")
        print(f"{'=' * 60}")
        print(f"Preamble position: bit {preamble_pos}")
        print(f"Payload length: {length} bytes")
    else:
        print("\nNo valid payload found")
        if args.verbose:
            print("Tip: Try --offset with different values (0, 1000, 1749, 2000)")

if __name__ == '__main__':
    main()
