# ecOPUSine::APCO25_WAVEFORM v6.0
## Technical Specification

### Abstract
A dual-channel (audio + visual) C4FM modulation system for encoding data payloads
into video files that survive social media platform re-encoding (verified on YouTube).

### 1. Modulation

**Type**: P25 C4FM (Continuous 4-Level Frequency Modulation)  
**Symbol Rate**: 15 baud  
**Carrier Frequency**: 6000 Hz  
**Frequency Deviation**: 1200 Hz  
**Symbol-to-Frequency Mapping**:

| Symbol | Frequency | Gray Level |
|--------|-----------|------------|
| 0 | 4800 Hz | 0.03 (darkest) |
| 1 | 5600 Hz | 0.08 (dim) |
| 2 | 6400 Hz | 0.15 (bright) |
| 3 | 7200 Hz | 0.25 (brightest) |

**Samples per Symbol**: 3200 (at 48kHz)  
**Cycles per Symbol**: 400 @ carrier

### 2. Frame Structure

```
[Preamble: 32 bits] [Length: 16 bits] [Hamming Payload: variable]
```

**Preamble**: `[1,0] * 16` -> 16 symbols of value 2 (6400Hz)  
**Length**: 16-bit big-endian payload length in bytes  
**Payload**: Hamming(7,4) encoded, LFSR scrambled

### 3. Error Correction

**Hamming(7,4)**: 4 data bits -> 7 coded bits  
- Corrects 1 bit error per 7-bit block
- Syndrome decoding for error location

**Scrambling**: LFSR with polynomial `x^12 + x^11 + x^4 + 1`
- Initial state: `0x1FF`
- Prevents long runs of identical symbols

### 4. Visual Encoding

Each symbol spans 2 video frames at 30fps (66.7ms/symbol).

**Voronoi Tessellation**:
- 80 random seed points + 8 boundary points
- Center cell (< 0.15 distance from center) encodes symbol via grayscale brightness
- Outer cells provide ambient noise texture
- Grid overlay for structural reference

**Constellation Indicator**: 4 dots at bottom center, active symbol highlighted

### 5. Decoder Algorithm

**Step 1**: Extract audio via FFmpeg (`-ar 48000 -ac 1 -f s16le`)

**Step 2**: Preamble Correlation Sync
```
Generate reference preamble waveform (16 symbols @ 6400Hz)
Cross-correlate with first 50 symbols of signal
Peak location = symbol timing offset
```

**Step 3**: Coherent Symbol Detection
```
For each symbol period:
    Extract segment (skip 5% edges to avoid transients)
    Correlate with complex exponentials at 4 symbol frequencies
    Symbol = argmax(correlation magnitude)
```

**Step 4**: Bit Extraction
```
Symbol -> 2 bits (MSB first)
```

**Step 5**: Frame Parsing
```
Find 32-bit preamble [1,0]*16
Extract 16-bit length field
Extract Hamming(7,4) payload bits
Decode Hamming -> descramble LFSR -> bytes
```

### 6. YouTube Survival Parameters

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Symbol rate | 15 baud | 3200 samples/symbol survives AAC temporal smearing |
| Carrier | 6000 Hz | Above AAC low-frequency quantization noise floor |
| Deviation | 1200 Hz | Wide enough for reliable frequency discrimination post-codec |
| Cycles/symbol | 400 | Sufficient coherent energy for correlation detection |
| FEC | Hamming(7,4) | Corrects residual bit errors from re-encoding |

### 7. Verified Results

| Test | Symbol Accuracy | Payload Recovery |
|------|----------------|------------------|
| Raw PCM | 100% | Perfect |
| Local AAC 256k | 100% | Perfect |
| YouTube Upload+Download | 86.0% | Perfect (Hamming corrected) |
| Vorbis q10 | 99.3% | Perfect |

**Timing Offset**: 1749 samples (0.0364s) introduced by 44.1->48kHz resampling  
**Offset Detection**: Automatic via preamble correlation

### 8. Limitations

- Max payload: ~14 bytes per 10-second video
- Requires 48kHz extraction (resampling from 44.1kHz introduces timing drift)
- Visual encoding is secondary; audio is primary channel
- Not resistant to active detection (spectral analysis reveals C4FM peaks)

### 9. References

- APCO Project 25 (P25) Phase 1 C4FM specification
- Hamming, R.W. "Error Detecting and Error Correcting Codes" (1950)
- YouTube audio encoding: AAC 128k @ 44.1kHz (observed)

---
ecOPUSine Research Division | 2026
