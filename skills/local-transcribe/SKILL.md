---
name: local-transcribe
description: Transcribe video or audio on this computer with the best local engine (Parakeet TDT 0.6B v3 for English and other European languages, Whisper large-v3 for any other language) and write word-level transcripts in video-use's format; then read them, find where a line is said with its start and end on the real sound, or check a script against what was said. Use for video-use's transcription step, instead of its transcribe.py / transcribe_batch.py (those call ElevenLabs, which is banned), and whenever someone wants a transcript, word timings, line edges or subtitles from footage. Never uses a cloud transcriber.
---

# local-transcribe

Everything runs on this machine; nothing is uploaded. Run the scripts in `~/.claude/skills/local-transcribe/scripts/` with
`python3.12` (`py -3.12` on Windows).

| The job | Run |
|---|---|
| Transcribe a clip, several, or a folder, and read what is said | `local_transcribe.py <video-or-folder> [more ...] --read` |
| Only a stretch of a long recording (times stay the recording's own) | `local_transcribe.py <file> --from 213 --to 245 --read` |
| Read a transcript again: all, a stretch, each word's time | `read_transcript.py <clip> [--from 12 --to 40] [--words] [--text] [--with "price\|paid"]` |
| Word times for an animation: from its cut, in frames | `read_transcript.py <clip> --from 28 --to 36 --words --shift -28 --frames 25` |
| Cut a voiceover piece and its word times (from zero) out of a long recording | `cut_piece.py <recording> 172.58 176.60 <folder/name>`, or the line in quotes instead of the times |
| Where a line is said, every take, and where to cut it | `find_line.py <clip-or-edit-folder> "the line" "first words ... last words" [--fps 25] [--csv cuts.csv]` |
| Cut points for a stretch you already know | `find_line.py <clip> --range 12.4-17.9` |
| Script against what was said: changed, missing, extra, takes | `compare_script.py <script.txt/.md/.docx, or another transcript> <clip-or-edit-folder> [--out check.csv or check.md]` |

One transcript of the whole recording serves every piece cut from it: don't transcribe pieces again. After transcribing, name the clip itself, its transcript, or the edit folder (every transcript in it). Give all lines, ranges
and clips in one call. `--help` has the rest. These results are never overwritten: a second one becomes `name_2`.

## The transcript

`<edit_dir>/transcripts/<video_stem>.json`; `<edit_dir>` is `<video_parent>/edit` unless `--edit-dir` says otherwise. Path, name
and layout are the ones video-use's own helper wrote, so its cache, `pack_transcripts.py`, `timeline_view.py` and `render.py`
(including `--build-subtitles`) work unchanged. An existing transcript is reused; `--force` redoes it. `--audio-track N` as in
video-use (OBS mic on track 1); `--num-speakers` is accepted and ignored.

## Always

- **Language first.** `--engine auto` uses Parakeet for English and the 24 other European languages it covers (a 17 s clip takes
  about 6 s on the CPU). Anything else (Hindi, Malayalam, Tamil, ...) needs `--language hi` and so on, which picks Whisper
  large-v3. If the language isn't English and you don't know it, ask before transcribing: Parakeet produces nonsense on languages
  it doesn't cover. Before the first Whisper job on a computer, read `references/whisper.md`.
- **Cut on the sound, not on word times.** Word ends are trimmed where the audio falls silent (below -35 dB for 0.3 s), so pauses
  and retakes show as gaps, but they are good to a frame or two at best and can run into the breath or the next word.
  `find_line.py` finds the voice itself and leaves up to 0.1 s after it. Where it says "no pause", the voice runs straight on: check
  that cut by ear or on `timeline_view.py`, or cut elsewhere.
- **Names come out wrong** (an old place name heard as a similar-sounding word); the timings are still right. Check names against
  the script before choosing takes or making subtitles.
- **No speaker labels and no sound tags** (laughter, music). For interviews with several voices, split by speaker yourself
  from the content.

## In video-use

Wherever video-use says `transcribe.py <video>` or `transcribe_batch.py <videos_dir>`, run `local_transcribe.py` on the same
file or folder, then carry on as video-use describes (`pack_transcripts.py --edit-dir <dir>` → `takes_packed.md` → EDL →
render). Its cold-start check for `ELEVENLABS_API_KEY` doesn't apply: never ask the user for an ElevenLabs key. A PreToolUse hook
blocks the ElevenLabs helpers anyway.

## Other tools

- hyperframes and media-use captions: `npx hyperframes transcribe` already picks Parakeet (`--engine auto`) once the model is
  installed. media-use's `transcribe.mjs` prefers parakeet-mlx on Apple Silicon and falls back to the same CLI elsewhere.
- watch: keeps its own local WhisperX setup.
- Setup on a new machine: Node + ffmpeg, then `npx hyperframes models install parakeet` (about 640 MB, once).
