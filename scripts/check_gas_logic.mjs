/**
 * Runs the pure decisions in gas/Code.gs. No network and no Apps Script deploy.
 * A passing run is not a live Google Sheet row.
 */
import fs from "fs";
import vm from "vm";
import { fileURLToPath } from "url";
import path from "path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const code = fs.readFileSync(path.join(root, "gas", "Code.gs"), "utf8");
const context = { console };
vm.createContext(context);
vm.runInContext(code, context);
const FUNSTOCK = context.FUNSTOCK;

const failures = [];

function fail(message) {
  failures.push(message);
}

function body(overrides) {
  return Object.assign(
    {
      name: "Ada Chan",
      company: "Example Co",
      country: "Hong Kong",
      email: "ada@example.com",
      category: "electronics",
      quantity_range: "small",
      target_market: "DE",
      whatsapp: "",
      wechat: "",
      certifications: "",
      lead_time: "",
      notes: "A note",
      utm_source: "newsletter",
      landing_page: "https://funstock.org/contact/",
      timestamp: "",
      language: "zh-Hant",
      user_agent: "MockBrowser/1.0",
      website: "",
      ip_hash: "do-not-keep",
      ip: "203.0.113.10"
    },
    overrides || {}
  );
}

const now = Date.parse("2026-01-15T02:30:00.000Z");
const loaded = now - 5000;
const accepted = FUNSTOCK.evaluateEnquiry(body({ timestamp: String(loaded) }), now);
if (!accepted.ok) fail("valid enquiry was refused: " + accepted.error);
if (!accepted.row || accepted.row.length !== FUNSTOCK.HEADERS.length) fail("row width " + (accepted.row && accepted.row.length));
if (accepted.row && accepted.row[0] !== "2026-01-15 10:30:00") fail("submit_time " + accepted.row[0]);
if (accepted.row && accepted.row[1] !== "") fail("ip_hash was invented: " + accepted.row[1]);
if (accepted.row && accepted.row[2] !== "zh-Hant") fail("language " + accepted.row[2]);
if (accepted.row && accepted.row[16] !== "https://funstock.org/contact/") fail("source_page " + accepted.row[16]);
if (accepted.row && accepted.row[17] !== String(loaded)) fail("page_loaded_at mixed with submit time");
if (accepted.row && accepted.row[18] !== "MockBrowser/1.0") fail("user_agent " + accepted.row[18]);
if (accepted.row && accepted.row.includes("do-not-keep")) fail("client ip_hash was copied");
if (accepted.row && accepted.row.includes("203.0.113.10")) fail("client ip was copied");

["zh-Hans", "en"].forEach(function (lang) {
  const result = FUNSTOCK.evaluateEnquiry(body({ timestamp: String(loaded), language: lang }), now);
  if (!result.ok || result.row[2] !== lang) fail("language not stored for " + lang);
});

const fast = FUNSTOCK.evaluateEnquiry(body({ timestamp: String(now - 2999) }), now);
if (fast.ok || fast.error !== "timestamp") fail("under 3s was accepted");
const edge = FUNSTOCK.evaluateEnquiry(body({ timestamp: String(now - 3000) }), now);
if (!edge.ok) fail("exactly 3s was refused");

const trap = FUNSTOCK.handle(body({ timestamp: String(loaded), website: "http://bot.example" }), now, { global: [], emails: {} }, false);
if (trap.ok || trap.row) fail("honeypot produced a row");

const missing = FUNSTOCK.evaluateEnquiry(body({ timestamp: String(loaded), email: "" }), now);
if (missing.ok) fail("missing email was accepted");

let state = { global: [], emails: {} };
let rows = [];
for (let i = 0; i < 6; i += 1) {
  const result = FUNSTOCK.handle(body({ timestamp: String(loaded) }), now + i, state, rows.length > 0);
  if (i < 5) {
    if (!result.ok) fail("email rate refused post " + i);
    else {
      if (result.writeHeader) rows.push(FUNSTOCK.HEADERS.slice());
      rows.push(result.row);
      state = result.state;
    }
  } else if (result.ok || result.row) {
    fail("6th post for one email was stored");
  }
}
const dataRows = rows.filter(function (row) { return row[0] !== "submit_time"; });
if (dataRows.length !== 5) fail("expected 5 sheet rows, saw " + dataRows.length);

state = { global: [], emails: {} };
let globalWrites = 0;
for (let i = 0; i < 61; i += 1) {
  const result = FUNSTOCK.handle(
    body({ timestamp: String(loaded), email: "user" + i + "@example.com" }),
    now + i,
    state,
    true
  );
  if (i < 60) {
    if (!result.ok) fail("global rate refused post " + i);
    else {
      globalWrites += 1;
      state = result.state;
    }
  } else if (result.ok) {
    fail("61st global post was accepted");
  }
}
if (globalWrites !== 60) fail("global writes " + globalWrites);

if (failures.length) {
  console.log("FAIL " + failures.length);
  failures.forEach(function (item) { console.log(" - " + item); });
  process.exit(1);
}
console.log("PASS gas logic: one accepted row, empty ip_hash, 3s gate, honeypot, email 5/hour, global 60/hour");
console.log("Live Sheet was not written. Apps Script was not deployed.");
