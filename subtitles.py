# -*- coding: utf-8 -*-
"""
subtitles.py — التعامل مع ملفات الترجمة (SRT) وحرقها على الفيديو
================================================================

فيه تلات حاجات:
1) write_srt   → بيكتب قائمة المقاطع في ملف .srt
2) split_long_lines → بيقسّم المقاطع الطويلة لسطور قصيرة مقروءة
3) burn_subtitles → بيحرق الترجمة جوه صورة الفيديو باستخدام FFmpeg

ملف الـ SRT شكله كده:

    1
    00:00:00,000 --> 00:00:02,500
    أهلاً بيكم في الاستوديو

    2
    00:00:02,500 --> 00:00:05,000
    النهاردة هنتكلم عن الرسوم المتحركة

الرقم = ترتيب المقطع، وبعده وقت البداية والنهاية (ساعات:دقايق:ثواني,ملي ثانية)
وبعده النص. سطر فاضي بين كل مقطع والتاني.
"""

import subprocess
from pathlib import Path

# أقصى طول للسطر الواحد. أطول من كده العين بتتعب في القراءة،
# والقاعدة الشائعة في الترجمة إن السطر ما يعديش 42 حرف.
MAX_CHARS_PER_LINE = 42
MAX_WORDS_PER_LINE = 9
MAX_SECONDS_PER_LINE = 7.0


def format_timestamp(seconds):
    """بيحوّل رقم ثواني (مثلاً 75.4) لصيغة SRT: 00:01:15,400"""
    if seconds < 0:
        seconds = 0
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    # لو التقريب طلّع 1000 ملي ثانية، ننقلها لثانية كاملة
    if millis == 1000:
        millis = 0
        secs += 1
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def split_long_lines(segments):
    """
    بيقسّم أي مقطع طويل (أكتر من 42 حرف أو 9 كلمات أو 7 ثواني)
    لعدة مقاطع صغيرة، وبيوزّع الوقت بينهم بنسبة عدد الحروف.

    ليه بنعمل كده؟ لأن Whisper بيرجّع مقاطع ممكن توصل 15-20 ثانية،
    وساعتها السطر بيملأ الشاشة والنص بيختفي قبل ما القارئ يخلصه.
    """
    result = []

    for seg in segments:
        text = seg["text"].strip()
        start, end = seg["start"], seg["end"]
        duration = max(end - start, 0.1)
        words = text.split()

        if len(text) <= MAX_CHARS_PER_LINE and len(words) <= MAX_WORDS_PER_LINE and duration <= MAX_SECONDS_PER_LINE:
            result.append({"start": start, "end": end, "text": text})
            continue

        # بنجمّع الكلمات في سطور لحد ما نوصل للحد الأقصى
        lines, current = [], []
        current_len = 0
        for word in words:
            extra = len(word) + (1 if current else 0)  # +1 للمسافة
            if current and (current_len + extra > MAX_CHARS_PER_LINE or len(current) >= MAX_WORDS_PER_LINE):
                # لو السطر هيقف على كلمة قصيرة زي "في" أو "من"، بننزّلها للسطر اللي بعده
                # عشان القراءة تبقى أسهل.
                carry = []
                if len(current) >= 3 and len(current[-1]) <= 3:
                    carry = [current.pop()]
                lines.append(" ".join(current))
                current = carry + [word]
                current_len = sum(len(w) for w in current) + len(current) - 1
            else:
                current.append(word)
                current_len += extra

            # لو الكلمة دي خلصت جملة والسطر بقى طويل كفاية، نقفل السطر هنا.
            # ده بيخلي الترجمة تتقطع عند نهاية الجملة بدل ما تتقطع في نص الكلام.
            if current and word[-1] in ".؟!:" and current_len >= MAX_CHARS_PER_LINE * 0.55:
                lines.append(" ".join(current))
                current, current_len = [], 0
        if current:
            lines.append(" ".join(current))

        # توزيع الوقت بنسبة طول كل سطر من إجمالي النص
        total_chars = sum(len(l) for l in lines) or 1
        cursor = start
        for line in lines:
            share = duration * (len(line) / total_chars)
            seg_end = min(cursor + max(share, 0.6), end)   # أقل مدة 0.6 ثانية عشان السطر يبان
            result.append({"start": cursor, "end": seg_end, "text": line})
            cursor = seg_end

    return result


def write_srt(segments, path):
    """
    بيكتب المقاطع في ملف SRT بترميز UTF-8.

    بنستخدم utf-8-sig (يعني UTF-8 مع BOM) لأن بعض مشغّلات الفيديو
    القديمة على ويندوز مش بتفهم العربي من غير الـ BOM وبتطلع رموز غريبة.
    """
    path = Path(path)
    with open(path, "w", encoding="utf-8-sig", newline="\n") as f:
        for i, seg in enumerate(segments, start=1):
            f.write(f"{i}\n")
            f.write(f"{format_timestamp(seg['start'])} --> {format_timestamp(seg['end'])}\n")
            f.write(f"{seg['text']}\n\n")
    return path


def is_video_file(path):
    """بنتأكد إن الملف فيديو (فيه صورة) مش صوت بس، عشان نعرف نحرق ولا لأ."""
    return Path(path).suffix.lower() in {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".flv"}


def burn_subtitles(video_path, srt_path, output_path, font="Arial", font_size=22):
    """
    بيحرق الترجمة على الفيديو بـ FFmpeg.

    أهم حاجة هنا: فلتر subtitles في FFmpeg بيتعامل مع المسارات بطريقة غريبة،
    وأي ":" في المسار (زي C:\\ ) بيكسر الأمر. عشان كده بنشغّل FFmpeg
    من داخل مجلد الترجمة وبنمرّر اسم الملف بس من غير مسار.
    """
    video_path = Path(video_path).resolve()
    srt_path = Path(srt_path).resolve()
    output_path = Path(output_path).resolve()

    # إعدادات شكل الترجمة: خط، حجم، لون، حدود، ومسافة من تحت
    style = (
        f"FontName={font},FontSize={font_size},"
        "PrimaryColour=&H00FFFFFF,"   # أبيض
        "OutlineColour=&H00000000,"   # حدود سودا
        "BorderStyle=1,Outline=2,Shadow=1,"
        "Alignment=2,"                # في النص تحت
        "MarginV=30"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", str(video_path),
        "-vf", f"subtitles={srt_path.name}:force_style='{style}'",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
        "-c:a", "copy",
        str(output_path),
    ]

    # cwd = مجلد الترجمة، عشان اسم الملف لوحده يكفي (بيتجنب مشكلة الـ ":")
    process = subprocess.run(
        cmd,
        cwd=str(srt_path.parent),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    if process.returncode != 0:
        error = process.stderr.decode("utf-8", errors="replace")
        # آخر كام سطر من رسالة الخطأ هما اللي بيفيدوا عادةً
        raise RuntimeError("FFmpeg فشل:\n" + "\n".join(error.strip().splitlines()[-5:]))

    return output_path
