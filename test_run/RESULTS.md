# Test run

Everything in this folder comes from an actual run of the tool, not from hand-written
examples.

## Files

| File | What it is |
| --- | --- |
| `sample_ar.mp4` | Input: 17 second clip, plain background, Arabic speech |
| `sample_ar.ar.srt` | Arabic subtitle produced by the tool |
| `sample_ar.en.srt` | English subtitle produced by the tool |
| `sample_ar_subtitled.mp4` | Final video with the subtitle burned in |
| `demo-frame-arabic.png` | A frame from the burned video, used as the image at the top of the README |

## Command

```bash
python main.py test_run/sample_ar.mp4 --translate --output-dir test_run
```

## Result

Four spoken sentences came out as four subtitle lines, correctly, with the timings on the
sentence boundaries. Both subtitle files were written, and the burned video came out at the
same duration as the input (17.2 s), 1280x720, with the Arabic rendered right to left with
joined letters, white with a black outline, at the bottom of the frame. The whole run,
transcription, splitting, both subtitle files and the burn, took about 15 seconds.

The four lines:

```
هذه الحلقة من مسلسل الرسوم المتحركة
نعمل اليوم على الحلقة الأولى
نبدأ برسم الشخصيات على الورق
الترجمة العربية مهمة لكل حلقة
```

The small model transcribed all four word for word, with no corrections.

## About the audio

The voice in this clip is synthetic, a neural Arabic text to speech voice, and the four
sentences were recorded separately and joined with short pauses. That is stated plainly
because it matters for judging the numbers: a synthetic voice is cleaner than a real
recording, and a studio's footage will be harder.

An earlier version of this sample used a different synthetic voice, and on that one the
model misheard two words (`تستمرحبا` for `مرحبا`, and `ومضيف` for `ونضيف`). That clip was
replaced rather than kept, because the demo image on the front page is the first thing a
visitor reads.

## Second run, real human speech

Same tool, a 16.9 second recording of real human Arabic speech from a public source:

- `small` model (default): transcribed word for word, timings on the sentence boundaries, about 8 seconds of processing.
- `base` model: about 4 seconds, but it got the first word of the recording wrong. That is why `small` is the default and not `base`.

## Note on the translator

This run used the **MyMemory** engine, because Google was rate limiting requests from the
network it ran on. The tool tries Google first and falls back automatically, and it prints
which engine it used.

## Note on the clip

The background of `sample_ar.mp4` is plain on purpose, so the subtitle is the only thing on
screen and it is easy to check that it lines up with the speech.
