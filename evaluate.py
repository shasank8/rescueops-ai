"""Run python evaluate.py path/to/pilot.zip. No network requests."""

from collections import Counter
import datetime as dt
import json
import sys
import zipfile
from agent import start, turn, finish, due


def replay(x):
    c, _ = start(
        dict(
            x,
            awb="test",
            ndr_id="test",
            customer={"preferred_language": x["language"]},
            address={"city": x["city"]},
        )
    )
    writes = []
    rejected = []
    for msg in x["customer_turns"]:
        response = turn(c, msg, lambda p: p[0] != "0", dt.date(2026, 12, 21))
        if response:
            from phrases import say

            if response == say(c, "badpin"):
                rejected.append(msg)
        if c["state"] == "writing":
            writes.append(c["pending"])
            finish(c)
    if not x["customer_turns"]:
        assert due(c, 1800) and not due(c, 1900)
        due(c, 3600)
    gold = x["gold"]
    if c.get("outcome") != gold["action"]:
        return False
    if gold["action"] in ("address_update", "reattempt", "rto", "prepaid", "opt_out"):
        if len(writes) != 1:
            return False
        body = writes[0]["body"]
        if gold["action"] == "address_update":
            return all(
                body.get(k) == gold[k] for k in ("line1", "landmark", "pincode")
            ) and (not gold.get("must_reject_pincode") or bool(rejected))
        if gold["action"] == "reattempt":
            return body["slot"] == gold["slot"] and body["date"] == str(
                dt.date(2026, 12, 21) + dt.timedelta(days=gold["day_offset"])
            )
        return True
    return not writes


if __name__ == "__main__":
    rows = list(
        map(json.loads, zipfile.ZipFile(sys.argv[1]).open("sample_conversations.jsonl"))
    )
    misses = [x for x in rows if not replay(x)]
    print(len(rows) - len(misses), "/", len(rows), "passed")
    print(Counter(x["gold"]["action"] for x in misses))
    print([x["conversation_id"] for x in misses][:25])

    if "--report" in sys.argv:
        totals = Counter(x["language"] for x in rows)
        failed = Counter(x["language"] for x in misses)
        with open("static/replay.json", "w", encoding="utf8") as out:
            json.dump(
                {
                    lang: {"total": n, "passed": n - failed[lang]}
                    for lang, n in totals.items()
                },
                out,
                indent=2,
            )
