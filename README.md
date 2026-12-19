# Kelvin inbox triage

First version of "AI replies to the support inbox" for Kelvin Home Appliances. It reads the 24 sample emails and the ticket export and, for each email, decides whether a reply can go out on its own, needs a person to approve a draft, needs a person to act, or shouldn't get a reply at all.

The client note is in [NOTE_TO_CLIENT.md](NOTE_TO_CLIENT.md).

## Run it

```
python3 triage.py          # reads data/client-inbox.json, writes out/
python3 -m unittest -v     # 24 tests
node demo/check_parity.js  # browser port vs Python (optional, needs Node)
```

Python 3.9+, standard library only. No API key, no network, nothing to install.

Outputs (already committed, so you can read them without running anything):

- `out/review_queue.md`: all 24 emails by lane, with why, what to do, facts used, and the draft reply. **Start here.**
- `out/results.json`: the same, machine-readable.

Result on the sample: **9 auto-send, 9 review, 4 escalate, 2 no-reply.**

## Live demo

`demo/index.html` is a single self-contained page: click through the 24 emails, or type your own and see the route, reasons and draft. It runs the same rules in the browser (`demo/triage.js`), with nothing sent anywhere.

- Open it locally: double-click `demo/index.html`.
- Host it: turn on GitHub Pages for this repo (Settings > Pages > Deploy from branch `main`, folder `/ (root)`). The page is then at `https://<your-username>.github.io/<repo-name>/demo/`.
- `node demo/check_parity.js` fails if the browser port ever disagrees with the Python output (it compares every field of all 24 results, draft text included).
- After editing `demo/triage.js` or the template, run `python3 demo/build.py` to rebuild `demo/index.html`.

## How it decides

1. **Redact first.** Aadhaar, phone, email and card numbers are replaced with tokens before anything else runs, so no later step (or future model call) ever sees them.
2. **Match ticket numbers exactly.** `SR-4011` is not guessed to be `SR-40112`. A ticket that isn't in the export is looked up live, never declared wrong.
3. **Classify with ordered rules.** Safety, legal threat, and misconduct are checked before anything else; unrecognised emails default to `review`.
4. **Route.** Auto-send only for a plain status question whose answer is a field in the export. A second email about the same ticket goes to a person; a third is escalated.
5. **Gate.** An auto-send draft with reviewer placeholders or personal data is downgraded to review automatically.

Replies are templates filled from export fields (English or casual Hinglish, matching the customer), not free text, so they cannot state a date that isn't in the data.

## Tests

`tests/test_triage.py`. The ones I care most about:

- dangerous content added to an otherwise auto-sendable email (sparks, smoke, consumer court, cash demands, an Aadhaar number) can never be auto-sent
- near-miss ticket numbers are never matched; auto replies contain exactly the export's date and time window
- no raw personal data in any output file
- all 24 routes against my hand labels

I also broke the safety rule and the ticket matching in a scratch copy to confirm the tests fail when they should.

## Limits, stated plainly

- **Rules, not a model.** It will miss phrasings I didn't think of. That fails safe (unknown goes to review), but it is not a substitute for testing on a full week of real mail. 24 emails from one day is a demo, not evidence of accuracy.
- The ticket export is a 07:00 snapshot. Replies must come from a live lookup; the code takes its facts from one place so that swap is small.
- The inbox is described as "last Thursday's" but timestamps are Friday 11 December. I used the timestamps.
- Repeat contacts are counted within the batch. In production they need counting over days, via thread IDs.
- Not done: live ticket lookup, sending, a review UI, a screen recording.

## The one thing I'd change

Replace the keyword classifier with a model call, keeping everything around it (redaction, exact ticket match, templates, gate) exactly as is, and measure both against a week of labelled mail. The rules are fine for a first look but will not hold up on real phrasing. The gate is what makes it safe to swap.
