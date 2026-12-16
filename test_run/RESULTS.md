# Test run

Everything in this folder comes from an actual run of the tool, not from hand-written
examples.

## Files

| File | What it is |
| --- | --- |
| `sample_ar.mp4` | Input: 16 second clip, plain background, Arabic speech |
| `sample_ar.ar.srt` | Arabic subtitle produced by the tool |
| `sample_ar.en.srt` | English subtitle produced by the tool |
| `sample_ar_subtitled.mp4` | Final video with the subtitle burned in |

## Command

```bash
python main.py test_run/sample_ar.mp4 --translate --output-dir test_run
```

## Result

One Whisper segment covering the whole 16 seconds was split into 4 lines. Both subtitle
files were written, and the burned video came out at the same duration as the input
(16.18 s), 1280x720, with the Arabic subtitle rendered right-to-left with joined letters,
white with a black outline, at the bottom of the frame.

The spoken text was:

> مرحبا بكم في استوديو الرسوم المتحركة. في هذا الفيديو نشرح كيف نجهز الحلقة الأولى من مسلسل جديد. الفريق يرسم الشخصيات ثم نحركها ونضيف الأصوات.

The transcript matches it except for two words: `تستمرحبا` instead of `مرحبا`, and
`ومضيف` instead of `ونضيف`. The audio in this clip is machine generated (text to speech),
and its pronunciation of those two words is what the model misheard. The run below, on
real human speech, is the cleaner measurement.

## Second run, real human speech

Same tool, a 16.9 second recording of real human Arabic speech from a public source:

- `small` model (default): transcribed word for word, timings on the sentence boundaries, about 8 seconds of processing.
- `base` model: about 4 seconds, but it got the first word of the recording wrong. That is why `small` is the default and not `base`.

## Note on the translator

This run used the **MyMemory** engine, because Google was rate limiting requests from the
network it ran on. The tool tries Google first and falls back automatically, and it prints
which engine it used.

## Note on the clip

The background of `sample_ar.mp4` is plain on purpose, so the subtitle is the only thing
on screen and it is easy to check that it lines up with the speech.
