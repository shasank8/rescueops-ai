"""Per-brand pilot settings. Override through BRAND_POLICIES_JSON before boot."""

import json
import os

LANGS = ("en", "hi", "ta", "hinglish")
ACTIONS = ("reattempt", "address_update", "prepaid", "rto")
PROFILES = {
    "boAt": {"tone": "friendly"},
    "Mamaearth": {"tone": "formal"},
    **json.loads(os.getenv("BRAND_POLICIES_JSON") or "{}"),
}


def policy(brand):
    config = PROFILES.get(brand, {})
    langs = config.get("languages", LANGS)
    actions = config.get("actions", ACTIONS)
    tone = config.get("tone", "neutral")
    if (
        not langs
        or not set(langs).issubset(LANGS)
        or not set(actions).issubset(ACTIONS)
        or tone not in ("neutral", "friendly", "formal")
    ):
        raise ValueError("Invalid brand policy")
    return langs, actions, tone


def greeting(brand, lang):
    tone = policy(brand)[2]
    variants = {
        "friendly": ("Hi! ", "नमस्ते! ", "வணக்கம்! ", "Hi! "),
        "formal": ("Greetings. ", "नमस्कार। ", "வணக்கம். ", "Namaskar. "),
    }
    return "" if tone == "neutral" else variants[tone][LANGS.index(lang)]
