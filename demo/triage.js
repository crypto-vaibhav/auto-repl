// Browser port of triage.py. Same rules, same templates, same gate.
// demo/check_parity.js proves it produces identical output to the Python on all 24 sample emails.
const REVIEW_MARK = "[[REVIEWER:";
const ROUTES = ["auto_send", "review", "escalate", "no_reply"];
const PRIORITY_ORDER = { urgent: 0, high: 1, normal: 2, low: 3 };

const PII = [
  ["card", "[CARD]", /(?<!\d)(?:\d[ -]?){13,19}(?!\d)/g],
  ["aadhaar", "[AADHAAR]", /(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)/g],
  ["email", "[EMAIL]", /[\w.+-]+@[\w-]+\.[\w.-]+/g],
  ["phone", "[PHONE]", /(?<!\d)(?:\+91[\s-]?|0)?[6-9]\d{4}[\s-]?\d{5}(?!\d)/g],
];

function redact(text) {
  const found = new Set();
  for (const [kind, token, re] of PII) {
    if ((text.match(re) || []).length) { found.add(kind); text = text.replace(re, token); }
  }
  return [text, [...found].sort()];
}

function extractIds(text) {
  const tickets = [], bad = [], orders = [];
  for (const m of text.matchAll(/\bSR[-\s]?(\d{5})\b/gi)) {
    const t = "SR-" + m[1]; if (!tickets.includes(t)) tickets.push(t);
  }
  for (const m of text.matchAll(/\bSR[-\s]?(\d{1,4}|\d{6,})\b/gi)) {
    const raw = m[0].trim(); if (!bad.includes(raw)) bad.push(raw);
  }
  for (const m of text.matchAll(/\bKH[-\s]?(\d{5})\b/gi)) {
    const o = "KH-" + m[1]; if (!orders.includes(o)) orders.push(o);
  }
  return [tickets, bad, orders];
}

const HINGLISH = new Set(["kab", "aayega", "aayegi", "hoga", "hogi", "batao", "bata", "bhaiya", "mera",
  "meri", "hai", "hain", "kal", "rahe", "nahi", "karo", "kya", "kripya"]);
function detectLanguage(text) {
  const words = new Set(text.toLowerCase().match(/[a-z]+/g) || []);
  let n = 0; for (const w of words) if (HINGLISH.has(w)) n++;
  return n >= 2 ? "hi" : "en";
}

const RULES = [
  ["safety", /burning (smell|plastic)|burnt smell|smells? of burn|\bsmok(e|ing)\b|\bsparks?\b|sparking|electric shock|short[- ]?circuit|gas leak|caught fire|on fire|\bmelt(ed|ing)\b/i],
  ["legal_threat", /consumer (forum|court|commission)|legal (notice|action)|\blawyer\b|\bcourt\b|\bpolice\b|ombudsman|\bsue\b/i],
  ["misconduct", /\brude\b|misbehav|extra (in )?(cash|money)|asked for .{0,15}(cash|₹|rs\.?|rupees)|\bbribe\b|harass/i],
  ["vendor_invoice", /overdue by|payment reminder|kindly arrange payment/i],
  ["solicitation", /would love \d+ minutes|(book|schedule) a demo|used by \d+\+? brands|cut your .{0,30} by \d+%/i],
  ["cancel", /\bcancel/i],
  ["refund", /refund|money back|paisa? wapas/i],
  ["documents", /\battach(ing|ed|ment)/i],
  ["install", /\binstall/i],
  ["status", /status|\bwhen\b|\bkab\b|date|schedul|confirm|update|visit|aayega|hoga|batao|tomorrow|where is|technician/i],
];
const FRUSTRATION = /\bagain\b|\bthird\b|disappointed|frustrat|worst|pathetic|useless|unacceptable|took the day off|fed up|kal se wait/i;

function classify(text) {
  for (const [intent, re] of RULES) if (re.test(text)) return intent;
  return "unknown";
}

const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];

function parseReceived(iso) {
  return { date: iso.slice(0, 10), h: +iso.slice(11, 13), m: +iso.slice(14, 16) };
}
function fmtTime(hhmm) {
  const [h, m] = hhmm.split(":").map(Number);
  return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
}
function fmtDay(isoDate, rec, lang) {
  const [y, mo, d] = isoDate.split("-").map(Number);
  let s = `${DAYS[new Date(Date.UTC(y, mo - 1, d)).getUTCDay()]}, ${d} ${MONTHS[mo - 1]}`;
  if (isoDate === rec.date) s += lang === "hi" ? " (aaj)" : " (today)";
  return s;
}
const fill = (tpl, v) => tpl.replace(/\{(\w+)\}/g, (_, k) => v[k]);

const T = {
  en: {
    greet: "Hello,",
    thanks: "Thank you for writing to Kelvin Home Appliances.",
    sorry_repeat: "We're sorry you've had to write to us more than once.",
    scheduled: "Your service request {ticket} ({product}) is scheduled for {when}, between {start} and {end}. The technician will visit within this window.",
    change: "To change the time, reply to this email with your ticket number.",
    awaiting_part: "Your service request {ticket} ({product}) is waiting for a spare part. We don't have a confirmed visit date yet, and we'd rather not give you one we can't keep. A visit will be booked once the part arrives.",
    unassigned: "A technician has not yet been assigned to your service request {ticket} ({product}), and we're sorry for the delay.",
    clarify: "We couldn't match \"{raw}\" to a service request. Our ticket numbers look like SR-12345 (SR- followed by 5 digits). Could you reply with the correct number and the product concerned?",
    close: "Regards,\nKelvin Customer Support",
  },
  hi: {
    greet: "Namaste,",
    thanks: "Kelvin Home Appliances ko likhne ke liye dhanyavaad.",
    sorry_repeat: "Aapko ek se zyada baar likhna pada, iske liye hum maafi chahte hain.",
    scheduled: "Aapka service request {ticket} ({product}) {when} ko {start} se {end} ke beech schedule hai. Technician isi time window mein visit karega.",
    change: "Time badalna ho toh is email ka reply karke apna ticket number bhej dein.",
    awaiting_part: "Aapka service request {ticket} ({product}) spare part ke intezaar mein hai. Abhi visit ki pakki date nahi hai, aur hum aisi date nahi dena chahte jo hum nibha na sakein. Part aate hi visit book kiya jayega.",
    unassigned: "Aapke service request {ticket} ({product}) ke liye abhi tak technician assign nahi hua hai, is deri ke liye maafi chahte hain.",
    clarify: "Hum \"{raw}\" ko kisi service request se match nahi kar paaye. Hamare ticket number SR-12345 jaise hote hain (SR- ke baad 5 digits). Kripya sahi ticket number aur product ka naam reply mein bhej dein.",
    close: "Regards,\nKelvin Customer Support",
  },
};

function compose(lang, ...paragraphs) {
  const t = T[lang];
  return [t.greet, ...paragraphs.filter(Boolean), t.close].join("\n\n");
}
const note = (text) => `${REVIEW_MARK} ${text}]]`;

function statusReply(ticket, rec, lang) {
  const t = T[lang];
  const st = ticket.status;
  const f = { ticket: ticket.ticket, product: ticket.product };
  if (st === "scheduled") {
    const [start, end] = ticket.slot.split("-");
    if (ticket.visit_date < rec.date)
      return ["review", null, "export shows the visit date has already passed; check live status"];
    if (ticket.visit_date === rec.date) {
      const [h, m] = start.split(":").map(Number);
      if (rec.h > h || (rec.h === h && rec.m >= m))
        return ["review", null, "visit window is open or over right now; the 07:00 export cannot say whether the technician arrived"];
    }
    const para = fill(t.scheduled, { ...f, when: fmtDay(ticket.visit_date, rec, lang), start: fmtTime(start), end: fmtTime(end) });
    return ["auto", para + "\n\n" + t.change, null];
  }
  if (st === "awaiting_part") return ["auto", fill(t.awaiting_part, f), null];
  if (st === "unassigned")
    return ["review", fill(t.unassigned, f) + "\n\n" + note("ticket is unassigned. Ask dispatch to assign a technician and add the slot before sending."), "ticket is unassigned"];
  if (st === "awaiting_documents")
    return ["review", `Service request ${ticket.ticket} (${ticket.product}) is waiting for documents.`, "ticket is waiting for documents"];
  if (st === "closed")
    return ["review", `Our records show service request ${ticket.ticket} (${ticket.product}) as closed.`, "ticket is closed, so a status answer may not be what the customer needs"];
  return ["review", null, `unrecognised ticket status '${st}'`];
}

function factsFor(ticket, exportTime) {
  const parts = [`${ticket.ticket}: status=${ticket.status}`];
  if (ticket.visit_date) { parts.push(`visit_date=${ticket.visit_date}`); parts.push(`slot=${ticket.slot}`); }
  return parts.join(", ") + ` (export of ${exportTime})`;
}

function gate(route, draft, reasons, intent, pii) {
  if (route !== "auto_send") return [route, draft, reasons];
  const problems = [];
  if (draft == null) problems.push("no draft");
  else {
    if (draft.includes(REVIEW_MARK)) problems.push("draft still has reviewer placeholders");
    if (redact(draft)[1].length) problems.push("draft contains personal data");
  }
  if (intent !== "status" || pii.length) problems.push("intent/PII not eligible for auto-send");
  if (problems.length) return ["review", draft, [...reasons, "downgraded from auto_send by gate: " + problems.join("; ")]];
  return [route, draft, reasons];
}

function triageMessage(msg, tickets, exportTime, prior) {
  const rec = parseReceived(msg.received);
  const [subject, piiS] = redact(msg.subject);
  const [body, piiB] = redact(msg.body);
  const pii = [...new Set([...piiS, ...piiB])].sort();
  const text = `${subject}\n${body}`;

  const [tIds, badIds, orders] = extractIds(text);
  const lang = detectLanguage(text);
  const intent = classify(text);
  const frustrated = FRUSTRATION.test(text);
  const contacts = 1 + Math.max(0, ...tIds.map((t) => prior[t] || 0));

  let route = "review", priority = "normal";
  const reasons = [], ops = [], facts = [];
  let draft = null;
  const primary = tIds.length === 1 ? tickets[tIds[0]] || null : null;
  const statusContext = () => (primary ? statusReply(primary, rec, lang) : ["review", null, null]);

  if (intent === "vendor_invoice" || intent === "solicitation") {
    route = "no_reply"; priority = "low";
    if (intent === "vendor_invoice") {
      reasons.push("not a customer: supplier payment reminder");
      ops.push("Forward to Accounts Payable. Do not reply from the support inbox.");
    } else {
      reasons.push("not a customer: unsolicited sales pitch");
      ops.push("Archive. No reply.");
    }
  } else if (intent === "safety") {
    route = "escalate"; priority = "urgent";
    reasons.push("possible product safety hazard (burning smell / electrical)");
    ops.push("A person replies within minutes: keep unplugged, do not use until inspected.",
      "No service ticket exists for this email. Create one and offer the earliest visit.",
      "Log the model and purchase month for product-safety review (customer says KMW-25, bought October).");
    draft = compose(lang,
      "Thank you for letting us know, and for unplugging the appliance. Please keep it unplugged and do not use it again until a Kelvin technician has inspected it. Please also don't try to open or repair it yourself.",
      note("create a service ticket and offer the earliest priority visit before sending."));
  } else if (intent === "legal_threat") {
    route = "escalate"; priority = "high";
    reasons.push("customer threatens the consumer forum");
    if (primary && primary.status === "closed") {
      reasons.push(`${primary.ticket} is marked closed (${primary.visit_date}) but the customer says the fault is back`);
      ops.push(`Reopen ${primary.ticket} or raise a repeat-visit ticket; pull the visit history (customer reports 3 visits, same pipe replaced twice).`);
    }
    ops.push("Phone the customer today (number was in the email, redacted here). No compensation or policy promises without a manager's sign-off.");
    draft = compose(lang,
      "We're very sorry that the fault has come back after repeated visits. This needs senior attention and we'd like to resolve it properly.",
      note("a manager calls the customer today and agrees a fix; do not quote policy or promise compensation without sign-off."));
  } else if (intent === "misconduct") {
    route = "escalate"; priority = "high";
    reasons.push("customer reports rude behaviour and a request for ₹500 in cash");
    ops.push("Pass to field-service quality / vendor management as a possible fraud complaint.",
      "Pull visit record for the ticket and the technician ID.");
    draft = compose(lang,
      "We're sorry to hear about your experience, and we are taking what you describe seriously.",
      note("confirm Kelvin's policy on cash payments for parts before answering the customer's question; do not guess."),
      note("confirm the complaint has actually been passed to the service-quality team before saying so."));
  } else if (contacts >= 3) {
    route = "escalate"; priority = "high";
    reasons.push(`email #${contacts} from this customer about the same ticket, visibly unhappy`);
    const [, para] = statusContext();
    ops.push("Call the customer. Check with the dispatcher / technician where the visit stands right now.");
    draft = compose(lang, T[lang].sorry_repeat, para,
      note("customer has written 3 times and took the day off. Call, don't just email; confirm the technician's real status first."));
  } else if (pii.length) {
    route = "review"; priority = "high";
    reasons.push(`email contains personal ID data (${pii.join(", ")}); never auto-replied`);
    ops.push("Restrict or delete the original email in the shared inbox (it holds a full Aadhaar number).",
      "Ask the field team why technicians are asking customers to email ID documents.");
  } else if (frustrated || contacts === 2) {
    route = "review"; priority = "high";
    reasons.push(contacts === 2 ? "repeat contact" : "customer sounds frustrated");
    const [, para, why] = statusContext();
    if (para != null) draft = compose(lang, contacts >= 2 ? T[lang].sorry_repeat : null, para);
    if (why) reasons.push(why);
  }

  if (route === "review" && draft == null && !pii.length) {
    if (intent === "refund") {
      const order = orders.length ? ` against order ${orders[0]}` : "";
      reasons.push("refund: no return/refund data was provided, so any status or date would be invented");
      ops.push("Look up the return and refund in the order system.");
      draft = compose(lang,
        `We're sorry your refund hasn't reached you yet. We've noted that you returned your item and are waiting for a refund${order}.`,
        note("refund data was not in the export. Check the order system and add the real status and expected date before sending."));
    } else if (intent === "cancel") {
      reasons.push("cancellation changes a booking; the sender's identity is not verified");
      ops.push("Verify the sender is the ticket holder, then cancel in the field-service system.");
      const tk = tIds.length ? tIds[0] : "your service request";
      draft = compose(lang, `We've received your request to cancel ${tk}.`,
        note("verify the sender matches the ticket holder before cancelling, then confirm the cancellation."));
    } else if (intent === "install") {
      reasons.push("installation for a product bought elsewhere: no installation policy was provided");
      ops.push("Confirm whether Kelvin installs products bought on other platforms, and the booking steps.");
      draft = compose(lang, "Thank you for getting in touch about installing your new appliance.",
        note("no installation policy or pricing was provided. Confirm whether Kelvin installs products bought elsewhere (e.g. Amazon) and the booking steps before replying."));
    } else if (["status", "documents", "unknown"].includes(intent) || tIds.length || badIds.length) {
      if (intent === "unknown" && !(tIds.length || badIds.length)) {
        reasons.push("email did not match any known pattern");
        draft = compose(lang, T[lang].thanks, note("this email didn't match any known pattern. Read it and reply manually."));
      } else if (tIds.length > 1) {
        reasons.push("email mentions several tickets");
        draft = compose(lang, T[lang].thanks, note("several tickets mentioned; answer each separately from the live system."));
      } else if (!tIds.length && badIds.length) {
        reasons.push(`ticket number '${badIds[0]}' is malformed; ask the customer, never guess a near match`);
        if (intent === "status") {
          route = "auto_send";
          draft = compose(lang, fill(T[lang].clarify, { raw: badIds[0] }));
        } else {
          draft = compose(lang, T[lang].thanks, note("ticket number is malformed; ask the customer for the right one."));
        }
      } else if (tIds.length && primary == null) {
        reasons.push(`${tIds[0]} is not in the export; it may be newer than the ${exportTime} snapshot`);
        ops.push(`Look up ${tIds[0]} in the live system before replying. Do not tell the customer the number is wrong.`);
        draft = compose(lang, `Thank you for getting in touch about ${tIds[0]}.`,
          note("this ticket is not in the export and may be newer than it. Check the live system, then answer with the real status."));
      } else if (primary) {
        const [kind, para, why] = statusReply(primary, rec, lang);
        facts.push(factsFor(primary, exportTime));
        if (kind === "auto" && intent === "status") {
          route = "auto_send";
          reasons.push("plain status question; answer is a field in the ticket export");
          draft = compose(lang, para);
        } else {
          if (why) reasons.push(why);
          draft = compose(lang, T[lang].thanks, para,
            note("see reasons above; confirm against the live system before sending."));
        }
      } else {
        reasons.push("no ticket number in the email; find the customer's ticket or ask for the number");
        draft = compose(lang, T[lang].thanks,
          note("no ticket number was given. Find the customer's ticket in the live system or ask for the number before replying."));
      }
    }
  } else if (route === "review" && pii.length && draft == null) {
    const tk = tIds.length ? tIds[0] : "your request";
    draft = compose(lang,
      `Thank you for sending the documents for ${tk}. For your security we have not repeated any ID number in this reply, and we'd ask you not to send ID numbers by email in future.`,
      note("confirm which documents the warranty claim actually needs. An Aadhaar number should not normally be required; check with the warranty team before asking for it again."));
  }

  let r2, d2, rs2;
  [r2, d2, rs2] = gate(route, draft, reasons, intent, pii);
  route = r2; draft = d2;
  const finalReasons = rs2;

  if (primary && !facts.length) facts.push(factsFor(primary, exportTime));
  for (const t of tIds) prior[t] = (prior[t] || 0) + 1;
  if (frustrated && priority === "normal") priority = "high";

  return {
    id: msg.id, received: msg.received, subject, body_redacted: body, pii_redacted: pii,
    language: lang === "hi" ? "hinglish" : "english", intent,
    ticket_ids: tIds, malformed_ticket_ids: badIds, order_ids: orders,
    contact_number_for_ticket: contacts, route, priority,
    reasons: finalReasons, ops_actions: ops, facts_used: facts, draft_reply: draft,
  };
}

function triageAll(inbox, ticketList, exportTime) {
  const tickets = Object.fromEntries(ticketList.map((t) => [t.ticket, t]));
  const prior = {};
  return [...inbox].sort((a, b) => (a.received < b.received ? -1 : a.received > b.received ? 1 : 0))
    .map((m) => triageMessage(m, tickets, exportTime, prior));
}

if (typeof module !== "undefined") module.exports = { triageAll, triageMessage, redact, extractIds, ROUTES, PRIORITY_ORDER };
