"""One process per deployment. Every request, including retries, uses the same limiter."""

import threading
import time
import random
from collections import defaultdict, deque
from hashlib import sha256
import requests

BASE = "https://d2fx6o52qv8n2b.cloudfront.net/v1"
windows = defaultdict(deque)
guard = threading.Lock()


class Failure(Exception):
    pass


def limit(tenant):
    while True:
        with guard:
            now = time.monotonic()
            q = windows[tenant]
            while q and now - q[0] >= 60.1:
                q.popleft()
            if len(q) < 30:
                q.append(now)
                return
            delay = 60.1 - (now - q[0])
        time.sleep(max(delay, 0.01))


class TMS:
    def __init__(self, key):
        self.key = key
        self.tenant = sha256(key.encode()).hexdigest()

    def call(self, path, data=None, token=None):
        headers = {"Authorization": "Bearer " + self.key}
        if data is not None:
            if not token:
                raise ValueError("Write requires an action ID")
            headers["Idempotency-Key"] = token
        for attempt in range(5):
            limit(self.tenant)
            delay = 0.4 * 2**attempt + random.random() * 0.25
            try:
                r = requests.request(
                    "GET" if data is None else "POST",
                    BASE + path,
                    headers=headers,
                    json=data,
                    timeout=8,
                    allow_redirects=False,
                )
                if 200 <= r.status_code < 300:
                    return r.json() if r.content else {}
                if r.status_code == 429:
                    delay = max(delay, float(r.headers.get("Retry-After", 2)))
                elif r.status_code < 500:
                    raise Failure(f"TMS rejected request ({r.status_code})")
            except requests.RequestException:
                pass
            if attempt < 4:
                time.sleep(delay)
        raise Failure("TMS unavailable")

    def pages(self):
        page = 1
        while page:
            response = self.call(f"/ndr?status=open&page={page}&per_page=50")
            yield response["data"]
            page = response.get("next_page")

    def find(self, awb):
        for item in self.call("/ndr?awb=" + awb)["data"]:
            if item["awb"] == awb:
                return item
        raise Failure("No open delivery found")

    def pin(self, code):
        result = self.call("/pincodes/" + code)
        if result.get("valid") is False:
            return None
        return result.get("serviceable") is True

    def write(self, awb, action):
        return self.call(
            "/shipments/" + awb + "/" + action["path"], action["body"], action["id"]
        )
