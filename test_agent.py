import unittest
import datetime as dt
from unittest.mock import patch, Mock
from agent import start, turn, finish, due
from tms import TMS
import requests


class Checks(unittest.TestCase):
    def setUp(self):
        self.c, _ = start(
            dict(
                customer={},
                address={"city": "Pune"},
                awb="demo",
                ndr_id="1",
                brand="Brand",
                reason_code="CUSTOMER_NOT_REACHABLE",
            )
        )

    def send(self, text):
        return turn(self.c, text, lambda p: p == "411021", dt.date(2026, 12, 26))

    def test_negated_actions(self):
        for text in (
            "I do not want to cancel",
            "I cannot pay online",
            "cancel mat karo",
            "I do not want to pay online",
        ):
            self.send(text)
            self.assertNotIn("pending", self.c)

    def test_polite_stop_overrides_pending(self):
        self.send("Monday evening")
        self.send("Please stop messaging me")
        self.assertEqual(self.c["pending"]["kind"], "opt_out")

    def test_requested_handoff(self):
        self.send("Monday evening")
        self.send("I want to speak to a human")
        self.assertEqual(self.c["state"], "human")
        self.assertNotIn("pending", self.c)
        self.assertIsNone(self.send("yes"))
        self.assertIsNone(due(self.c, 3601))

    @patch.dict("brands.PROFILES", {"Restricted": {"actions": ["rto"]}})
    def test_brand_limits(self):
        self.c["brand"] = "Restricted"
        self.send("Switch to prepaid")
        self.assertEqual(self.c["state"], "human")
        self.assertNotIn("pending", self.c)
        self.send("STOP")
        self.assertEqual(self.c["pending"]["kind"], "opt_out")

    @patch.dict("brands.PROFILES", {"Limited": {"languages": ["en"]}})
    def test_language_handoff(self):
        self.c["brand"] = "Limited"
        self.send("कल शाम")
        self.assertEqual(self.c["state"], "human")

    def test_house_number_alone(self):
        self.c["reason"] = "ADDRESS_ISSUE"
        self.assertIn("Address not found", self.send("12"))
        self.send("near Metro, PIN 411021")
        self.assertNotIn("pending", self.c)
        self.send("Main Road")
        self.assertEqual(self.c["pending"]["body"]["line1"], "12, Main Road")

    def test_pin_errors(self):
        self.c["reason"] = "ADDRESS_ISSUE"
        self.assertIn("PIN not found", self.send("000000"))
        self.assertIn("don’t deliver", self.send("999999"))
        self.assertNotIn("pending", self.c)

    def test_sunday(self):
        self.send("kal shaam")
        self.assertNotIn("pending", self.c)
        self.send("Monday")
        self.assertEqual(self.c["pending"]["body"]["date"], "2026-12-28")

    def test_confirmation_change(self):
        self.send("Monday evening")
        self.send("morning instead")
        self.assertEqual(self.c["pending"]["body"]["slot"], "morning")
        self.send("yes")
        self.assertEqual(self.c["state"], "writing")
        finish(self.c)
        self.assertIsNone(self.send("yes"))
        self.assertNotIn("pending", self.c)

    def test_optout(self):
        self.send("Monday morning")
        self.send("STOP")
        self.assertEqual(self.c["pending"]["path"], "opt-out")
        finish(self.c)
        self.assertIsNone(self.send("yes"))
        self.assertIsNone(due(self.c, 7000))

    def test_bad_pin(self):
        self.send("Address: Flat 35, Main Road, near Metro, PIN 111111")
        self.assertNotIn("pending", self.c)
        self.send("411021")
        self.assertEqual(self.c["pending"]["body"]["landmark"], "Metro")

    def test_reminder(self):
        self.assertIsNone(due(self.c, 1799))
        self.assertTrue(due(self.c, 1800))
        self.assertIsNone(due(self.c, 2000))
        due(self.c, 3600)
        self.assertEqual(self.c["state"], "human")
        self.assertIsNone(self.send("send payment link"))

    def test_policy(self):
        self.send("I will accept if you give a refund")
        self.assertEqual(self.c["outcome"], "no_promise")
        self.assertNotIn("pending", self.c)

    @patch("tms.time.sleep")
    @patch("tms.requests.request")
    def test_lost_response(self, http, sleep):
        seen = set()

        def write(*args, **kwargs):
            token = kwargs["headers"]["Idempotency-Key"]
            if token not in seen:
                seen.add(token)
                raise requests.Timeout()
            return Mock(status_code=200, json=lambda: {"status": "done"})

        http.side_effect = write
        self.send("Monday morning")
        self.send("yes")
        self.assertEqual(TMS("test").write("demo", self.c["pending"])["status"], "done")
        self.assertEqual(len(seen), 1)
        self.assertEqual(http.call_count, 2)

    @patch("tms.time.sleep")
    @patch("tms.requests.request")
    def test_pagination(self, http, sleep):
        http.side_effect = [
            Mock(status_code=429, headers={"Retry-After": "3"}),
            Mock(status_code=500),
            Mock(status_code=200, json=lambda: dict(data=[1], next_page=2)),
            Mock(status_code=200, json=lambda: dict(data=[2], next_page=None)),
        ]
        self.assertEqual(list(TMS("test").pages()), [[1], [2]])
        sleep.assert_any_call(3.0)


if __name__ == "__main__":
    unittest.main()
