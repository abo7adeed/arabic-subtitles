# Arabic Subtitle Generator

![Arabic subtitles burned onto a video frame](test_run/demo-frame-arabic.png)

Takes a video or audio file with Arabic speech, writes a synced `.srt` subtitle, and burns it
onto the picture with FFmpeg. It can also produce an English subtitle with identical timings,
for bilingual delivery. Runs on a normal laptop CPU, no GPU.

Python 3.9+ · FFmpeg · MIT

## How to run

```bash
python -m pip install -r requirements.txt
python main.py "clip.mp4" --translate
```

FFmpeg must be on your PATH (`ffmpeg -version` should work). The first run downloads the
Whisper `small` model, about 500 MB, once. On Windows there is a step-by-step install guide in
[SETUP.ar.md](SETUP.ar.md).

## What it does

| Step | Tool | Output |
| --- | --- | --- |
| Transcribe the Arabic speech | Whisper (`faster-whisper`, `small`, int8, CPU) | text with a timestamp per segment |
| Split long segments into readable lines | Python | lines of at most 42 characters, 9 words, 7 seconds |
| Write the Arabic subtitle | Python | `clip.ar.srt` |
| Translate to English (optional) | `deep-translator` | `clip.en.srt`, same timings as the Arabic |
| Burn the subtitle into the picture | FFmpeg | `clip_subtitled.mp4` |

**Measured, not estimated.** A 17 second Arabic clip goes through the whole pipeline, including
both subtitle files and the burned video, in about 15 seconds on a CPU. A separate 17 second
recording of real human Arabic speech was transcribed word for word with correct sentence
timings on the `small` model. Details in [test_run/RESULTS.md](test_run/RESULTS.md).

## Options

| Option | Meaning |
| --- | --- |
| `input` | Video or audio file (required) |
| `--translate` | Also produce an English `.srt` |
| `--model` | Whisper model: `tiny`, `base`, `small` (default), `medium` |
| `--output-dir` | Where to write the outputs (default: next to the input) |
| `--font`, `--font-size` | Style of the burned subtitle (default `Arial`, 22) |
| `--no-burn` | Skip burning, keep only the subtitle files |

Outputs land next to the input file: `clip.ar.srt`, `clip.en.srt`, `clip_subtitled.mp4`.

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
test_run/           A real run: input clip, both subtitles, burned video, results
LICENSE             MIT
```

Code comments and the two guides are in Arabic; the code itself is plain Python.

## Design notes

- **faster-whisper over openai-whisper**: same models, roughly 4x faster on CPU and lighter on memory, which is what makes it usable on a laptop without a GPU.
- **Translate the text, not the audio**: Whisper's `translate` task re-transcribes with different timings, so audio and subtitle drift apart. Translating the transcribed segments keeps the original timings, so the English file stays in sync to the same second.
- **Split segments by hand**: Whisper works at segment level, 10 to 20 seconds at a time. Subtitle lines have to be short to be readable, so the split is part of the job.
- **`utf-8-sig`**: the byte order mark keeps older Windows players from showing Arabic as garbage.
- **FFmpeg runs from the subtitle's folder**: the `subtitles` filter mangles paths, and a `C:\` drive colon breaks it. Passing only the file name avoids the problem instead of escaping around it.

## Limitations

- **No speaker separation.** If two people talk, the text comes out as one stream with no names attached. Speaker diarization would be the next step.
- **Arabic is fixed in the code.** There is no automatic language detection; the model is told the audio is Arabic.
- **Translation needs the internet and has a quota.** It uses a free public service (Google, falling back to MyMemory) with a daily limit, and it is not suitable for confidential footage.
- **Modern Standard Arabic is much more accurate than dialect.** Egyptian dialect works but with more errors, and names and foreign words are the most common mistakes.
- **Timings are per line, not per word.** Inside a split segment the time is distributed by character count, so a long line can drift by a fraction of a second.
- **The guides are in Arabic and were tested on Linux, not on Windows.** The code avoids the known Windows pitfalls, and the setup guide lists the usual failures with fixes, but the Windows path has not been run end to end.

## License

MIT. See [LICENSE](LICENSE).
