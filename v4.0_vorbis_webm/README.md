# ecOPUSine v4.0 — Vorbis WebM

## First Working C4FM Audio-Data Transport

### Breakthrough

v4.0 achieved **100% symbol match** through Vorbis encoding at maximum quality (q10). This proved that C4FM modulation could survive lossy audio compression when properly parameterized.

### Technical Specs

| Parameter | Value |
|-----------|-------|
| Symbol Rate | 600 baud |
| Carrier | 3000 Hz |
| Deviation | 1200 Hz |
| Samples/Symbol | 80 |
| Cycles/Symbol | 100 |
| FEC | Hamming(7,4) |
| Audio Codec | Vorbis q10 |
| Video Codec | VP9 |

### Verification

- Raw PCM → 100% match
- Vorbis q10 → 100% match
- Payload: `ecOPUSine::APCO25_WAVEFORM_LIVE_TEST_001`

### Limitations

- Does **not** survive AAC re-encoding (tested on v5)
- Suitable for direct WebM distribution only

---
This version proved the core concept before YouTube optimization.
