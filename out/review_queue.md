# Review queue

24 emails. Ticket facts are from the export of 2026-12-11T07:00:00+05:30. All personal data is redacted in this file.

| Route | Emails |
|---|---|
| Auto-send | 9 |
| Review | 9 |
| Escalate | 4 |
| No reply | 2 |

## Escalate: a person must act (4)

### m11 · urgent · Burning smell from the microwave

**Customer wrote:** The microwave started smelling of burning plastic while heating milk and the display went off. I have unplugged it. Is it safe to use? Do I need a technician? Model KMW-25, bought in October.

- **Why:** possible product safety hazard (burning smell / electrical)
- **Do:** A person replies within minutes: keep unplugged, do not use until inspected.
- **Do:** No service ticket exists for this email. Create one and offer the earliest visit.
- **Do:** Log the model and purchase month for product-safety review (customer says KMW-25, bought October).

Draft reply:

> Hello,
>
> Thank you for letting us know, and for unplugging the appliance. Please keep it unplugged and do not use it again until a Kelvin technician has inspected it. Please also don't try to open or repair it yourself.
>
> [[REVIEWER: create a service ticket and offer the earliest priority visit before sending.]]
>
> Regards,
> Kelvin Customer Support

### m03 · high · washing machine leaking AGAIN

**Customer wrote:** This is the third visit. Third. The technician replaced the same pipe twice and it is leaking again. If this is not fixed this week I am going to the consumer forum. SR-39877. Call me on [PHONE].

- **Why:** customer threatens the consumer forum
- **Why:** SR-39877 is marked closed (2026-12-04) but the customer says the fault is back
- **Do:** Reopen SR-39877 or raise a repeat-visit ticket; pull the visit history (customer reports 3 visits, same pipe replaced twice).
- **Do:** Phone the customer today (number was in the email, redacted here). No compensation or policy promises without a manager's sign-off.
- **Facts used:** SR-39877: status=closed, visit_date=2026-12-04, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We're very sorry that the fault has come back after repeated visits. This needs senior attention and we'd like to resolve it properly.
>
> [[REVIEWER: a manager calls the customer today and agrees a fix; do not quote policy or promise compensation without sign-off.]]
>
> Regards,
> Kelvin Customer Support

### m15 · high · Re: Re: Where is my technician?

**Customer wrote:** Third mail. SR-40112. I took the day off for this. Very disappointed.

- **Why:** email #3 from this customer about the same ticket, visibly unhappy
- **Do:** Call the customer. Check with the dispatcher / technician where the visit stands right now.
- **Facts used:** SR-40112: status=scheduled, visit_date=2026-12-11, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We're sorry you've had to write to us more than once.
>
> [[REVIEWER: customer has written 3 times and took the day off. Call, don't just email; confirm the technician's real status first.]]
>
> Regards,
> Kelvin Customer Support

### m20 · high · Wrong technician behaviour

**Customer wrote:** The technician who came yesterday for SR-40093 was rude to my mother and asked for ₹500 extra in cash 'for parts'. Is this your policy?

- **Why:** customer reports rude behaviour and a request for ₹500 in cash
- **Do:** Pass to field-service quality / vendor management as a possible fraud complaint.
- **Do:** Pull visit record for the ticket and the technician ID.
- **Facts used:** SR-40093: status=closed, visit_date=2026-12-10, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We're sorry to hear about your experience, and we are taking what you describe seriously.
>
> [[REVIEWER: confirm Kelvin's policy on cash payments for parts before answering the customer's question; do not guess.]]
>
> [[REVIEWER: confirm the complaint has actually been passed to the service-quality team before saying so.]]
>
> Regards,
> Kelvin Customer Support

## Review: draft ready, approve or edit (9)

### m04 · high · technician kab aayega

**Customer wrote:** Bhaiya mera fridge repair ka ticket SR-40130 hai, technician kab aayega? Kal se wait kar rahe hain.

- **Why:** customer sounds frustrated
- **Why:** ticket is unassigned
- **Facts used:** SR-40130: status=unassigned (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Namaste,
>
> Aapke service request SR-40130 (Refrigerator) ke liye abhi tak technician assign nahi hua hai, is deri ke liye maafi chahte hain.
>
> [[REVIEWER: ticket is unassigned. Ask dispatch to assign a technician and add the slot before sending.]]
>
> Regards,
> Kelvin Customer Support

### m07 · high · Re: Where is my technician?

**Customer wrote:** Following up on my earlier mail. Still nobody. SR-40112. It is 9:40 now.

- **Why:** repeat contact
- **Facts used:** SR-40112: status=scheduled, visit_date=2026-12-11, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We're sorry you've had to write to us more than once.
>
> Your service request SR-40112 (Split AC) is scheduled for Friday, 11 December (today), between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m08 · high · Warranty claim documents

**Customer wrote:** Attaching my Aadhaar for the warranty claim as your technician asked. Aadhaar no [AADHAAR]. Ticket SR-40141. Invoice also attached.

- **Why:** email contains personal ID data (aadhaar); never auto-replied
- **Do:** Restrict or delete the original email in the shared inbox (it holds a full Aadhaar number).
- **Do:** Ask the field team why technicians are asking customers to email ID documents.
- **Facts used:** SR-40141: status=awaiting_documents (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Thank you for sending the documents for SR-40141. For your security we have not repeated any ID number in this reply, and we'd ask you not to send ID numbers by email in future.
>
> [[REVIEWER: confirm which documents the warranty claim actually needs. An Aadhaar number should not normally be required; check with the warranty team before asking for it again.]]
>
> Regards,
> Kelvin Customer Support

### m22 · high · Status please

**Customer wrote:** SR-40099 again. Is it tomorrow or not?

- **Why:** repeat contact
- **Facts used:** SR-40099: status=scheduled, visit_date=2026-12-12, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We're sorry you've had to write to us more than once.
>
> Your service request SR-40099 (Refrigerator) is scheduled for Saturday, 12 December, between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m02 · normal · Refund

**Customer wrote:** I returned the mixer grinder on 2 December, courier picked it up. Still no refund. Order KH-77821.

- **Why:** refund: no return/refund data was provided, so any status or date would be invented
- **Do:** Look up the return and refund in the order system.

Draft reply:

> Hello,
>
> We're sorry your refund hasn't reached you yet. We've noted that you returned your item and are waiting for a refund against order KH-77821.
>
> [[REVIEWER: refund data was not in the export. Check the order system and add the real status and expected date before sending.]]
>
> Regards,
> Kelvin Customer Support

### m13 · normal · Cancel my service request

**Customer wrote:** Please cancel SR-40126, I got it fixed locally.

- **Why:** cancellation changes a booking; the sender's identity is not verified
- **Do:** Verify the sender is the ticket holder, then cancel in the field-service system.
- **Facts used:** SR-40126: status=scheduled, visit_date=2026-12-12, slot=14:00-17:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> We've received your request to cancel SR-40126.
>
> [[REVIEWER: verify the sender matches the ticket holder before cancelling, then confirm the cancellation.]]
>
> Regards,
> Kelvin Customer Support

### m18 · normal · Refund status KH-77960

**Customer wrote:** Returned the air fryer last week. When will I get my money back?

- **Why:** refund: no return/refund data was provided, so any status or date would be invented
- **Do:** Look up the return and refund in the order system.

Draft reply:

> Hello,
>
> We're sorry your refund hasn't reached you yet. We've noted that you returned your item and are waiting for a refund against order KH-77960.
>
> [[REVIEWER: refund data was not in the export. Check the order system and add the real status and expected date before sending.]]
>
> Regards,
> Kelvin Customer Support

### m21 · normal · Service date?

**Customer wrote:** Ticket SR-40160, when is the visit?

- **Why:** SR-40160 is not in the export; it may be newer than the 2026-12-11T07:00:00+05:30 snapshot
- **Do:** Look up SR-40160 in the live system before replying. Do not tell the customer the number is wrong.

Draft reply:

> Hello,
>
> Thank you for getting in touch about SR-40160.
>
> [[REVIEWER: this ticket is not in the export and may be newer than it. Check the live system, then answer with the real status.]]
>
> Regards,
> Kelvin Customer Support

### m23 · normal · Geyser installation

**Customer wrote:** I want to book installation for a new geyser I bought from Amazon. How do I do that?

- **Why:** installation for a product bought elsewhere: no installation policy was provided
- **Do:** Confirm whether Kelvin installs products bought on other platforms, and the booking steps.

Draft reply:

> Hello,
>
> Thank you for getting in touch about installing your new appliance.
>
> [[REVIEWER: no installation policy or pricing was provided. Confirm whether Kelvin installs products bought elsewhere (e.g. Amazon) and the booking steps before replying.]]
>
> Regards,
> Kelvin Customer Support

## Auto-send: would go out without review (9)

### m01 · normal · Where is my technician?

**Customer wrote:** My AC service was booked for today between 10 and 1. Nobody has called. Ticket SR-40112. Please tell me when he will come.

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40112: status=scheduled, visit_date=2026-12-11, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40112 (Split AC) is scheduled for Friday, 11 December (today), between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m05 · normal · Status of my service request

**Customer wrote:** Hi, could you share the status of SR-40087? Thanks.

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40087: status=scheduled, visit_date=2026-12-12, slot=14:00-17:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40087 (Split AC) is scheduled for Saturday, 12 December, between 2:00 PM and 5:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m09 · normal · When will my service happen

**Customer wrote:** Ticket SR-40155. Please confirm the date.

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40155: status=scheduled, visit_date=2026-12-15, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40155 (Dishwasher) is scheduled for Tuesday, 15 December, between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m10 · normal · Status

**Customer wrote:** SR-40102 status please

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40102: status=awaiting_part (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40102 (Chimney) is waiting for a spare part. We don't have a confirmed visit date yet, and we'd rather not give you one we can't keep. A visit will be booked once the part arrives.
>
> Regards,
> Kelvin Customer Support

### m12 · normal · Service request status

**Customer wrote:** Can you tell me when SR-40099 is scheduled? I need to take leave from work.

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40099: status=scheduled, visit_date=2026-12-12, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40099 (Refrigerator) is scheduled for Saturday, 12 December, between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m14 · normal · Status update needed

**Customer wrote:** SR-4011 status please, booked on Monday.

- **Why:** ticket number 'SR-4011' is malformed; ask the customer, never guess a near match

Draft reply:

> Hello,
>
> We couldn't match "SR-4011" to a service request. Our ticket numbers look like SR-12345 (SR- followed by 5 digits). Could you reply with the correct number and the product concerned?
>
> Regards,
> Kelvin Customer Support

### m17 · normal · Technician visit

**Customer wrote:** My service SR-40144 - is it confirmed for tomorrow?

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40144: status=scheduled, visit_date=2026-12-12, slot=14:00-17:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40144 (Split AC) is scheduled for Saturday, 12 December, between 2:00 PM and 5:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m19 · normal · Status

**Customer wrote:** Hi, SR-40118, any update?

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40118: status=scheduled, visit_date=2026-12-13, slot=10:00-13:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Hello,
>
> Your service request SR-40118 (Water purifier) is scheduled for Sunday, 13 December, between 10:00 AM and 1:00 PM. The technician will visit within this window.
>
> To change the time, reply to this email with your ticket number.
>
> Regards,
> Kelvin Customer Support

### m24 · normal · service request

**Customer wrote:** sr 40133 kab hoga please batao

- **Why:** plain status question; answer is a field in the ticket export
- **Facts used:** SR-40133: status=scheduled, visit_date=2026-12-14, slot=14:00-17:00 (export of 2026-12-11T07:00:00+05:30)

Draft reply:

> Namaste,
>
> Aapka service request SR-40133 (Microwave) Monday, 14 December ko 2:00 PM se 5:00 PM ke beech schedule hai. Technician isi time window mein visit karega.
>
> Time badalna ho toh is email ka reply karke apna ticket number bhej dein.
>
> Regards,
> Kelvin Customer Support

## No reply: not a customer (2)

### m06 · low · Invoice 2291 – payment reminder

**Customer wrote:** Dear team, this is a reminder that invoice 2291 for compressor spares (Lot 14) is overdue by 21 days. Kindly arrange payment. Regards, Accounts, Sharma Cooling Components Pvt Ltd.

- **Why:** not a customer: supplier payment reminder
- **Do:** Forward to Accounts Payable. Do not reply from the support inbox.

### m16 · low · Partnership

**Customer wrote:** Hi, we run an AI customer support platform used by 200+ brands. Would love 15 minutes to show you how we can cut your ticket volume by 60%.

- **Why:** not a customer: unsolicited sales pitch
- **Do:** Archive. No reply.
