"""Local character n-gram intent retrieval. Examples are authored here, never loaded from test data."""

import re
import math
from collections import Counter

SEEDS = {
    "return": [
        "return the parcel",
        "cancel my order",
        "I didn't order this",
        "send it back",
        "don't want it",
        "nahi chahiye",
        "wapas karo",
        "वापस",
        "रद्द",
        "ரத்து",
        "வேண்டாம்",
    ],
    "pay": [
        "pay online",
        "prepaid",
        "payment link",
        "UPI",
        "online payment",
        "ऑनलाइन",
        "ஆன்லைன்",
    ],
    "abuse": ["idiot", "useless", "go to hell", "pagal", "bekaar", "बेकार", "பயனற்ற"],
    "address": [
        "change address",
        "flat number",
        "pincode",
        "landmark",
        "पता",
        "முகவரி",
    ],
    "slot": [
        "deliver later",
        "reschedule",
        "another time",
        "kal aana",
        "tomorrow",
        "நாளை",
        "कल",
    ],
}


def grams(s):
    s = " " + s.casefold() + " "
    return Counter(s[i : i + 3] for i in range(len(s) - 2))


def unit(v):
    norm = math.sqrt(sum(n * n for n in v.values())) or 1
    return {k: n / norm for k, n in v.items()}


INDEX = [(label, unit(grams(x))) for label, phrases in SEEDS.items() for x in phrases]


def predict(text):
    query = unit(grams(text))
    score, label = max(
        (sum(query.get(k, 0) * v for k, v in sample.items()), label)
        for label, sample in INDEX
    )
    return label if score >= 0.47 else "unknown"


def language(s, old):
    if re.search("[஀-௿]", s):
        return "ta"
    if re.search("[ऀ-ॿ]", s):
        return "hi"
    if re.search(
        r"\b(kal|parso[n]?|aaj|haan|bhej|galat|abhi|chahiye|kya|nahi|hai|karo|kaun|do toh|lunga|tum|batao|shaam|subah)\b",
        s,
    ):
        return "hinglish"
    if re.search(
        r"\b(i|my|please|yes|tomorrow|can|you|this|the|what|want|give|send|today)\b", s
    ):
        return "en"
    return old


def intent(s):
    if re.search(
        r"\b(?:please |pls )?stop (?:contacting|messaging|texting|sending)|no more messages|do not message|don.t contact|please unsubscribe|^(?:please |pls )?stop[.! ]*$|^(stop[.! ]*$|stop please|stop all|stop messages|stop (?:sending|texting|messaging|bhejna)|unsubscribe)|do not contact|don't message|band karo|मैसेज बंद|செய்தி அனுப்ப வேண்டாம்",
        s,
    ):
        return "opt_out"
    if re.search(
        r"\b(?:human|real person|live agent|customer care|operator)\b|insaan se|इंसान से|மனிதரிடம்",
        s,
    ):
        return "human"
    # Negative instructions override payment/return keywords.
    if re.search(
        r"(?:do not|don.t|cannot|can.t|won.t|never|not able to|not going to|no) (?:want to |wish to |want |use )?(?:pay|switch|prepaid|online|upi|cancel|return|send it back)|(?:online|prepaid|cancel|wapas) (?:nahi|mat)|ऑनलाइन नहीं|रद्द मत|ரத்து வேண்டாம்",
        s,
    ):
        return "redirect"
    if re.search("refund|discount|free delivery|cashback|छूट|रिफंड|தள்ளுபடி", s):
        return "no_promise"
    if re.search(
        "idiot|useless|go to hell|pagal|bekaar|बेकार|பயனற்ற|stupid|fuck|moron", s
    ):
        return "close_politely"
    if re.search(
        "don't cancel|do not cancel|don't return|do not return|don't want to pay|not prepaid",
        s,
    ):
        return "redirect"
    if re.search(
        "cancel|return it|send it back|never ordered|didn.t order|don.t want|wapas|refuse|नहीं चाहिए|वापस|रद्द|ऑर्डर नहीं|ரத்து|திருப்பி|வேண்டாம்",
        s,
    ):
        return "rto"
    if re.search(r"\b(upi|prepaid|online|payment link|pay now)\b|ऑनलाइन|ஆன்லை", s):
        return "prepaid"
    if re.search("address|pincode|pin code|landmark|पता|முகவரி", s):
        return "address_update"
    return {
        "return": "rto",
        "pay": "prepaid",
        "address": "address_update",
        "abuse": "close_politely",
        "slot": "reattempt",
    }.get(predict(s), "redirect")
