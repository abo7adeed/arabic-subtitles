# -*- coding: utf-8 -*-
"""
main.py — نقطة التشغيل الرئيسية للمشروع
=======================================

الفكرة ببساطة:
1) بناخد ملف فيديو أو صوت.
2) بنحوّل الكلام العربي اللي فيه لنص مكتوب باستخدام Whisper.
3) بنكتب النص في ملف ترجمة بامتداد .srt (الملف ده هو اللي أي مشغّل فيديو بيقراه).
4) لو المستخدم طلب، بنترجم النص للإنجليزي ونكتب ملف .srt تاني.
5) لو الملف Input فيديو، بنحرق الترجمة جوه الصورة نفسها بـ FFmpeg.

التشغيل:
    python main.py "C:\\videos\\clip.mp4"
    python main.py "C:\\videos\\clip.mp4" --translate
    python main.py "clip.mp4" --model base --output-dir out

كل الملفات بتتكتب جنب ملف الإدخال افتراضياً.
"""

import argparse
import sys
from pathlib import Path

# لازم نعمل الاستيراد ده بعد sys عشان نستخدمه تحت
from transcribe import transcribe_audio          # التفريغ الصوتي (Speech to Text)
from subtitles import write_srt, split_long_lines, burn_subtitles, is_video_file
from translate import translate_segments          # الترجمة (اختياري)


def parse_args():
    """بنقرأ أوامر المستخدم من الـ command line."""
    parser = argparse.ArgumentParser(
        description="تحويل الكلام العربي في فيديو/صوت إلى ملف ترجمة SRT (وبالإنجليزي كمان لو حبيت)."
    )
    parser.add_argument("input", help="مسار ملف الفيديو أو الصوت")
    parser.add_argument(
        "--translate",
        action="store_true",
        help="يترجم النص العربي للإنجليزي ويكتب ملف SRT إنجليزي كمان",
    )
    parser.add_argument(
        "--model",
        default="small",
        choices=["tiny", "base", "small", "medium"],
        help="حجم موديل Whisper (الافتراضي small — توازن كويس بين الدقة والسرعة على CPU)",
    )
    parser.add_argument(
        "--output-dir",
        default=None,
        help="مجلد المخرجات (الافتراضي: نفس مجلد ملف الإدخال)",
    )
    parser.add_argument(
        "--font",
        default="Arial",
        help="اسم الخط المستخدم في حرق الترجمة (لازم يكون متسطّب على الجهاز)",
    )
    parser.add_argument(
        "--font-size",
        type=int,
        default=22,
        help="حجم خط الترجمة وقت الحرق (الافتراضي 22)",
    )
    parser.add_argument(
        "--no-burn",
        action="store_true",
        help="ماتحرقش الترجمة على الفيديو، اكتفي بملفات SRT",
    )
    return parser.parse_args()


def main():
    # على ويندوز، الـ console أحياناً مش بيعرف يطبع عربي ويرمي UnicodeEncodeError.
    # السطرين دول بيجبروه يطبع UTF-8.
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    args = parse_args()
    input_path = Path(args.input).expanduser().resolve()

    # --- 1) التأكد إن الملف موجود ---
    if not input_path.exists():
        print(f"[خطأ] الملف مش موجود: {input_path}")
        sys.exit(1)

    # مجلد المخرجات: نفس مجلد الإدخال، إلا لو المستخدم حدد حاجة تانية
    output_dir = Path(args.output_dir).expanduser().resolve() if args.output_dir else input_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    stem = input_path.stem  # اسم الملف بدون الامتداد

    print("=" * 60)
    print(f"الملف: {input_path.name}")
    print(f"الموديل: {args.model}")
    print(f"المخرجات في: {output_dir}")
    print("=" * 60)

    # --- 2) التفريغ الصوتي ---
    # أول مرة بس، الموديل بيتحمّل من الإنترنت (~460 ميجا لموديل small)
    print("\n[1/3] بفرّغ الصوت... (أول مرة ممكن ياخد وقت عشان تحميل الموديل)")
    segments, info = transcribe_audio(input_path, model_size=args.model)
    print(f"      اللغة اللي اتكشفت: {info.language} (نسبة الثقة {info.language_probability:.0%})")
    print(f"      عدد المقاطع من Whisper: {len(segments)}")

    if not segments:
        print("\n[!] مفيش كلام اتفرّغ. اتأكد إن الصوت فيه كلام عربي واضح.")
        sys.exit(2)

    # --- 3) تقسيم المقاطع الطويلة ---
    # Whisper أحياناً بيرجّع مقطع 15 ثانية. ده طويل جداً على الشاشة،
    # فبنقسّمه لسطور قصيرة مع الحفاظ على نفس التوقيت الكلي.
    segments = split_long_lines(segments)
    print(f"      عدد السطور بعد التقسيم: {len(segments)}")

    # --- 4) كتابة ملف الترجمة العربي ---
    ar_srt = output_dir / f"{stem}.ar.srt"
    write_srt(segments, ar_srt)
    print(f"\n[2/3] ملف الترجمة العربي: {ar_srt}")

    # --- 5) الترجمة للإنجليزي (اختياري) ---
    en_srt = None
    if args.translate:
        print("\n[3/3] بترجم للإنجليزي...")
        try:
            translated, engine = translate_segments(segments)
            en_srt = output_dir / f"{stem}.en.srt"
            write_srt(translated, en_srt)
            print(f"      ملف الترجمة الإنجليزي: {en_srt} (بمحرك {engine})")
        except Exception as e:
            # الترجمة محتاجة إنترنت. لو فشلت، المشروع يكمل بملف عربي بس.
            print(f"      [!] الترجمة فشلت ({e}). ملف الترجمة العربي موجود عادي.")
    else:
        print("\n[3/3] الترجمة اتخطّت (شغّل بـ --translate لو عايزها).")

    # --- 6) حرق الترجمة على الفيديو ---
    if is_video_file(input_path) and not args.no_burn:
        burned = output_dir / f"{stem}_subtitled.mp4"
        print("\n[...] بحرق الترجمة على الفيديو بـ FFmpeg...")
        try:
            burn_subtitles(input_path, ar_srt, burned, font=args.font, font_size=args.font_size)
            print(f"      الفيديو النهائي: {burned}")
        except FileNotFoundError:
            print("      [!] FFmpeg مش متسطّب أو مش في الـ PATH. راجع دليل التشغيل.")
        except Exception as e:
            print(f"      [!] الحرق فشل: {e}")
    elif is_video_file(input_path):
        print("\n[...] الحرق اتخطّى (--no-burn).")
    else:
        print("\n[...] الملف صوت مش فيديو، فمفيش حرق.")

    print("\nتم بنجاح ✓")


if __name__ == "__main__":
    main()
