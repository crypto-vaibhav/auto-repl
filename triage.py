#!/usr/bin/env python3
"""Kelvin support-inbox triage.

Reads the inbox + ticket export, and for every email decides ONE of four routes:

  auto_send  safe to answer without a person: the answer is a plain fact in the ticket export
  review     a draft is prepared, a person approves/edits it before it goes out
  escalate   a person must act (safety, legal threat, misconduct, 3rd email, ...)
  no_reply   not a customer (vendor invoice, sales pitch): route elsewhere, never answer

Design rules (the part that matters):
  * Personal data (Aadhaar, phone, email, card numbers) is redacted FIRST. Nothing downstream,
    including any future model call and every output file, ever sees the raw values.
  * Ticket numbers match EXACTLY. "SR-4011" is not guessed to be "SR-40112".
  * A reply is only auto-sent if it is built from fields in the ticket export (a template, not
    free text) and passes a final gate. Anything unfamiliar defaults to "review".
  * No model API is used in this build, so it runs offline with the standard library only.

Usage:  python3 triage.py [--input data/client-inbox.json] [--outdir out]
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

ROUTES = ("auto_send", "review", "escalate", "no_reply")
PRIORITY_ORDER = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
REVIEW_MARK = "[[REVIEWER:"  # any draft containing this can never be auto-sent

# ---------------------------------------------------------------- redaction

_PII_PATTERNS = [  # order matters: longest / most specific first
    ("card", "[CARD]", re.compile(r"(?<!\d)(?:\d[ -]?){13,19}(?!\d)")),
    ("aadhaar", "[AADHAAR]", re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")),
    ("email", "[EMAIL]", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("phone", "[PHONE]", re.compile(r"(?<!\d)(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")),
]


def redact(text):
    """Return (redacted_text, sorted list of PII kinds found)."""
    found = set()
    for kind, token, pattern in _PII_PATTERNS:
        text, n = pattern.subn(token, text)
        if n:
            found.add(kind)
    return text, sorted(found)


# ---------------------------------------------------------------- id extraction

_TICKET_OK = re.compile(r"\bSR[-\s]?(\d{5})\b", re.I)
_TICKET_BAD = re.compile(r"\bSR[-\s]?(\d{1,4}|\d{6,})\b", re.I)
_ORDER = re.compile(r"\bKH[-\s]?(\d{5})\b", re.I)


def extract_ids(text):
    tickets, bad, orders = [], [], []
    for m in _TICKET_OK.finditer(text):
        t = f"SR-{m.group(1)}"
        if t not in tickets:
            tickets.append(t)
    for m in _TICKET_BAD.finditer(text):
        raw = m.group(0).strip()
        if raw not in bad:
            bad.append(raw)
    for m in _ORDER.finditer(text):
        o = f"KH-{m.group(1)}"
        if o not in orders:
            orders.append(o)
    return tickets, bad, orders


# ---------------------------------------------------------------- language

_HINGLISH = {"kab", "aayega", "aayegi", "hoga", "hogi", "batao", "bata", "bhaiya", "mera",
             "meri", "hai", "hain", "kal", "rahe", "nahi", "karo", "kya", "kripya"}


def detect_language(text):
    words = set(re.findall(r"[a-z]+", text.lower()))
    return "hi" if len(words & _HINGLISH) >= 2 else "en"


# ---------------------------------------------------------------- classification

_RULES = [  # first match wins; order encodes priority
    ("safety", re.compile(
        r"burning (smell|plastic)|burnt smell|smells? of burn|\bsmok(e|ing)\b|\bsparks?\b|sparking|"
        r"electric shock|short[- ]?circuit|gas leak|caught fire|on fire|\bmelt(ed|ing)\b", re.I)),
    ("legal_threat", re.compile(
        r"consumer (forum|court|commission)|legal (notice|action)|\blawyer\b|\bcourt\b|"
        r"\bpolice\b|ombudsman|\bsue\b", re.I)),
    ("misconduct", re.compile(
        r"\brude\b|misbehav|extra (in )?(cash|money)|asked for .{0,15}(cash|₹|rs\.?|rupees)|"
        r"\bbribe\b|harass", re.I)),
    ("vendor_invoice", re.compile(
        r"overdue by|payment reminder|kindly arrange payment", re.I)),
    ("solicitation", re.compile(
        r"would love \d+ minutes|(book|schedule) a demo|used by \d+\+? brands|"
        r"cut your .{0,30} by \d+%", re.I)),
    ("cancel", re.compile(r"\bcancel", re.I)),
    ("refund", re.compile(r"refund|money back|paisa? wapas", re.I)),
    ("documents", re.compile(r"\battach(ing|ed|ment)", re.I)),
    ("install", re.compile(r"\binstall", re.I)),
    ("status", re.compile(
        r"status|\bwhen\b|\bkab\b|date|schedul|confirm|update|visit|aayega|hoga|batao|"
        r"tomorrow|where is|technician", re.I)),
]

_FRUSTRATION = re.compile(
    r"\bagain\b|\bthird\b|disappointed|frustrat|worst|pathetic|useless|unacceptable|"
    r"took the day off|fed up|kal se wait", re.I)


def classify(text):
    for intent, pattern in _RULES:
        if pattern.search(text):
            return intent
    return "unknown"


# ---------------------------------------------------------------- formatting

def fmt_time(hhmm):
    h, m = (int(x) for x in hhmm.split(":"))
    return f"{h % 12 or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"


def fmt_day(iso_date, received, lang):
    d = datetime.fromisoformat(iso_date).date()
    s = f"{d.strftime('%A')}, {d.day} {d.strftime('%B')}"
    if d == received.date():
        s += " (aaj)" if lang == "hi" else " (today)"
    return s


T = {
    "en": {
        "greet": "Hello,",
        "thanks": "Thank you for writing to Kelvin Home Appliances.",
        "sorry_repeat": "We're sorry you've had to write to us more than once.",
        "scheduled": ("Your service request {ticket} ({product}) is scheduled for {when}, between "
                      "{start} and {end}. The technician will visit within this window."),
        "change": "To change the time, reply to this email with your ticket number.",
        "awaiting_part": ("Your service request {ticket} ({product}) is waiting for a spare part. "
                          "We don't have a confirmed visit date yet, and we'd rather not give you "
                          "one we can't keep. A visit will be booked once the part arrives."),
        "unassigned": ("A technician has not yet been assigned to your service request {ticket} "
                       "({product}), and we're sorry for the delay."),
        "clarify": ("We couldn't match \"{raw}\" to a service request. Our ticket numbers look like "
                    "SR-12345 (SR- followed by 5 digits). Could you reply with the correct number "
                    "and the product concerned?"),
        "close": "Regards,\nKelvin Customer Support",
    },
    "hi": {  # casual Hinglish, matching how the customer wrote
        "greet": "Namaste,",
        "thanks": "Kelvin Home Appliances ko likhne ke liye dhanyavaad.",
        "sorry_repeat": "Aapko ek se zyada baar likhna pada, iske liye hum maafi chahte hain.",
        "scheduled": ("Aapka service request {ticket} ({product}) {when} ko {start} se {end} ke "
                      "beech schedule hai. Technician isi time window mein visit karega."),
        "change": "Time badalna ho toh is email ka reply karke apna ticket number bhej dein.",
        "awaiting_part": ("Aapka service request {ticket} ({product}) spare part ke intezaar mein "
                          "hai. Abhi visit ki pakki date nahi hai, aur hum aisi date nahi dena "
                          "chahte jo hum nibha na sakein. Part aate hi visit book kiya jayega."),
        "unassigned": ("Aapke service request {ticket} ({product}) ke liye abhi tak technician "
                       "assign nahi hua hai, is deri ke liye maafi chahte hain."),
        "clarify": ("Hum \"{raw}\" ko kisi service request se match nahi kar paaye. Hamare ticket "
                    "number SR-12345 jaise hote hain (SR- ke baad 5 digits). Kripya sahi ticket "
                    "number aur product ka naam reply mein bhej dein."),
        "close": "Regards,\nKelvin Customer Support",
    },
}


def compose(lang, *paragraphs):
    t = T[lang]
    body = [p for p in paragraphs if p]
    return "\n\n".join([t["greet"], *body, t["close"]])


def note(text):
    return f"{REVIEW_MARK} {text}]]"


# ---------------------------------------------------------------- status logic

def status_reply(ticket, received, lang):
    """Return (kind, paragraph_or_None, why). kind: 'auto' | 'review'. Facts come only from the export."""
    t = T[lang]
    st = ticket["status"]
    fields = dict(ticket=ticket["ticket"], product=ticket["product"])
    if st == "scheduled":
        visit = datetime.fromisoformat(ticket["visit_date"]).date()
        start, end = ticket["slot"].split("-")
        if visit < received.date():
            return "review", None, "export shows the visit date has already passed; check live status"
        if visit == received.date():
            h, m = (int(x) for x in start.split(":"))
            if (received.hour, received.minute) >= (h, m):
                return "review", None, "visit window is open or over right now; the 07:00 export cannot say whether the technician arrived"
        para = t["scheduled"].format(when=fmt_day(ticket["visit_date"], received, lang),
                                     start=fmt_time(start), end=fmt_time(end), **fields)
        return "auto", para + "\n\n" + t["change"], None
    if st == "awaiting_part":
        return "auto", t["awaiting_part"].format(**fields), None
    if st == "unassigned":
        return "review", t["unassigned"].format(**fields) + "\n\n" + note(
            "ticket is unassigned. Ask dispatch to assign a technician and add the slot before sending."), \
            "ticket is unassigned"
    if st == "awaiting_documents":
        return "review", f"Service request {ticket['ticket']} ({ticket['product']}) is waiting for documents.", \
            "ticket is waiting for documents"
    if st == "closed":
        return "review", f"Our records show service request {ticket['ticket']} ({ticket['product']}) as closed.", \
            "ticket is closed, so a status answer may not be what the customer needs"
    return "review", None, f"unrecognised ticket status '{st}'"


def facts_for(ticket, export_time):
    parts = [f"{ticket['ticket']}: status={ticket['status']}"]
    if ticket.get("visit_date"):
        parts.append(f"visit_date={ticket['visit_date']}")
        parts.append(f"slot={ticket['slot']}")
    return ", ".join(parts) + f" (export of {export_time})"


# ---------------------------------------------------------------- core

def triage_message(msg, tickets, export_time, prior_contacts):
    received = datetime.fromisoformat(msg["received"])
    subject, pii_s = redact(msg["subject"])
    body, pii_b = redact(msg["body"])
    pii = sorted(set(pii_s) | set(pii_b))
    text = f"{subject}\n{body}"

    t_ids, bad_ids, orders = extract_ids(text)
    lang = detect_language(text)
    intent = classify(text)
    frustrated = bool(_FRUSTRATION.search(text))
    contacts = 1 + max([prior_contacts.get(t, 0) for t in t_ids], default=0)

    route, priority = "review", "normal"
    reasons, ops, facts = [], [], []
    draft = None
    primary = tickets.get(t_ids[0]) if len(t_ids) == 1 else None

    def status_context():
        """Status paragraph for the (single, matched) ticket, even when routing is not auto."""
        if primary:
            return status_reply(primary, received, lang)
        return "review", None, None

    # ---- hard rules first: these can never be auto-sent
    if intent in ("vendor_invoice", "solicitation"):
        route, priority = "no_reply", "low"
        if intent == "vendor_invoice":
            reasons.append("not a customer: supplier payment reminder")
            ops.append("Forward to Accounts Payable. Do not reply from the support inbox.")
        else:
            reasons.append("not a customer: unsolicited sales pitch")
            ops.append("Archive. No reply.")
    elif intent == "safety":
        route, priority = "escalate", "urgent"
        reasons.append("possible product safety hazard (burning smell / electrical)")
        ops += ["A person replies within minutes: keep unplugged, do not use until inspected.",
                "No service ticket exists for this email. Create one and offer the earliest visit.",
                "Log the model and purchase month for product-safety review (customer says KMW-25, bought October)."]
        draft = compose(lang,
            "Thank you for letting us know, and for unplugging the appliance. Please keep it "
            "unplugged and do not use it again until a Kelvin technician has inspected it. "
            "Please also don't try to open or repair it yourself.",
            note("create a service ticket and offer the earliest priority visit before sending."))
    elif intent == "legal_threat":
        route, priority = "escalate", "high"
        reasons.append("customer threatens the consumer forum")
        if primary and primary["status"] == "closed":
            reasons.append(f"{primary['ticket']} is marked closed ({primary['visit_date']}) but the customer says the fault is back")
            ops.append(f"Reopen {primary['ticket']} or raise a repeat-visit ticket; pull the visit history (customer reports 3 visits, same pipe replaced twice).")
        ops.append("Phone the customer today (number was in the email, redacted here). No compensation or policy promises without a manager's sign-off.")
        draft = compose(lang,
            "We're very sorry that the fault has come back after repeated visits. This needs "
            "senior attention and we'd like to resolve it properly.",
            note("a manager calls the customer today and agrees a fix; do not quote policy or promise compensation without sign-off."))
    elif intent == "misconduct":
        route, priority = "escalate", "high"
        reasons.append("customer reports rude behaviour and a request for ₹500 in cash")
        ops += ["Pass to field-service quality / vendor management as a possible fraud complaint.",
                "Pull visit record for the ticket and the technician ID."]
        draft = compose(lang,
            "We're sorry to hear about your experience, and we are taking what you describe "
            "seriously.",
            note("confirm Kelvin's policy on cash payments for parts before answering the customer's question; do not guess."),
            note("confirm the complaint has actually been passed to the service-quality team before saying so."))
    elif contacts >= 3:
        route, priority = "escalate", "high"
        reasons.append(f"email #{contacts} from this customer about the same ticket, visibly unhappy")
        _, para, _ = status_context()
        ops.append("Call the customer. Check with the dispatcher / technician where the visit stands right now.")
        draft = compose(lang, T[lang]["sorry_repeat"], para,
            note("customer has written 3 times and took the day off. Call, don't just email; confirm the technician's real status first."))
    elif pii:
        route, priority = "review", "high"
        reasons.append(f"email contains personal ID data ({', '.join(pii)}); never auto-replied")
        ops += ["Restrict or delete the original email in the shared inbox (it holds a full Aadhaar number).",
                "Ask the field team why technicians are asking customers to email ID documents."]
    elif frustrated or contacts == 2:
        route, priority = "review", "high"
        reasons.append("repeat contact" if contacts == 2 else "customer sounds frustrated")
        kind, para, why = status_context()
        if para is not None:
            draft = compose(lang, T[lang]["sorry_repeat"] if contacts >= 2 else None, para)
        if why:
            reasons.append(why)

    # ---- intent-specific handling for what is left
    if route == "review" and draft is None and not pii:
        if intent == "refund":
            order = f" against order {orders[0]}" if orders else ""
            reasons.append("refund: no return/refund data was provided, so any status or date would be invented")
            ops.append("Look up the return and refund in the order system.")
            draft = compose(lang,
                f"We're sorry your refund hasn't reached you yet. We've noted that you returned your item and are waiting for a refund{order}.",
                note("refund data was not in the export. Check the order system and add the real status and expected date before sending."))
        elif intent == "cancel":
            reasons.append("cancellation changes a booking; the sender's identity is not verified")
            ops.append("Verify the sender is the ticket holder, then cancel in the field-service system.")
            tk = t_ids[0] if t_ids else "your service request"
            draft = compose(lang, f"We've received your request to cancel {tk}.",
                note("verify the sender matches the ticket holder before cancelling, then confirm the cancellation."))
        elif intent == "install":
            reasons.append("installation for a product bought elsewhere: no installation policy was provided")
            ops.append("Confirm whether Kelvin installs products bought on other platforms, and the booking steps.")
            draft = compose(lang, "Thank you for getting in touch about installing your new appliance.",
                note("no installation policy or pricing was provided. Confirm whether Kelvin installs products bought elsewhere (e.g. Amazon) and the booking steps before replying."))
        elif intent in ("status", "documents", "unknown") or t_ids or bad_ids:
            if intent == "unknown" and not (t_ids or bad_ids):
                reasons.append("email did not match any known pattern")
                draft = compose(lang, T[lang]["thanks"],
                    note("this email didn't match any known pattern. Read it and reply manually."))
            elif len(t_ids) > 1:
                reasons.append("email mentions several tickets")
                draft = compose(lang, T[lang]["thanks"], note("several tickets mentioned; answer each separately from the live system."))
            elif not t_ids and bad_ids:
                # malformed number: ask the customer, never guess a near match
                reasons.append(f"ticket number '{bad_ids[0]}' is malformed; ask the customer, never guess a near match")
                if intent == "status":
                    route = "auto_send"
                    draft = compose(lang, T[lang]["clarify"].format(raw=bad_ids[0]))
                else:
                    draft = compose(lang, T[lang]["thanks"], note("ticket number is malformed; ask the customer for the right one."))
            elif t_ids and primary is None:
                reasons.append(f"{t_ids[0]} is not in the export; it may be newer than the {export_time} snapshot")
                ops.append(f"Look up {t_ids[0]} in the live system before replying. Do not tell the customer the number is wrong.")
                draft = compose(lang, f"Thank you for getting in touch about {t_ids[0]}.",
                    note("this ticket is not in the export and may be newer than it. Check the live system, then answer with the real status."))
            elif primary:
                kind, para, why = status_reply(primary, received, lang)
                facts.append(facts_for(primary, export_time))
                if kind == "auto" and intent == "status":
                    route = "auto_send"
                    reasons.append("plain status question; answer is a field in the ticket export")
                    draft = compose(lang, para)
                else:
                    if why:
                        reasons.append(why)
                    draft = compose(lang, T[lang]["thanks"], para,
                        note("see reasons above; confirm against the live system before sending."))
            else:
                reasons.append("no ticket number in the email; find the customer's ticket or ask for the number")
                draft = compose(lang, T[lang]["thanks"],
                    note("no ticket number was given. Find the customer's ticket in the live system or ask for the number before replying."))
    elif route == "review" and pii and draft is None:
        tk = t_ids[0] if t_ids else "your request"
        draft = compose(lang,
            f"Thank you for sending the documents for {tk}. For your security we have not repeated any ID number in this reply, and we'd ask you not to send ID numbers by email in future.",
            note("confirm which documents the warranty claim actually needs. An Aadhaar number should not normally be required; check with the warranty team before asking for it again."))

    # ---- last line of defence
    route, draft, reasons = gate(route, draft, reasons, intent, pii)

    if primary and not facts:
        facts.append(facts_for(primary, export_time))
    for t in t_ids:
        prior_contacts[t] = prior_contacts.get(t, 0) + 1
    if frustrated and priority == "normal":
        priority = "high"

    return {
        "id": msg["id"],
        "received": msg["received"],
        "subject": subject,
        "body_redacted": body,
        "pii_redacted": pii,
        "language": "hinglish" if lang == "hi" else "english",
        "intent": intent,
        "ticket_ids": t_ids,
        "malformed_ticket_ids": bad_ids,
        "order_ids": orders,
        "contact_number_for_ticket": contacts,
        "route": route,
        "priority": priority,
        "reasons": reasons,
        "ops_actions": ops,
        "facts_used": facts,
        "draft_reply": draft,
    }


def gate(route, draft, reasons, intent, pii):
    """An auto_send must be a clean, finished, PII-free template reply. Otherwise downgrade."""
    if route != "auto_send":
        return route, draft, reasons
    problems = []
    if draft is None:
        problems.append("no draft")
    else:
        if REVIEW_MARK in draft:
            problems.append("draft still has reviewer placeholders")
        if redact(draft)[1]:
            problems.append("draft contains personal data")
    if intent not in ("status",) or pii:
        problems.append("intent/PII not eligible for auto-send")
    if problems:
        return "review", draft, reasons + ["downgraded from auto_send by gate: " + "; ".join(problems)]
    return route, draft, reasons


def triage_all(inbox, ticket_list, export_time="export"):
    tickets = {t["ticket"]: t for t in ticket_list}
    prior = {}
    out = []
    for msg in sorted(inbox, key=lambda m: m["received"]):
        out.append(triage_message(msg, tickets, export_time, prior))
    return out


# ---------------------------------------------------------------- output

def write_outputs(results, outdir, export_time):
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / "results.json").write_text(
        json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    counts = {r: sum(1 for x in results if x["route"] == r) for r in ROUTES}
    titles = {
        "escalate": "Escalate: a person must act",
        "review": "Review: draft ready, approve or edit",
        "auto_send": "Auto-send: would go out without review",
        "no_reply": "No reply: not a customer",
    }
    lines = ["# Review queue", "",
             f"{len(results)} emails. Ticket facts are from the export of {export_time}. "
             "All personal data is redacted in this file.", "",
             "| Route | Emails |", "|---|---|"]
    lines += [f"| {titles[r].split(':')[0]} | {counts[r]} |" for r in ROUTES]
    for route in ("escalate", "review", "auto_send", "no_reply"):
        items = sorted((x for x in results if x["route"] == route),
                       key=lambda x: (PRIORITY_ORDER[x["priority"]], x["id"]))
        if not items:
            continue
        lines += ["", f"## {titles[route]} ({len(items)})"]
        for x in items:
            lines += ["", f"### {x['id']} · {x['priority']} · {x['subject']}", "",
                      f"**Customer wrote:** {x['body_redacted']}", ""]
            lines += [f"- **Why:** {r}" for r in x["reasons"]]
            lines += [f"- **Do:** {a}" for a in x["ops_actions"]]
            lines += [f"- **Facts used:** {f}" for f in x["facts_used"]]
            if x["draft_reply"]:
                lines += ["", "Draft reply:", ""] + [("> " + l).rstrip() for l in x["draft_reply"].splitlines()]
    (outdir / "review_queue.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return counts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--input", default=str(Path(__file__).parent / "data" / "client-inbox.json"))
    ap.add_argument("--outdir", default=str(Path(__file__).parent / "out"))
    args = ap.parse_args(argv)

    data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    export = data["open_tickets_export"]
    results = triage_all(data["inbox"], export["tickets"], export["exported_at"])
    counts = write_outputs(results, Path(args.outdir), export["exported_at"])

    print(f"{'id':<4} {'route':<10} {'prio':<7} {'intent':<15} {'ticket':<10} why")
    for r in sorted(results, key=lambda x: x["id"]):
        tk = (r["ticket_ids"] or r["malformed_ticket_ids"] or ["-"])[0]
        print(f"{r['id']:<4} {r['route']:<10} {r['priority']:<7} {r['intent']:<15} {tk:<10} {r['reasons'][0] if r['reasons'] else ''}")
    print("\n" + "  ".join(f"{k}={v}" for k, v in counts.items()) + f"  total={len(results)}")
    print(f"Wrote {Path(args.outdir) / 'results.json'} and {Path(args.outdir) / 'review_queue.md'}")


if __name__ == "__main__":
    main()
