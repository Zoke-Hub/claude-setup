---
name: first-cut
description: Make the first cut of a raw talking recording in any language, on this computer - pauses, breaths, ums, stutters and failed takes out, every cut placed on the sound, with a list to decide in, a preview and a Premiere file. Use whenever someone has a raw talking-head, voiceover, class, podcast or interview recording and wants the dead air, retakes, mistakes or filler words taken out, asks for a rough cut, first cut, auto-cut, jump cut or "clean this up", or wants to know which takes were said again. Not for an A-roll that is already locked, and not for placing pictures, music or text.
---

# First cut

A raw recording goes in; what comes out is the talking, tight, with the best take of each line. The sound does the finding, so it works in any language, with no transcript. Reading the words does the deciding.

**Two jobs, never mixed:**
- **Where to cut** is always the sound's: where the voice really stops and starts. Never cut on a transcript's times.
- **What to cut** is a judgement: which take is best, whether a repeat is a mistake or on purpose. A script only points at the places. You (or the person) decide.

## The steps

Scripts are in `scripts/` (Windows: `py -3.12`; Mac: `python3.12`). They need ffmpeg, numpy and scipy, and use the processor only. Where numpy or scipy is missing, start `first_cut.py` with `uv run` in place of the Python command: it fetches both for this script alone.

1. **Find.** `first_cut.py find REC.mp4 --out DIR` writes `r01_cuts.txt`. A half-hour recording takes about a minute. Ask for the pace if it isn't clear (below).
2. **Transcribe**, if the language can be done here: the `local-transcribe` skill, then run `find` again with `--transcript`. Each line in the list then shows the words around it, and stutters are found too. Languages may be mixed; if you don't know which one is spoken, ask. A language that can't be transcribed still gets its pauses, ums and repeats.
3. **Decide the LOOK lines.** Go through every one:
   - **again**: a line that sounds like one just before it. If the first try was dropped or fumbled, make it `CUT`: everything from the first try to the next goes. If it was said twice on purpose (a list, a rhyme, a point driven home), make it `KEEP`.
   - **stutter**: usually `CUT`. Keep it when the repeat is meant ("very, very").
   - **um**: `CUT` when it stands alone; keep one that runs into its word, since cutting it chops the word.
   - **noise**: something loud that isn't a voice (a laugh, a clap, a prop). Look at the frame or ask.
   - **Keep the last good take**, unless an earlier one is clearly better. Never join half of one take to half of another unless the words and the tone really meet.
4. **Read what is left, start to end.** Does every sentence finish? Is anything said twice, or missing? Take out asides too ("sorry, let me say that again", "is it recording?"): add them as `CUT 80.2 83.1 aside`.
5. **Build.** `first_cut.py build DIR/r01_cuts.txt` writes a preview and a Premiere file (File, then Import). The recording itself is never changed, and nothing is overwritten.
6. **Show the preview** with a short count: how long it was, how long it is, and the places you weren't sure of, with their times.

Without a transcript you can't read the words, so leave the LOOK lines in, and give the person their times to listen to.

## The pace

| `--pace` | A pause is shortened when longer than | What is left at a cut | For |
|---|---|---|---|
| `tight` (default) | 0.35 s | 0.15 s | reels, voiceover, fast explainers |
| `natural` | 0.6 s | 0.28 s | classes, interviews, long talk |
| `gentle` | 1 s | 0.5 s | emotional or slow material |

- **More air after a word than before one:** endings are soft and die away; starts are sudden.
- **Tight comes from taking out pauses and weak lines,** never from shaving words.
- **Not every pause is dead.** Leave the one before a punchline, after a question, or while something is being shown. Make those `KEEP`.
- **A cut in the middle of a shot jumps.** Hide it with a picture, a punch-in or a sound that runs over it.

## How it hears

- **Voice:** pitch and loudness together, against the 30 seconds around each moment. Loudness alone takes a soft ending for silence.
- **Said again:** the start of each new line is laid over everything said in the minute before it, at any speed. A person who fumbles goes back a few words, often to the middle of the sentence, so it looks there too.
- **Um:** a small model trained on real recordings listens for the steady, half-open sound people hold while they think.
- **What it can't do:** tell a mistake from a repeat on purpose, hear that a line was said flat, or tell two people talking at once apart. For two microphones, run it on the track of the person speaking (`--track`).

## Teaching it

It gets better with recordings that were really edited.

- **Against an edit made by hand:** `score.py r01_cuts.txt EDIT.prproj` says which of the editor's cuts were found, how close, and what was cut that they kept. Use the stretch the editor worked through properly (`--from`, `--to`). Change a setting only when the score gets better on a recording it wasn't set on.
- **Ums:** `train_ums.py REC TRANSCRIPT [REC TRANSCRIPT ...]` learns from recordings whose transcript writes the ums. It tries itself on each recording it wasn't trained on, and saves a new model only with `--save`.
- Only what was learned stays in this skill. Recordings, transcripts and scores stay in their own project.
