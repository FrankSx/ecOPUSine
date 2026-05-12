# ecOPUSine v5.0 — YouTube Attempt (Intermediate)

## First YouTube Test: Partial Success

### Results

| Test | Symbol Accuracy | Payload |
|------|----------------|---------|
| Raw PCM | 100% | `ecOPUSine::APCO25_V5_` |
| Vorbis q10 | 99.3% | `ecOPUSine::APCO25_V5_` |
| **YouTube AAC 128k** | **76.7%** | **Garbled** |

### Analysis

v5.0 used 30 baud (1600 samples/symbol, 100 cycles/symbol). This was insufficient to survive YouTube's aggressive AAC re-encoding. The 23.3% symbol error rate overwhelmed the decoder.

### Key Learning

The failure of v5.0 directly informed v6.0's parameter selection:
- **Symbol rate**: 30 baud → 15 baud (doubled symbol period)
- **Carrier**: 3000 Hz → 6000 Hz (above AAC noise floor)
- **Deviation**: 600 Hz → 1200 Hz (wider separation)
- **Added**: Preamble correlation auto-sync

---
This "failed" version was critical to achieving v6.0 success.
