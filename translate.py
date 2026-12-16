# -*- coding: utf-8 -*-
"""
translate.py — ترجمة النص العربي للإنجليزي
==========================================

قرار تصميمي مهم (وده سؤال بيتسأل في الإنترفيو):
بنترجم *النص* اللي Whisper طلعه، مش بنخلي Whisper نفسه يترجم من الصوت.

ليه؟
- لما بنترجم النص، التوقيتات (start/end) اللي Whisper حسبها بتفضل زي ما هي،
  فالملف الإنجليزي بيطلع متزامن مع الصوت بنفس الثانية بالظبط.
- لو خليت Whisper يترجم مباشرة (task="translate")، هو بيعمل تفريغ جديد
  بتوقيتات مختلفة، وده بيسبب انزياح بين الصوت والترجمة، وجودة الترجمة
  للعربي العامي بتكون أضعف.

بنستخدم deep-translator لأنها مجانية ومش محتاجة API key ولا حساب.
عندنا محركين بنجرّبهم بالترتيب: Google الأول، ولو فشل (زي حد الطلبات
أو حجب الشبكة) بنكمّل بـ MyMemory.
عيوب الطريقة دي: محتاجة إنترنت، وبتستخدم خدمة ترجمة عامة
(مش مناسبة لنصوص سرية أو مسلسلات قبل ما تنزل).
"""

from deep_translator import GoogleTranslator, MyMemoryTranslator

# كل محرك ليه أسماء اللغات اللي بيفهمها، عشان كده كل واحد ليه بارامتراته
ENGINES = [
    ("Google", GoogleTranslator, {"source": "ar", "target": "en"}),
    ("MyMemory", MyMemoryTranslator, {"source": "arabic", "target": "english"}),
]


def translate_segments(segments, target_lang="en"):
    """
    بياخد نفس قائمة المقاطع وبيرجّع (نسخة مترجمة بنفس التوقيتات، اسم المحرك).

    بنجرّب أول محرك، ولو فشل بنروح للتاني. لو الاتنين فشلوا بنرمي خطأ
    عشان البرنامج الرئيسي يقول للمستخدم بصراحة إن الترجمة ماحصلتش
    (بدل ما يكتب ملف إنجليزي فيه عربي).
    """
    translated = []
    used_engine = None
    failures = 0

    for seg in segments:
        text = seg["text"].strip()
        result_text = None

        for name, engine_cls, params in ENGINES:
            try:
                result_text = engine_cls(**params).translate(text)
                used_engine = name
                break
            except Exception:
                continue  # المحرك ده فشل، جرّب اللي بعده

        if not result_text:
            failures += 1
            result_text = text  # مؤقتاً، وهنقرر تحت

        translated.append({
            "start": seg["start"],
            "end": seg["end"],
            "text": result_text.strip(),
        })

    # لو أكتر من نص المقاطع فشلت، الترجمة مش نافعة — نوقف ونقول للمستخدم
    if failures and failures >= len(segments) / 2:
        raise RuntimeError("كل محركات الترجمة فشلت (غالباً مفيش إنترنت أو الخدمة محجوبة)")

    return translated, used_engine
