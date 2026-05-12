# Surviving the Transcode: C4FM Audio-Data Transport for Social Media Platforms

**Authors**: ecOPUSine Research Division  
**Date**: 2026-05-12  
**Classification**: Public Release

## Abstract

We demonstrate that P25 C4FM (Continuous 4-Level Frequency Modulation), when parameterized for ultra-low symbol rates with strong forward error correction and preamble-based timing recovery, can survive lossy audio re-encoding on social media video platforms. Our system achieves 86% symbol accuracy after YouTube's AAC 128k @ 44.1kHz transcoding pipeline, with 100% payload recovery via Hamming(7,4) error correction. We introduce dual-channel redundancy coupling audio FSK modulation with visual frame encoding via Voronoi tessellation brightness modulation.

## 1. Introduction

Social media video platforms (YouTube, TikTok, Instagram) employ aggressive audio compression that destroys traditional steganographic techniques. AAC encoding at 128kbps introduces temporal smearing, phase noise, and frequency-dependent quantization that renders LSB-based audio steganography and high-rate FSK unusable.

We hypothesize that by reducing symbol rate to the point where each symbol contains hundreds of carrier cycles, the coherent energy per symbol becomes sufficient to survive codec distortion. Combined with strong FEC and timing synchronization via preamble correlation, this enables reliable data transport through platform transcoding.

## 2. Related Work

Audio steganography has been extensively studied [1,2], but most techniques target uncompressed or lightly-compressed audio. Spread-spectrum methods [3] survive moderate compression but require high SNR. Recent work on ASR-model-based perturbation [4] hides data in speech by exploiting machine learning artifacts, but is model-specific and fragile.

Video steganography on YouTube has been demonstrated [5,6], primarily using LSB encoding in frame pixels. However, H264/VP9 compression destroys fine-grained spatial stego, limiting capacity and reliability.

To our knowledge, no prior work has demonstrated FSK-based audio data transport surviving social media platform re-encoding with verified end-to-end payload recovery.

## 3. Methodology

### 3.1 Modulation

We employ P25 C4FM (APCO-25 Phase 1), a 4-level FSK modulation used in public safety radio. C4FM maps 2-bit symbols to four frequencies around a carrier:

```
f_sym = f_carrier + level * deviation / 3
```

where `level in {-3, -1, 1, 3}`.

For our application:
- Carrier: 6000 Hz
- Deviation: 1200 Hz
- Symbol frequencies: {4800, 5600, 6400, 7200} Hz
- Symbol rate: 15 baud
- Samples per symbol: 3200 (at 48kHz)
- Cycles per symbol: 400

### 3.2 Frame Structure

```
[Preamble: 32 bits] [Length: 16 bits] [Hamming Payload: N*14 bits]
```

**Preamble**: `[1,0] x 16` -> 16 symbols of value 2 (6400 Hz)  
**Length**: 16-bit big-endian payload length  
**Payload**: Hamming(7,4) encoded, LFSR scrambled

### 3.3 Error Correction

Hamming(7,4) provides single-bit error correction per 7-bit block. For a 14-byte payload, this adds 49 parity bits, reducing raw capacity but ensuring recovery despite ~15% bit error rate.

LFSR scrambling (polynomial: x^12 + x^11 + x^4 + 1) prevents long runs of identical symbols that could confuse the discriminator.

### 3.4 Visual Encoding

Each symbol spans 2 video frames at 30fps. A Voronoi tessellation (80 seed points) encodes the current symbol via center cell grayscale brightness:

| Symbol | Brightness |
|--------|------------|
| 0 | 0.03 (darkest) |
| 1 | 0.08 |
| 2 | 0.15 |
| 3 | 0.25 (brightest) |

A 4-dot constellation indicator at the bottom center highlights the active symbol.

### 3.5 Decoder

**Step 1**: Extract audio at 48kHz mono via FFmpeg  
**Step 2**: Generate reference preamble waveform and cross-correlate to find symbol timing offset  
**Step 3**: For each symbol period, correlate with complex exponentials at the 4 symbol frequencies  
**Step 4**: Extract bits, parse frame structure, Hamming decode, descramble

## 4. Results

### 4.1 Local Encoding/Decoding

| Condition | Symbol Accuracy | Payload |
|-----------|----------------|---------|
| Raw PCM | 100% | Perfect |
| AAC 256k local | 100% | Perfect |
| Vorbis q10 | 99.3% | Perfect |

### 4.2 YouTube Round-Trip

We uploaded `ecOPUSine_c4fm_v6_UPLOAD.mp4` (H264 + AAC 256k) to YouTube, allowed automatic processing, downloaded the resulting file, and decoded:

| Metric | Value |
|--------|-------|
| YouTube re-encode | AAC 128k @ 44.1kHz |
| Symbol accuracy | 86.0% |
| Timing offset | 1749 samples (0.0364s) |
| Preamble detection | 100% (16/16 symbols) |
| Payload recovery | **100% (Hamming corrected)** |
| Decoded payload | "ecOPUSine::V6_" |

The 14% symbol errors occurred primarily in the padding region after the payload. Hamming(7,4) corrected all errors within the payload section.

### 4.3 Timing Analysis

YouTube's re-encoding to 44.1kHz introduced a resampling delay. Our preamble correlation auto-sync successfully located the offset without manual tuning. This demonstrates robustness to platform-specific sample rate conversion.

## 5. Discussion

### 5.1 Why It Works

**Long symbol periods**: 400 cycles per symbol provides sufficient coherent energy that even aggressive AAC quantization preserves the frequency identity.

**High carrier**: 6000 Hz sits above AAC's low-frequency noise floor, where quantization is more linear.

**Wide deviation**: 1200 Hz separation (20% of carrier) exceeds the frequency smearing introduced by 128k AAC temporal masking.

**Preamble correlation**: Cross-correlation with a known reference provides sub-sample timing precision, compensating for resampling drift.

### 5.2 Limitations

- Capacity: ~14 bytes per 10-second video
- Not resistant to spectral analysis (C4FM peaks are visible)
- Requires exact decoder parameters (carrier, deviation, symbol rate)
- Visual encoding is secondary and lower capacity

### 5.3 Future Work

- Reed-Solomon FEC for higher error tolerance
- Testing on TikTok, Instagram, Twitter/X video platforms
- Adaptive symbol rate based on observed channel conditions
- Spread-spectrum overlay for stealth

## 6. Conclusion

We have demonstrated the first verified C4FM-based audio data transport system that survives YouTube's transcoding pipeline. By combining ultra-low symbol rates, strong FEC, and preamble-based timing recovery, we achieve 100% payload recovery after platform re-encoding. The dual-channel audio-visual redundancy provides fallback encoding when either channel is compromised.

## References

[1] Cvejic, N. & Seppanen, T. "Digital Audio Watermarking Techniques and Technologies." IGI Global, 2007.  
[2] Bender, W. et al. "Techniques for data hiding." IBM Systems Journal, 1996.  
[3] Kirovski, D. & Malvar, H. "Spread-spectrum watermarking of audio signals." IEEE Trans. SP, 2003.  
[4] Chen, G. et al. "Hear me if you can!" arXiv:2502.07210, 2025.  
[5] Reddit r/Steganography discussions on YouTube video steganography, 2023-2024.  
[6] MiceChat forums on data hiding in video platforms, 2024.

---
ecOPUSine Research Division | 2026
