# Arabic Subtitle Generator

A small command-line tool that turns Arabic speech in a video into a synced subtitle
file, and burns that subtitle onto the picture with FFmpeg. It can also produce an
English subtitle file with identical timings, for bilingual delivery.

Built to run on a normal laptop CPU, with no GPU.

Arabic version of this README: [README.ar.md](README.ar.md).

## What it does

1. **Transcribe** the Arabic speech with Whisper (via `faster-whisper`, `small` model, int8, CPU).
2. **Split** long Whisper segments into short readable lines (42 characters / 9 words / 7 seconds).
3. **Write** `clip.ar.srt`.
4. **Translate** (optional) the transcribed text to English, keeping the original timings, and write `clip.en.srt`.
5. **Burn** the subtitle into the picture with FFmpeg and write `clip_subtitled.mp4`.

## Install

```bash
python -m pip install -r requirements.txt
```

FFmpeg must be on your PATH (`ffmpeg -version` should work). On Windows, the full
step-by-step guide is in [SETUP.ar.md](SETUP.ar.md).

## Usage

```bash
python main.py "clip.mp4"                 # Arabic SRT + burned video
python main.py "clip.mp4" --translate     # also an English SRT
python main.py "clip.mp4" --model base    # faster, slightly less accurate
python main.py "clip.mp4" --no-burn       # SRT files only
```

| Option | Meaning |
| --- | --- |
| `input` | Video or audio file (required) |
| `--translate` | Also produce an English `.srt` |
| `--model` | Whisper model: `tiny`, `base`, `small` (default), `medium` |
| `--output-dir` | Where to write the outputs (default: next to the input) |
| `--font`, `--font-size` | Style of the burned subtitle (default `Arial`, 22) |
| `--no-burn` | Skip burning, keep only the subtitle files |

Outputs are written next to the input file: `clip.ar.srt`, `clip.en.srt`,
`clip_subtitled.mp4`.

## Files

```
main.py             CLI and the step order
transcribe.py       Whisper: audio to Arabic text with timings
subtitles.py        SRT writing, line splitting, FFmpeg burn-in
translate.py        Arabic to English, Google with MyMemory fallback
requirements.txt    Pinned dependencies
SETUP.ar.md         Windows install and usage, step by step (Arabic)
HOW-IT-WORKS.ar.md  Code walkthrough and design decisions (Arabic)
README.ar.md        This README in Arabic
test_run/           A real test run: input clip, both SRTs, burned video, RESULTS.md
```

Code comments and the guides are in Arabic; the code itself is plain Python.

## Design notes

- **faster-whisper over openai-whisper**: same models, roughly 4x faster on CPU and lighter on memory, which is what makes it usable on a laptop without a GPU.
- **Translate the text, not the audio**: Whisper's `translate` task re-transcribes with different timings, so audio and subtitle drift apart. Translating the transcribed segments keeps the original timings, so the English file stays in sync to the same second.
- **Split segments by hand**: Whisper works at segment level (10 to 20 seconds). Subtitle lines have to be short to be readable, so the split is part of the job.
- **`utf-8-sig`**: the BOM keeps older Windows players from showing Arabic as garbage.
- **FFmpeg runs from the subtitle's folder**: the `subtitles` filter mangles paths, and a `C:\` drive colon breaks it. Passing only the file name avoids the problem instead of escaping around it.

## Limitations

- Modern Standard Arabic is much more accurate than Egyptian dialect; names and foreign words are the most common errors.
- Timings are per line, distributed by character count inside a split segment, so a long line can drift by a fraction of a second.
- Translation needs internet and a free public service, with a daily quota. Not suitable for confidential footage.
- No speaker separation and no automatic language detection (Arabic is set in the code).

## Tested

Run end to end on a 16 second Arabic clip: Arabic SRT, English SRT, and a burned video
of identical duration. A separate 17 second recording of real human Arabic speech was
transcribed word for word with correct sentence timings on the `small` model. Details in
[test_run/RESULTS.md](test_run/RESULTS.md).
