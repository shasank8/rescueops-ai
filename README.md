# RescueOps AI

[Open the live delivery desk](https://rescueops-ai-production.up.railway.app/) · Choose **New demo** to begin a fresh sandbox conversation.

A multilingual web desk for failed cash-on-delivery shipments. It polls the Dellivery sandbox, asks the customer to confirm a recovery action and records the transport system's response in the shipment timeline.

## Try it in two minutes

1. Choose **New demo** → **Unreachable** → **Hinglish**. The app creates a real synthetic shipment in the sandbox. No customer is contacted.
2. Type **parso shaam**. If that date is Sunday, choose another date within three days. The assistant should display a specific date and slot. Change the slot to **subah** before confirming with **haan**.
3. Open **Timeline** to verify the TMS result. Try another shipment, choose **Take over**, reply as an operator and resume automation.
4. Test **STOP** on an open shipment. Try a five-digit PIN followed by a correction on an address case. Use fictional information only. All demo users share the same inbox.

## Run locally

Python 3.13, outbound HTTPS and a writable disk are required. Use one process.

~~~sh
python -m venv .venv
# Activate .venv/Scripts/Activate.ps1 on Windows or source .venv/bin/activate on Linux
python -m pip install -r requirements.txt
python app.py
~~~

Open http://localhost:8080. First boot without keys creates a synthetic sandbox tenant and an encryption key under data/. The first page should appear after the first poll. The full backlog can take several minutes. Avoid running concurrent instances on one tenant.

Configuration is optional. See [.env.example](.env.example). Never commit .env, the database, keys or the pilot ZIP.

| Variable | Meaning |
|---|---|
| TMS_KEY | Optional demo-only sandbox bearer key. Evaluator requests supply their own. |
| DATA_KEY | Optional Fernet key. Preserve the original key across restarts. |
| DB_PATH | SQLite path. Defaults to the attached Railway volume or local data/rescue.db. |
| OPS_PIN | Optional operator PIN. No test login required for the default synthetic demo. Setting it restricts manual takeover and manual replies. |
| ENABLE_EVAL | Set to 1 for judging, 0 to disable both evaluator endpoints. Demo defaults to 1. |
| PILOT_SPEND_INR | Total measured spend for the displayed cohort. Leave zero if unknown. |
| PORT, HOST | Default 8080 and 0.0.0.0. Set HOST=127.0.0.1 for local-only access. |

## Deployment

Deploy the Dockerfile as a single always-on service. Attach persistent storage at /data and set RAILWAY_VOLUME_MOUNT_PATH=/data if the host does not supply it. Keep DB_PATH unset to use that volume. Preserve both encryption key and database. Generate a public HTTPS domain, visit /health and run the demo in an incognito window. Ensure the hosting account remains funded and available through 31 January. The Railway config checks /health. A healthy process can still be waiting for TMS sync.

## Evaluation

Both hooks serve JSON. No cookies or login required. Send sandbox credentials only over HTTPS. Never use real customer data.

~~~text
POST /api/eval/conversations
{"awb":"<tenant AWB>","tms_api_key":"<sandbox key>"}
→ {"conversation_id":"…","messages":[{"text":"…"}]}

POST /api/eval/conversations/{id}/messages
{"text":"…"}
→ {"messages":[{"text":"…"}]}
~~~

The second route waits for the write. A retryable outage can produce HTTP 503. A pending write retains its action key for recovery. A muted conversation returns an empty list.

~~~sh
python -m unittest -v
python evaluate.py /path/to/dellivery_pack_v1.1.zip
python smoke.py
~~~

The [official pilot pack](https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797841775583-dellivery_pack_v1.1.zip) is external. The offline harness passed 300/300 development examples after iteration. It checks action labels, selected fields, PIN rejection, side effects and reminder transitions using a Monday clock and fake PIN service. It does not measure unseen accuracy, translation quality or actual delivery rates. The separate smoke script creates five sandbox shipments and checks timeline events. Run it against a dedicated sandbox with the app stopped to avoid competing for the same quota.

## Feature status and limitations

- Implemented polling, four language modes, confirmation and correction, serviceability lookup, reattempts, prepaid requests, returns, opt-out, reminder and desk handoff. A local character trigram retriever backs up explicit rules. No external LLM calls or model API fees.
- The inbox refreshes every 15 seconds. Contacted means an opening message was created. Resolved counts accepted recovery or return actions. Recovery divides non-return accepted actions by contacted shipments. Resolution time starts at first chat contact. Costs divide configured spend by accepted recoveries. Payment requests do not prove payment.
- Chat is simulated in a shared web interface. No voice or external WhatsApp integration. No per-brand policy editor. Language coverage is constrained by the examples and rules. Address parsing assumes the original city. Complex changes should go to operations.
- This sandbox is open for demo interaction. Never use it with real shipments. Production needs authenticated customer sessions, staff authorization, retention controls, external secrets management, abuse limits and monitoring.

## AI usage log

Codex assisted with reading the brief, planning, drafting discovery, writing the backend, interface, tests and deployment files, troubleshooting and documentation. Pilot examples informed the language rules. Checks included offline replay, unit tests, sandbox timeline inspection, HTTP tests and browser interaction. The running assistant uses similarity matching and explicit policy rules. It does not call a hosted model.

[Discovery](docs/discovery.md) · [Architecture](ARCHITECTURE.md)


### Brand policies

Set BRAND_POLICIES_JSON to a JSON object before boot. Example for a fictional brand:

~~~json
{"Example":{"tone":"formal","languages":["en","hi"],"actions":["reattempt","address_update","rto"]}}
~~~

Allowed tones are neutral, friendly and formal. Languages are en, hi, hinglish and ta. Actions additionally include prepaid. Unsupported language or action requests pass to a person. STOP always works. The example boAt and Mamaearth greeting styles are illustrative. No brand restrictions are assumed without configuration.

## Review the pilot

Open **Insights** for the live issue distribution. Selecting a bar filters the inbox. The cost calculator uses hypothetical spend and does not change recorded spend. The offline language results come from static/replay.json. Regenerate with python evaluate.py path/to/pilot.zip --report after changing the agent.

Start **New demo**, then open **Customer view** from the conversation panel. The separate tab simulates a customer device. The inbox and customer view share the same conversation. Use the customer tab to test a correction, confirmation or request for a person. Public demo links are for fictional data only.

Codex also helped add brand policies, the Insights view and the mobile simulator. Checks included policy regression tests, replay and a mobile-width browser test.
