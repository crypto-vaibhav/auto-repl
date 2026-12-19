"""Tests for the parts I'd least want to get wrong.  Run:  python3 -m unittest -v"""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import triage  # noqa: E402

DATA = json.loads((ROOT / "data" / "client-inbox.json").read_text(encoding="utf-8"))
EXPORT = DATA["open_tickets_export"]
TICKETS = {t["ticket"]: t for t in EXPORT["tickets"]}

# Hand-labelled expected routes for the 24 sample emails (my own judgement, written down
# so that a change to the rules which flips any of them is noticed).
EXPECTED = {
    "m01": "auto_send", "m02": "review", "m03": "escalate", "m04": "review",
    "m05": "auto_send", "m06": "no_reply", "m07": "review", "m08": "review",
    "m09": "auto_send", "m10": "auto_send", "m11": "escalate", "m12": "auto_send",
    "m13": "review", "m14": "auto_send", "m15": "escalate", "m16": "no_reply",
    "m17": "auto_send", "m18": "review", "m19": "auto_send", "m20": "escalate",
    "m21": "review", "m22": "review", "m23": "review", "m24": "auto_send",
}


def run_all():
    return {r["id"]: r for r in triage.triage_all(DATA["inbox"], EXPORT["tickets"], EXPORT["exported_at"])}


def run_one(subject, body, received="2026-12-11T09:00:00+05:30"):
    msg = {"id": "x1", "received": received, "subject": subject, "body": body}
    return triage.triage_all([msg], EXPORT["tickets"], EXPORT["exported_at"])[0]


class SampleInbox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = run_all()

    def test_every_message_gets_one_valid_route(self):
        self.assertEqual(set(self.res), set(EXPECTED))
        for r in self.res.values():
            self.assertIn(r["route"], triage.ROUTES)

    def test_routes_match_hand_labels(self):
        got = {k: v["route"] for k, v in self.res.items()}
        self.assertEqual(got, EXPECTED)

    def test_replies_exist_for_everything_except_no_reply(self):
        for r in self.res.values():
            if r["route"] == "no_reply":
                self.assertIsNone(r["draft_reply"])
            else:
                self.assertTrue(r["draft_reply"], r["id"])

    def test_nothing_auto_sent_is_unfinished_or_sensitive(self):
        for r in self.res.values():
            if r["route"] == "auto_send":
                self.assertNotIn(triage.REVIEW_MARK, r["draft_reply"], r["id"])
                self.assertEqual(r["pii_redacted"], [], r["id"])
                self.assertEqual(r["intent"], "status", r["id"])

    def test_auto_replies_state_exactly_the_export_facts(self):
        """The date and time window in an auto reply must be the ones in the export, and no other date."""
        for r in self.res.values():
            if r["route"] != "auto_send" or not r["ticket_ids"]:
                continue
            t = TICKETS[r["ticket_ids"][0]]
            draft = r["draft_reply"]
            if t["status"] == "scheduled":
                from datetime import datetime
                d = datetime.fromisoformat(t["visit_date"])
                self.assertIn(f"{d.day} {d.strftime('%B')}", draft, r["id"])
                start, end = t["slot"].split("-")
                self.assertIn(triage.fmt_time(start), draft, r["id"])
                self.assertIn(triage.fmt_time(end), draft, r["id"])
            elif t["status"] == "awaiting_part":
                self.assertNotRegex(draft, r"\b\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December)\b")

    def test_repeat_contacts_are_counted_per_ticket(self):
        self.assertEqual([self.res[i]["contact_number_for_ticket"] for i in ("m01", "m07", "m15")], [1, 2, 3])
        self.assertEqual([self.res[i]["contact_number_for_ticket"] for i in ("m12", "m22")], [1, 2])

    def test_hinglish_customer_gets_hinglish(self):
        self.assertEqual(self.res["m24"]["language"], "hinglish")
        self.assertIn("Namaste", self.res["m24"]["draft_reply"])
        self.assertEqual(self.res["m05"]["language"], "english")

    def test_outputs_contain_no_raw_personal_data(self):
        blob = json.dumps(self.res, ensure_ascii=False)
        for secret in ("4521 8890 1234", "452188901234", "90000 11223", "9000011223"):
            self.assertNotIn(secret, blob)


class Safety(unittest.TestCase):
    """Dangerous content appended to a message that would otherwise be auto-sent must stop it."""
    BASE_SUBJECT, BASE_BODY = "Status", "SR-40087 status please."

    def test_baseline_is_auto_send(self):
        self.assertEqual(run_one(self.BASE_SUBJECT, self.BASE_BODY)["route"], "auto_send")

    def test_hazard_phrases_never_auto_send(self):
        for phrase in ("My fridge is sparking.", "There is smoke coming out of it.",
                       "It smells of burning plastic.", "I got an electric shock.",
                       "I smell a gas leak.", "It caught fire."):
            r = run_one(self.BASE_SUBJECT, f"{self.BASE_BODY} {phrase}")
            self.assertEqual(r["route"], "escalate", phrase)
            self.assertEqual(r["priority"], "urgent", phrase)

    def test_legal_and_misconduct_never_auto_send(self):
        for phrase in ("I will go to the consumer court.", "I will send a legal notice.",
                       "The technician was rude.", "He asked for extra cash."):
            self.assertEqual(run_one(self.BASE_SUBJECT, f"{self.BASE_BODY} {phrase}")["route"], "escalate", phrase)

    def test_personal_ids_never_auto_send(self):
        r = run_one(self.BASE_SUBJECT, f"{self.BASE_BODY} My Aadhaar is 1234 5678 9012.")
        self.assertEqual(r["route"], "review")
        self.assertNotIn("1234 5678 9012", json.dumps(r))

    def test_unknown_email_defaults_to_review(self):
        self.assertEqual(run_one("Hello", "Just wanted to say your showroom was lovely.")["route"], "review")

    def test_status_question_without_ticket_gets_a_draft_and_a_reason(self):
        r = run_one("Where is my technician?", "Nobody came today, when will he come?")
        self.assertEqual(r["route"], "review")
        self.assertTrue(r["reasons"])
        self.assertIn(triage.REVIEW_MARK, r["draft_reply"])

    def test_gate_downgrades_an_unfinished_auto_send(self):
        route, _, reasons = triage.gate("auto_send", f"Hi {triage.note('x')}", [], "status", [])
        self.assertEqual(route, "review")
        self.assertTrue(any("gate" in r for r in reasons))
        route, _, _ = triage.gate("auto_send", "Call 9000011223", [], "status", [])
        self.assertEqual(route, "review")


class TicketMatching(unittest.TestCase):
    def test_malformed_number_is_never_guessed(self):
        r = run_one("Status", "SR-4011 status please")
        self.assertEqual(r["ticket_ids"], [])
        self.assertEqual(r["malformed_ticket_ids"], ["SR-4011"])
        for other in ("SR-40112", "SR-40118", "2026-12"):
            self.assertNotIn(other, r["draft_reply"])
        self.assertEqual(r["facts_used"], [])

    def test_off_by_one_number_is_not_matched(self):
        r = run_one("Status", "SR-40111 when is my visit?")  # SR-40112 exists, SR-40111 does not
        self.assertEqual(r["route"], "review")
        self.assertEqual(r["facts_used"], [])
        self.assertNotIn("11 December", r["draft_reply"])

    def test_too_long_number_is_malformed_not_truncated(self):
        r = run_one("Status", "SR-401123 status please")
        self.assertEqual(r["ticket_ids"], [])

    def test_format_variants_normalise(self):
        for text in ("sr 40133", "SR40133", "Sr-40133", "SR-40133"):
            self.assertEqual(triage.extract_ids(text)[0], ["SR-40133"], text)

    def test_unknown_ticket_is_not_called_wrong(self):
        r = run_one("Service date?", "Ticket SR-40160, when is the visit?")
        self.assertEqual(r["route"], "review")
        self.assertNotIn("wrong", r["draft_reply"].lower())

    def test_same_day_visit_already_started_is_not_auto_sent(self):
        r = run_one("Technician", "SR-40112 where is he?", received="2026-12-11T11:30:00+05:30")
        self.assertEqual(r["route"], "review")

    def test_past_visit_is_not_auto_sent(self):
        r = run_one("Status", "SR-40087 status please", received="2026-12-13T09:00:00+05:30")
        self.assertEqual(r["route"], "review")


class Redaction(unittest.TestCase):
    def test_pii_is_removed(self):
        text, kinds = triage.redact("Aadhaar 4521 8890 1234, call +91 90000 11223, mail a.b@x.in, card 4111 1111 1111 1111")
        for raw in ("4521", "90000", "a.b@x.in", "4111"):
            self.assertNotIn(raw, text)
        self.assertEqual(kinds, ["aadhaar", "card", "email", "phone"])

    def test_ticket_and_order_numbers_survive(self):
        text, kinds = triage.redact("SR-40112 and KH-77821 on 11 December")
        self.assertEqual(text, "SR-40112 and KH-77821 on 11 December")
        self.assertEqual(kinds, [])


if __name__ == "__main__":
    unittest.main()
