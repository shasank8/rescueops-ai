from app import app, demo, uuid4
from datetime import datetime, timedelta
from agent import IST

client = app.test_client()
today = datetime.now(IST).date()
offset = 1 if (today + timedelta(days=2)).weekday() == 6 else 2
expected = iter(
    [
        "REATTEMPT_SCHEDULED",
        "PAYMENT_LINK_SENT",
        "RTO_CONFIRMED",
        "ADDRESS_UPDATED",
        "CUSTOMER_OPTED_OUT",
    ]
)
for reason, lang, text in [
    (
        "CUSTOMER_NOT_REACHABLE",
        "hinglish",
        "parso shaam ko aana" if offset == 2 else "kal shaam ko aana",
    ),
    ("COD_NOT_READY", "en", "Can I pay online?"),
    ("CUSTOMER_REFUSED", "ta", "திருப்பி அனுப்புங்கள்"),
    ("ADDRESS_ISSUE", "en", "Flat 5, Main Road, near Bank, PIN 560038"),
    ("CUSTOMER_NOT_REACHABLE", "hi", "STOP"),
]:
    e = demo.call(
        "/sandbox/ndr",
        {"reason_code": reason, "language": lang, "customer_name": "Synthetic Demo"},
        uuid4().hex,
    )
    base = "/api/eval/conversations"
    r = client.post(base, json=dict(awb=e["awb"], tms_api_key=demo.key))
    print(r.status_code, reason)
    cid = r.json["conversation_id"]
    for msg in [text, "yes", "yes"]:
        resp = client.post(base + "/" + cid + "/messages", json={"text": msg})
        assert resp.status_code == 200
        print(resp.status_code, len(resp.json.get("messages", [])))
    result = demo.call("/shipments/" + e["awb"])
    print(
        result["status"],
        result["payment_mode"],
        result["opted_out"],
        [x["event"] for x in result["timeline"]],
    )

    assert [x["event"] for x in result["timeline"]].count(next(expected)) == 1
