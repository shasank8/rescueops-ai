# System design

~~~mermaid
flowchart LR
    T[Dellivery sandbox] -->|paged poll| P[Ingest]
    P --> D[(SQLite)]
    W[Customer simulator] --> A[Conversation handler]
    E[Evaluation API] --> A
    A --> I[Local intent and language detection]
    I --> V[Policy and confirmation]
    V -->|save pending action| D
    V -->|confirmed write with stable ID| T
    T -->|outcome| D
    D --> O[Operations desk]
    O -->|takeover| A
    J[Timer worker] --> D
~~~

## State and isolation

The chats table uses a random conversation ID. A unique pair of scope and NDR ID prevents duplicate starts during polling. Demo rows use a distinct scope. Each evaluator tenant uses a fingerprint of its key. The demo API excludes evaluator rows. State, update time and last customer activity are indexed conceptually by the worker through SQL predicates. Encrypted JSON stores the tenant credential, AWB, brand, city, detected language, collected fields, pending action, messages, timeline and outcome. Public inbox summaries omit credentials. Keys generated on the local disk protect a copied database only if the key stays separate.

## How a turn works

1. The service serializes updates to a chat with a striped process lock. Both HTTP interfaces use the same transition function.
2. Explicit stop requests take precedence. The classifier checks script and language hints, rules and cosine similarity between character trigram frequency vectors and a small phrase index. Matching happens locally. Names and phone fields from the NDR are discarded. Application logs exclude request bodies, addresses and keys.
3. A proposed action holds a UUID, route, structured body and customer-readable summary. Corrections replace the proposal. Address validation checks the PIN service and scheduling uses calendar days in IST. Confirmation is required for recovery or return. Opt-out proceeds immediately.
4. The service commits the pending action before sending a POST. TMS retries use the same Idempotency-Key, including after restart. Failures back off with jitter. The in-process sliding window permits 30 requests per minute per key. HTTP 429 respects the numeric Retry-After value. The service records outcomes before replying. A rejected non-opt-out action goes to an operator. Ambiguous writes remain pending for the timer worker.
5. The timer checks every 30 seconds. After 30 minutes of silence it sends one reminder. At 60 minutes it assigns the case to operations. A human chat suppresses automation, except opt-out. The demo timeline records chat and business events, not every network retry.

## Trade-offs

Polling tolerates dropped webhooks. Repeated scans eventually catch items skipped when the open queue changes. The initial backlog is slower than a single lookup. A local classifier trades broad language flexibility for predictable responses and no remote exposure of chat text. Human intervention covers ambiguous cases.

One process with SQLite keeps writes and restarts simple. It cannot coordinate rate limits across replicas. The inbox currently decrypts a full page of data in memory for each refresh across the pilot. Before scaling, use indexed summary projections, a shared quota service, a durable job queue and transactional worker leases. Confirm downstream delivery events before reporting prevented returns or financial savings.
