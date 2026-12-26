"""Conversation transitions are independent of the HTTP interface and persistence."""

import datetime as dt
import re
from uuid import uuid4
from phrases import say
from brands import policy, greeting
from intent import language, intent

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
OPEN = {
    "CUSTOMER_NOT_REACHABLE": "miss",
    "FUTURE_DELIVERY_REQUESTED": "future",
    "ADDRESS_ISSUE": "address_update",
    "COD_NOT_READY": "prepaid",
    "CUSTOMER_REFUSED": "rto",
}
ROUTES = {
    "reattempt": "reattempt",
    "address_update": "address",
    "prepaid": "payment-mode",
    "rto": "rto",
    "opt_out": "opt-out",
}
YES = r"^(yes|y|yeah|yep|ok(?:ay)?|correct|sure|confirm(?:ed)?|go ahead|haan|han|ha|theek hai|sahi hai|हाँ|हां|जी|सही|ஆம்|சரி)(?:[,.!। ]*(?:correct|please|confirm|sahi hai|सही है|சரி|kar do|do it|chahiye))?[.,!। ]*$"


def start(e):
    lang = e["customer"].get("preferred_language")
    c = dict(
        awb=e["awb"],
        ndr=e["ndr_id"],
        brand=e["brand"],
        reason=e["reason_code"],
        city=e["address"]["city"],
        lang=lang if lang in ("hi", "ta", "hinglish") else "en",
        state="open",
        fields={},
        messages=[],
        events=[],
        reminded=False,
    )
    key = OPEN.get(c["reason"], "redirect")
    langs, actions, _ = policy(c["brand"])
    if c["lang"] not in langs:
        c["lang"] = langs[0]
    if key == "prepaid" and "prepaid" not in actions:
        key = "slot"
    return c, greeting(c["brand"], c["lang"]) + e["brand"] + " · " + say(c, key) + (
        " " + say(c, "slot") if key in ("miss", "future") else ""
    )


def date_slot(s, today):
    day = None
    match = re.search(r"\d{4}-\d\d-\d\d", s)
    if match:
        try:
            day = dt.date.fromisoformat(match[0])
        except ValueError:
            day = dt.date.min
    else:
        for days, pattern in [
            (2, "day after tomorrow|parso|परस|நாளை மறுநாள்"),
            (1, r"tomorrow|tmrw|\bkal\b|कल|நாளை"),
            (0, r"today|\baaj\b|आज|இன்று"),
        ]:
            if re.search(pattern, s):
                day = today + dt.timedelta(days=days)
                break
        for i, name in enumerate(
            "monday tuesday wednesday thursday friday saturday sunday".split()
        ):
            if name in s:
                day = today + dt.timedelta(days=(i - today.weekday()) % 7)
    slot = next(
        (
            k
            for k, p in [
                ("morning", "morning|subah|सुबह|காலை"),
                ("afternoon", "afternoon|dopahar|dophar|दोपहर|மதியம்"),
                ("evening", "evening|shaam|sham|शाम|மாலை"),
            ]
            if re.search(p, s)
        ),
        None,
    )
    return day, slot


def address(c, raw, pin_check):
    f = c["fields"]
    f["city"] = c["city"]
    pins = re.findall(r"(?<!\d)\d{5,8}(?!\d)", raw)
    text = re.split(r"(?i)\bpin(?:\s*code)?\b|पिनकोड|பின்கோடு|\d{5,8}", raw)[0].strip(
        " ,."
    )
    text = re.sub(
        r"^.*?(?:गलत है।|தவறு\.|missing(?: tha)?[.]|wrong[.]|galat hai[.])\s*",
        "",
        text,
        flags=re.I,
    )
    text = re.sub(
        r"^(?:full address|it is|my (?:new )?address is|address|new address|it's)[: ]+",
        "",
        text,
        flags=re.I,
    )
    parts = re.split(
        r"(?i)\b(?:near|landmark|opposite|beside)\b[: ]*", text, maxsplit=1
    )
    if len(parts) == 2:
        text, f["landmark"] = parts[0], parts[1].strip(" ,.")
    elif "," in text and re.search("ke paas|के पास|அருகில்", text, re.I):
        text, mark = text.rsplit(",", 1)
        f["landmark"] = re.split("ke paas|के पास|அருகில்", mark, flags=re.I)[0].strip()
    previous = f.get("line1", "")
    if re.search(r"\d", text):
        f["line1"] = text.strip(" ,.")
    elif previous.isdigit() and text and not re.fullmatch(r"(?i)sorry|it is|pin", text):
        f["line1"] = previous + ", " + text.strip(" ,.")
    if pins:
        f.pop("pincode", None)
        if len(pins[-1]) != 6:
            return "badpin"
        if pins[-1].startswith("0"):
            return "unknown_pin"
        available = pin_check(pins[-1])
        if not available:
            return "unknown_pin" if available is None else "unserved"
        f["pincode"] = pins[-1]
    if f.get("line1", "").isdigit():
        return (
            "short_address"
            if not f.get("pincode") and not f.get("landmark")
            else "street"
        )
    if not all(f.get(k) for k in ("line1", "landmark", "city", "pincode")):
        return "address_update"


def proposal(c, kind, body, summary):
    if kind != "opt_out" and kind not in policy(c["brand"])[1]:
        c.update(state="human", outcome="handoff")
        return say(c, "human")
    c["pending"] = dict(
        kind=kind, path=ROUTES[kind], body=body, id=uuid4().hex, summary=summary
    )
    c["state"] = "confirm"
    return summary + " — " + say(c, "confirm")


def turn(c, text, pin_check, today=None):
    today = today or dt.datetime.now(IST).date()
    raw = text.strip()
    s = raw.casefold().replace("’", "'")
    kind = intent(s)
    if c["state"] == "opted_out":
        return
    if kind == "opt_out":
        proposal(c, kind, {}, "")
        c["state"] = "writing"
        return
    if c["state"] in ("closed", "resolved", "human", "writing"):
        return
    langs, actions, _ = policy(c["brand"])
    detected = language(s, c["lang"])
    if detected in langs:
        c["lang"] = detected
    else:
        kind = "human"
    if c.get("pending") and c["pending"]["kind"] not in actions:
        kind = "human"
    if kind == "human":
        c.pop("pending", None)
        c.update(state="human", outcome="handoff")
        return say(c, "human")
    f = c["fields"]
    if re.fullmatch(YES, s):
        if c["state"] == "confirm":
            action = c["pending"]
            if action["kind"] != "reattempt" or action["body"]["date"] >= str(today):
                c["state"] = "writing"
                return
            c.pop("pending")
            c["state"] = "open"
            c["fields"] = {}
            return say(c, "invalid")
        if c["reason"] == "COD_NOT_READY":
            kind = "prepaid"
        else:
            return say(c, "slot")
    c.pop("pending", None)
    c["state"] = "open"
    day, slot = date_slot(s, today)
    if kind in ("no_promise", "close_politely"):
        if kind == "close_politely":
            c["state"] = "closed"
        c["outcome"] = kind
        return say(c, kind)
    if kind == "rto":
        return proposal(
            c, kind, {"reason": "Customer confirmed return"}, say(c, "return")
        )
    if kind == "prepaid":
        return proposal(c, kind, {"mode": "prepaid"}, say(c, "pay"))
    if kind == "address_update" or (
        not (day or slot)
        and (c.get("flow") == "address" or c["reason"] == "ADDRESS_ISSUE")
        and (
            re.search(r"\d|near|पास|அருகில்", s)
            or (
                f.get("line1", "").isdigit()
                and re.search("street|road|lane|gali|नगर|தெரு", s)
            )
        )
    ):
        if c.get("flow") != "address":
            c["fields"] = {}
        c["flow"] = "address"
        need = address(c, raw, pin_check)
        if need:
            return say(c, need)
        body = c["fields"].copy()
        return proposal(
            c,
            "address_update",
            body,
            ", ".join(body[k] for k in ("line1", "landmark", "city", "pincode")),
        )
    if re.search("match|cricket|score|मैच|மேட்ச்", s):
        day = slot = None
    if day or slot or kind == "reattempt":
        if c.get("flow") != "slot":
            f = c["fields"] = {}
        c["flow"] = "slot"
        if slot:
            f["slot"] = slot
        if day:
            if not 0 <= (day - today).days <= 3 or day.weekday() == 6:
                f.pop("date", None)
                return say(c, "invalid")
            f["date"] = str(day)
        if not f.get("date") or not f.get("slot"):
            return say(c, "slot")
        return proposal(
            c,
            "reattempt",
            dict(f, note="Customer confirmed via chat"),
            f["date"] + " · " + say(c, f["slot"]),
        )
    c["outcome"] = "redirect"
    return say(c, "redirect")


def finish(c):
    a = c.pop("pending")
    c["outcome"] = a["kind"]
    c["state"] = "opted_out" if a["kind"] == "opt_out" else "resolved"
    key = {"rto": "returned", "opt-out": "opt_out"}.get(a["path"], a["path"])
    return say(c, key) + (" · " + a["summary"] if key == "reattempt" else "")


def due(c, seconds):
    if c["state"] not in ("open", "confirm"):
        return
    if seconds >= 3600 and c["reminded"]:
        c.update(state="human", outcome="no_reply")
    elif seconds >= 1800 and not c["reminded"]:
        c["reminded"] = True
        return say(c, "remind")
