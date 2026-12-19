**Subject: Inbox automation: first version, and what I'd change about the plan**

Hi,

I've run Friday 11 December's 24 emails through a first version. Everything is in `out/review_queue.md`.

**What it does.** It reads each email, removes personal data, matches ticket numbers exactly against your export, and sorts the email into one of four lanes:

- **9 answered automatically.** Plain "when is my technician coming?" questions, answered straight from the ticket record.
- **9 drafted for a person to approve.** Refunds, a cancellation, a repeat email, an ID document, an unknown ticket.
- **4 escalated.** A burning-smelling microwave, a consumer-forum threat, a technician allegedly asking for ₹500 cash, and a customer on their third email.
- **2 not replied to.** A supplier's payment reminder (for Accounts) and a sales pitch.

**Where I'd push back**

1. **Not every email should get an automatic reply.** 15 of the 24 shouldn't go out without a person. A model asked "is the microwave safe?" might say yes. Asked about a refund, it will invent a date, because your data has no refund information. And two emails weren't from customers at all.
2. **"Send it all to the model."** One customer emailed a full Aadhaar number. I strip that before anything else, and send only the one matching ticket row, never the whole export. Please also ask why technicians are asking customers to email ID documents.
3. **Live by Monday.** I'd go live in draft mode: your team sees every reply, nothing sends. Once they agree with the status drafts for a week, switch those on automatically and leave the rest with people.
4. **"Everything is in there."** It isn't. The ticket export is a 7 am snapshot, so replies need a live lookup. Missing entirely: order and refund data, your returns policy, your installation policy, and who handles escalations.

**What your data already shows.** SR-40130 (fridge) is unassigned and the customer has waited since yesterday. SR-39877 is marked closed, but the customer says the leak is back for the third time. A customer wrote three times on the day of the visit.

**Next.** (1) Read-only live ticket lookup. (2) One full week of real emails through draft mode, with your team marking each draft right or wrong. (3) Add a language model for wording and unusual phrasing, behind the same safety checks. (4) You send me the refund data and policies.

**Scale and cost.** 1,800 emails a week is about 260 a day, which is not a technical load. A model would cost single-digit dollars a week on my rough estimate (about 1.7 million tokens); I'd confirm that against current prices. The real saving is people's time. On this sample, about 975 of 1,800 weekly emails (review plus escalate) still need a person, but they arrive sorted, prioritised and pre-drafted. Treat that figure with caution: it comes from one day of 24 emails.

**Limits.** This version uses rules, not a model, so it will miss unusual phrasing. When unsure it sends the email to a person, but I haven't yet tested it on a full week.
