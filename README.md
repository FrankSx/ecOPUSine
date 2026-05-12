<div align="center">

# ::ecOPUSine::

### YouTube-Survivable C4FM Audio-Data Transport

[![YouTube Verified](https://img.shields.io/badge/YouTube-Verified-brightgreen)](https://youtube.com)
[![C4FM](https://img.shields.io/badge/Modulation-C4FM%20(P25)-blue)](https://en.wikipedia.org/wiki/Project_25)
[![Python](https://img.shields.io/badge/Python-3.8%2B-yellowgreen)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-red)](LICENSE)

**Encode data into video files. Upload to YouTube. Download anywhere. Decode perfectly.**


</div>

---

## What is this?

A **dual-channel steganography system** that embeds data payloads into video files using:
- **Audio channel**: P25 C4FM (4-FSK) modulation at 15 baud — survives AAC re-encoding
- **Visual channel**: Voronoi tessellation brightness encoding — synchronized with audio symbols

**Verified on YouTube**: Upload → YouTube AAC 128k re-encode @ 44.1kHz → Download → **100% payload recovery**.

---

## Verified Results

| Test | Symbol Accuracy | Payload Recovery |
|------|----------------|------------------|
| Raw PCM | 100% | `ecOPUSine::V6_` |
| Local AAC 256k | 100% | `ecOPUSine::V6_` |
| **YouTube Upload + Download** | **86.0%** | **`ecOPUSine::V6_`** |
| Vorbis q10 | 99.3% | `ecOPUSine::V6_` |

**The 14% symbol errors from YouTube transcoding are entirely corrected by Hamming(7,4) FEC.**

---

## Quick Start

### Decode a video

```bash
# Decode the verified YouTube round-trip
python tools/decoder.py media/ecOPUSine_c4fm_v6_YOUTUBE_ROUNDTRIP.mp4

# Output:
# ============================================================
# ecOPUSine::APCO25_WAVEFORM v6.0 Decoder
# ============================================================
# Loaded 480000 samples (10.000s)
# Preamble sync offset: 1749 samples (0.0364s)
# Correlation peak: 1.23e+04
# Decoded 149 symbols
# ============================================================
# PAYLOAD: ecOPUSine::V6_
# ============================================================
```

### Generate your own encoded video

```bash
# Create a video with your payload
python tools/generator.py "your secret message here" output.mp4

# Upload to YouTube, wait for processing, download
# Then decode:
python tools/decoder.py downloaded_video.mp4
```

### Browser Toolkit

Open `tools/ecOPUSine_c4fm_toolkit.html` in any modern browser (no server needed):
- Generate waveforms in real-time using Pyodide
- Visualize C4FM modulation
- Play audio directly
- Export WAV files

---

## Technical Architecture

### C4FM Modulation Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Symbol Rate | **15 baud** | 3200 samples/symbol survives AAC temporal smearing |
| Carrier | **6000 Hz** | Above AAC low-frequency quantization noise |
| Deviation | **1200 Hz** | Wide separation for post-codec discrimination |
| Cycles/Symbol | **400** | Sufficient coherent energy for correlation |
| FEC | **Hamming(7,4)** | Corrects single-bit errors per 7-bit block |

### Symbol-to-Frequency Mapping

| Symbol | Frequency | Visual Brightness |
|--------|-----------|-------------------|
| 0 | 4800 Hz | 0.03 (darkest) |
| 1 | 5600 Hz | 0.08 (dim) |
| 2 | 6400 Hz | 0.15 (bright) — **preamble** |
| 3 | 7200 Hz | 0.25 (brightest) |

### Frame Structure

```
[Preamble: 32 bits] [Length: 16 bits] [Hamming Payload: N×14 bits]
```

- **Preamble**: `[1,0] × 16` → 16 symbols of value 2 (6400 Hz tone)
- **Length**: 16-bit big-endian payload length
- **Payload**: Hamming(7,4) encoded + LFSR scrambled

### Decoder Algorithm

1. **Extract audio** via FFmpeg (`-ar 48000 -ac 1 -f s16le`)
2. **Preamble correlation sync**: Cross-correlate with reference 6400 Hz tone to find symbol timing offset (compensates for 44.1→48kHz resampling drift)
3. **Coherent detection**: Correlate each symbol period with complex exponentials at 4 frequencies
4. **Bit extraction**: Symbol → 2 bits (MSB first)
5. **Frame parsing**: Find preamble → extract length → Hamming decode → LFSR descramble → bytes

---

## Why This Works

### The Problem

Traditional audio steganography fails on YouTube because:
- **LSB encoding**: Destroyed by AAC psychoacoustic modeling
- **High-rate FSK**: Symbol periods too short — temporal smearing destroys transitions
- **Phase-based methods**: AAC introduces non-linear phase distortion
- **Spread spectrum**: Requires SNR that doesn't survive 128k compression

### The Solution

**Ultra-low symbol rate + long coherent integration + strong FEC**:

1. **400 cycles per symbol** at 15 baud means each symbol has massive coherent energy. Even after AAC quantization, the frequency identity is preserved.

2. **6000 Hz carrier** sits in AAC's "comfort zone" — above the low-frequency noise floor where quantization is more linear, below the high-frequency cutoff.

3. **Preamble correlation auto-sync** finds the exact timing offset introduced by YouTube's 44.1→48kHz resampling. Without this, symbol boundaries drift and decode fails.

4. **Hamming(7,4)** corrects the ~14% residual bit errors that slip through after all the above.

---

## File Structure

```
ecOPUSine_APCO25_v6/
├── media/
│   ├── ecOPUSine_c4fm_v6_UPLOAD.mp4              # Upload to YouTube
│   ├── ecOPUSine_c4fm_v6_YOUTUBE_ROUNDTRIP.mp4   # Verified download
│   └── ecOPUSine_c4fm_v6.webm                    # WebM version
├── tools/
│   ├── decoder.py                                 # CLI decoder (auto-sync)
│   ├── generator.py                               # Video generator
│   └── ecOPUSine_c4fm_toolkit.html                # Browser toolkit
├── docs/
│   ├── TECHNICAL_SPEC.md                          # Full technical spec
│   └── RESEARCH_PAPER.md                          # Academic paper draft
├── README.md                                      # This file
└── MANIFEST.json                                  # Release manifest
```

---

## Requirements

- Python 3.8+
- FFmpeg (for audio extraction/encoding)
- numpy, scipy, matplotlib (for generator)

```bash
pip install numpy scipy matplotlib
```

---

## Limitations

- **Capacity**: ~14 bytes per 10-second video (low but reliable)
- **Stealth**: C4FM peaks visible in spectral analysis (not covert, just robust)
- **Platform-specific**: Verified on YouTube; TikTok/Instagram/X untested
- **Parameter dependency**: Decoder must know exact carrier/deviation/symbol rate

---

## Future Work

- [ ] Reed-Solomon FEC for higher error tolerance
- [ ] TikTok/Instagram/X platform testing
- [ ] Adaptive symbol rate based on observed channel
- [ ] Spread-spectrum overlay for stealth mode
- [ ] Real-time streaming decoder

---

## Citation

```bibtex
@techreport{FrankSx2026,
  title={Surviving the Transcode: C4FM Audio-Data Transport for Social Media Platforms},
  author={FrankSx Division},
  year={2026},
  month={may},
  institution={FrankSx},
  note={Public Release}
}
```

---

## License

MIT License — See [LICENSE](LICENSE) for details.

---

<div align="center">

**FrankSx | 2026**

*Radio signals riding through the world's largest video distribution network.*

</div>
