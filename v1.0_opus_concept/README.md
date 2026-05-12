# ecOPUSine v1.0 — OPUS WebM Concept

## Novel Approach: Opus-Audio Data Transport in WebM Containers

### What is this?

The original ecOPUSine concept explored embedding structured data within the Opus audio codec inside WebM video containers. While this approach does **not** survive YouTube's re-encoding pipeline (AAC replaces Opus), it constitutes a novel method for WebM-native data storage.

### Technical Approach

- **Container**: WebM (Matroska subset)
- **Audio Codec**: Opus (SILK/CELT hybrid)
- **Modulation**: C4FM (4-FSK) at 2400 baud
- **Carrier**: 1500 Hz
- **Deviation**: 1200 Hz
- **FEC**: Hamming(7,4)
- **Visual**: Static Voronoi frame with symbol indicator

### Why It Matters

Even though YouTube transcoding destroys the Opus track, this approach is valid for:
- Direct WebM distribution (no platform re-encoding)
- WebRTC data channels using Opus
- Browser-based Opus manipulation via WebCodecs API
- Proof-of-concept for codec-aware steganography

### Files

- `ecOPUSine_hero_script_test.webm` — Original concept video
- `ecOPUSine_c4fm_v1_0.html` — Browser-based toolkit

---
This version established the foundational concept that led to v6.0.
