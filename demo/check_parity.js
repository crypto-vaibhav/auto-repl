// node demo/check_parity.js  -> fails if the browser port ever disagrees with the Python output.
const fs = require("fs");
const path = require("path");
const { triageAll } = require("./triage.js");

const root = path.join(__dirname, "..");
const data = JSON.parse(fs.readFileSync(path.join(root, "data", "client-inbox.json"), "utf8"));
const py = JSON.parse(fs.readFileSync(path.join(root, "out", "results.json"), "utf8"));
const exp = data.open_tickets_export;
const js = triageAll(data.inbox, exp.tickets, exp.exported_at);

let bad = 0;
if (js.length !== py.length) { console.log(`length differs: js=${js.length} py=${py.length}`); bad++; }
const byId = Object.fromEntries(py.map((r) => [r.id, r]));
for (const r of js) {
  const a = JSON.stringify(r), b = JSON.stringify(byId[r.id]);
  if (a !== b) {
    bad++;
    console.log("MISMATCH", r.id);
    for (const k of Object.keys(r)) if (JSON.stringify(r[k]) !== JSON.stringify(byId[r.id][k])) console.log("  field", k, "\n   js:", JSON.stringify(r[k]), "\n   py:", JSON.stringify(byId[r.id][k]));
  }
}
console.log(bad ? `FAILED: ${bad} mismatches` : `OK: JS and Python agree on all ${js.length} emails (every field, including draft text)`);
process.exit(bad ? 1 : 0);
