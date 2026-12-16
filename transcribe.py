# -*- coding: utf-8 -*-
"""
transcribe.py — التفريغ الصوتي (تحويل الكلام لنص)
=================================================

بنستخدم مكتبة faster-whisper، وهي نسخة أسرع من openai-whisper الأصلية
بتشتغل كويس على الـ CPU العادي (من غير كارت شاشة).

اللي بيحصل جوه الدالة:
- بنحمّل الموديل مرة واحدة (أول مرة بيتحمّل من الإنترنت ويتخزن على الجهاز).
- بنقول للموديل إن اللغة عربي، فمش بيضيّع وقت في تخمين اللغة.
- بنشغّل VAD (Voice Activity Detection) عشان يتخطى أجزاء السكوت،
  وده بيقلل الهلوسة (إن الموديل يخترع كلام في مكان مفيش فيه كلام).
- الموديل بيرجّع "مقاطع" (segments)، كل مقطع له وقت بداية ووقت نهاية ونص.
"""

from faster_whisper import WhisperModel


def transcribe_audio(path, model_size="small"):
    """
    بيرجّع (قائمة مقاطع، معلومات عن الصوت).

    كل مقطع عبارة عن قاموس:
        {"start": 0.0, "end": 2.5, "text": "النص"}
    """
    # device="cpu"  → بنشتغل على المعالج، مش محتاجين كارت شاشة
    # compute_type="int8" → دقة أقل شوية في الحساب مقابل سرعة أكبر وذاكرة أقل
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    segments, info = model.transcribe(
        str(path),
        language="ar",              # اللغة عربي
        beam_size=5,                # بحث أوسع شوية = دقة أعلى (وعلى CPU بطيء أكتر)
        vad_filter=True,            # نتخطى السكوت
        vad_parameters={"min_silence_duration_ms": 500},
        # لو خلّيناها True، الموديل بيبني على الكلام السابق وممكن يكرر نفس الجملة
        # في التسجيلات الطويلة. قفلها بيقلل التكرار.
        condition_on_previous_text=False,
    )

    result = []
    for seg in segments:            # الموديل بيرجّع generator، فبنلف عليه مرة واحدة
        text = seg.text.strip()
        if text:
            result.append({"start": seg.start, "end": seg.end, "text": text})

    return result, info
