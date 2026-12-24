# Whisper, for languages Parakeet doesn't cover

Open this before the first Whisper job on a computer, or when a transcript in another language has holes in it.

- When `whisper-cli` is on PATH and `~/.cache/hyperframes/whisper/models/` holds `ggml-large-v3.bin` (3.1 GB) and
  `ggml-silero-v5.1.2.bin` (Silero voice detection, 0.9 MB), `local_transcribe.py` runs whisper.cpp directly, on the GPU if its
  build has one, with voice detection and one word per segment.
- Otherwise it falls back to `npx hyperframes transcribe --engine whisper`, which has no voice detection: on a 103 s Hindi test
  clip that skipped half the speech (119 words against 242). Say so before relying on such a transcript.
- Only the Windows PC is set up for the direct way (whisper.cpp CUDA build in `%LOCALAPPDATA%\Programs\whisper.cpp`); a 103 s
  Hindi clip takes about 100 s there.
