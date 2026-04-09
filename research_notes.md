# Research: Lightweight GMeet AI Companion

## Constraints
- **Disk Space**: 4-5 GB (Extremely tight for Python/CUDA/Torch).
- **GPU**: Available (can use for JS/WebGPU or small local models).
- **Functionality**: GMeet focus, transcription/MOM (no video saved), attention tracking.

## Technical Feasibility

### 1. Facial Expression & Attention Tracking
- **Option A (Python)**: Use `mss` to capture screen, `opencv` to find GMeet grid, `mediapipe` to track faces. 
    - *Cons*: Heavy dependencies (`mediapipe`, `opencv`, `numpy`, maybe `torch`). Hard to identify *who* is *who* in the grid reliably just from pixels (need to read labels).
- **Option B (Chrome Extension)**: Inject JS into GMeet page. 
    - *Pros*: direct access to `<video>` elements, can read participant names from DOM, very light, uses browser's WebGL/WebGPU for acceleration.
    - *Cons*: Requires user to install extension (developer mode).

### 2. Transcription & MOM
- **Whisper (Local)**: Tiny model is ~150MB, but requires `torch` (~3GB+) or `faster-whisper`.
- **Gemini 1.5 Flash API**: Can handle audio files directly. 
    - *Pros*: 0 disk space, very fast, high quality MOM.
    - *Cons*: Requires Internet & API Key.

### 3. "No Video Saved" Requirement
- We should process audio/video in real-time or keep it in memory (RAM). 4-5GB disk is the limit, but RAM is likely 8GB+.

## Recommended Architecture: "The Light-Weight Hybrid"

1. **Chrome Extension (The Tracker)**:
   - Injects into GMeet.
   - Monitors `<video>` tags.
   - Uses `face-api.js` (small, browser-based) for facial expression/attention.
   - Captures audio from the tab using `Web Audio API`.
2. **FastAPI Local Server (The Brain)**:
   - Receives data from Extension.
   - Proxies to **Gemini API** for Transcription and MOM.
   - Calculates the final "Host Score".
3. **Storage**: Final data in `results.json`.

Total disk usage: < 200MB (Python + FastAPI + small JS models).
