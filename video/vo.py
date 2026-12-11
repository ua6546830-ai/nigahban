# -*- coding: utf-8 -*-
"""Urdu voiceover for the patient explainer.

Meta's MMS-TTS (facebook/mms-tts-urd-script_arabic) is a VITS model that runs
on CPU and is the only Urdu voice reachable from this container. It is clear
rather than warm, which for a health message read to a stranger is the right
trade. Each line is rendered on its own so the edit can be cut to the line,
not the other way round.
"""
import json, sys
from pathlib import Path
import numpy as np, torch, soundfile as sf
from transformers import VitsModel, AutoTokenizer

HERE = Path(__file__).parent
OUT = HERE / "vo"
MID = "facebook/mms-tts-urd-script_arabic"

LINES = [
    ("l1", "ذیابیطس آنکھ کی روشنی خاموشی سے لے جاتی ہے۔"),
    ("l2", "درد نہیں ہوتا، اس لیے پتہ تب چلتا ہے جب دیر ہو چکی ہوتی ہے۔"),
    ("l3", "نگہبان یہ جانچ آپ کے محلے کے میڈیکل اسٹور پر کرتا ہے۔"),
    ("l4", "پہلا قدم۔ فارماسسٹ ایک چھوٹے لینس سے آپ کی آنکھ کی تصویر لیتا ہے۔"),
    ("l5", "دوسرا قدم۔ تصویر اسی فون کے اندر جانچی جاتی ہے۔ ایک سیکنڈ میں، انٹرنیٹ کے بغیر۔"),
    ("l6", "تیسرا قدم۔ اگر خطرہ ہو تو آپ کو ہسپتال کا نام، اس کا خرچ، اور ڈاکٹر کے نام خط ملتا ہے۔"),
    ("l7", "چوتھا قدم۔ فارماسسٹ فون کر کے پوچھتا ہے کہ آپ گئے یا نہیں۔"),
    ("l8", "نگہبان۔ آنکھوں کی حفاظت، آپ کے اپنے محلے میں۔"),
]


def main():
    OUT.mkdir(exist_ok=True)
    tok = AutoTokenizer.from_pretrained(MID)
    model = VitsModel.from_pretrained(MID).eval()
    sr = model.config.sampling_rate
    meta = []
    for key, text in LINES:
        inp = tok(text, return_tensors="pt")
        with torch.no_grad():
            w = model(**inp).waveform.squeeze().cpu().numpy().astype(np.float32)
        # trim the dead air the model leaves at both ends
        env = np.abs(w)
        k = max(1, sr // 100)
        env = np.convolve(env, np.ones(k) / k, mode="same")
        on = np.where(env > env.max() * 0.02)[0]
        if len(on):
            w = w[max(0, on[0] - sr // 20): min(len(w), on[-1] + sr // 12)]
        w = w / (np.abs(w).max() + 1e-9) * 0.89
        sf.write(OUT / f"{key}.wav", w, sr)
        meta.append({"key": key, "text": text, "seconds": round(len(w) / sr, 3)})
        print(f"{key}  {len(w)/sr:6.2f}s  {text[:44]}")
    total = sum(m["seconds"] for m in meta)
    print(f"\nspoken total {total:.2f}s over {len(meta)} lines")
    (HERE / "vo.json").write_text(json.dumps({"sr": sr, "lines": meta}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
