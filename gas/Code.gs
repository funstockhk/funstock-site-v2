/**
 * FUNSTOCK enquiry intake for a Google Sheet owned by Funstockhk@gmail.com.
 *
 * This file is source only. Do not deploy it from the repository, and do not
 * put the Sheet id or a Web App URL into git until a real deployment exists.
 * Setup, deploy, and revoke steps are in gas/SETUP.md.
 *
 * Visitor IP: a Google Apps Script web app does not receive the visitor's IP
 * address or the HTTP User-Agent header. ip_hash is always an empty string.
 * Per-IP rate limits cannot be implemented. The limit below is a one-hour
 * window in Script Properties: 5 accepted posts per normalized email, and 60
 * accepted posts for the whole deployment. user_agent is the value the browser
 * put in the JSON body, not a header the script read.
 *
 * Web apps answer doPost with HTTP 200 even when this script refuses a post.
 * Refusals return {"ok":false} and do not append a row. The site treats only
 * HTTP 2xx plus {"ok":true} as sent.
 */
var FUNSTOCK = {
  EMAIL_PER_HOUR: 5,
  GLOBAL_PER_HOUR: 60,
  WINDOW_MS: 60 * 60 * 1000,
  MIN_AGE_MS: 3000,
  MAX_AGE_MS: 12 * 60 * 60 * 1000,
  FUTURE_SKEW_MS: 120000,
  HEADERS: [
    "submit_time",
    "ip_hash",
    "language",
    "name",
    "company",
    "country",
    "email",
    "category",
    "quantity_range",
    "target_market",
    "whatsapp",
    "wechat",
    "certifications",
    "lead_time",
    "notes",
    "utm_source",
    "source_page",
    "page_loaded_at",
    "user_agent",
    "honeypot_website"
  ]
};

var FUNSTOCK_REQUIRED = ["name", "company", "country", "email", "category", "quantity_range", "target_market"];

var FUNSTOCK_LIMITS = {
  name: 200,
  company: 200,
  country: 120,
  email: 200,
  category: 40,
  quantity_range: 40,
  target_market: 200,
  whatsapp: 60,
  wechat: 80,
  certifications: 400,
  lead_time: 200,
  notes: 4000,
  utm_source: 200,
  landing_page: 500,
  source_page: 500,
  language: 35,
  user_agent: 500,
  website: 200,
  timestamp: 20
};

function funstockText_(value, maxLen) {
  var text = String(value == null ? "" : value).replace(/\r\n/g, "\n").trim();
  if (text.length > maxLen) text = text.slice(0, maxLen);
  return text;
}

function funstockEmailKey_(email) {
  var raw = String(email || "").trim().toLowerCase();
  var hash = 0;
  var i;
  for (i = 0; i < raw.length; i += 1) {
    hash = ((hash << 5) - hash + raw.charCodeAt(i)) | 0;
  }
  return "e" + (hash >>> 0).toString(16);
}

function funstockFormatHongKong_(ms) {
  var shifted = new Date(ms + 8 * 60 * 60 * 1000);
  return shifted.toISOString().slice(0, 19).replace("T", " ");
}

function funstockLoadState_(raw) {
  var empty = { global: [], emails: {} };
  if (!raw) return empty;
  try {
    var parsed = JSON.parse(raw);
    if (!parsed || !Array.isArray(parsed.global) || !parsed.emails || typeof parsed.emails !== "object") return empty;
    return { global: parsed.global.slice(), emails: parsed.emails };
  } catch (err) {
    return empty;
  }
}

function funstockPrune_(list, nowMs) {
  var cutoff = nowMs - FUNSTOCK.WINDOW_MS;
  var kept = [];
  var i;
  for (i = 0; i < list.length; i += 1) {
    if (typeof list[i] === "number" && list[i] > cutoff) kept.push(list[i]);
  }
  return kept;
}

FUNSTOCK.evaluateEnquiry = function (body, nowMs) {
  var data = body && typeof body === "object" && !Array.isArray(body) ? body : null;
  if (!data) return { ok: false, error: "json" };

  var honeypot = funstockText_(data.website, FUNSTOCK_LIMITS.website);
  if (honeypot) return { ok: false, error: "honeypot" };

  var stamped = Number(data.timestamp);
  if (!isFinite(stamped)) return { ok: false, error: "timestamp" };
  var age = nowMs - stamped;
  if (age > FUNSTOCK.MAX_AGE_MS || age < -FUNSTOCK.FUTURE_SKEW_MS || age < FUNSTOCK.MIN_AGE_MS) {
    return { ok: false, error: "timestamp" };
  }

  var fields = {};
  var key;
  for (key in FUNSTOCK_LIMITS) {
    if (Object.prototype.hasOwnProperty.call(FUNSTOCK_LIMITS, key)) {
      fields[key] = funstockText_(data[key], FUNSTOCK_LIMITS[key]);
    }
  }
  var i;
  for (i = 0; i < FUNSTOCK_REQUIRED.length; i += 1) {
    if (!fields[FUNSTOCK_REQUIRED[i]]) return { ok: false, error: "required" };
  }
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(fields.email)) return { ok: false, error: "email" };

  var source = fields.landing_page || fields.source_page;
  var row = [
    funstockFormatHongKong_(nowMs),
    "",
    fields.language,
    fields.name,
    fields.company,
    fields.country,
    fields.email,
    fields.category,
    fields.quantity_range,
    fields.target_market,
    fields.whatsapp,
    fields.wechat,
    fields.certifications,
    fields.lead_time,
    fields.notes,
    fields.utm_source,
    source,
    String(Math.trunc(stamped)),
    funstockText_(data.user_agent, FUNSTOCK_LIMITS.user_agent),
    ""
  ];
  return { ok: true, emailKey: funstockEmailKey_(fields.email), row: row };
};

FUNSTOCK.applyRate = function (state, emailKey, nowMs) {
  var next = {
    global: funstockPrune_(state && Array.isArray(state.global) ? state.global : [], nowMs),
    emails: {}
  };
  var emails = state && state.emails ? state.emails : {};
  var key;
  var keptKeys = [];
  for (key in emails) {
    if (!Object.prototype.hasOwnProperty.call(emails, key)) continue;
    var kept = funstockPrune_(Array.isArray(emails[key]) ? emails[key] : [], nowMs);
    if (kept.length) {
      next.emails[key] = kept;
      keptKeys.push(key);
    }
  }
  if (keptKeys.length > 80) {
    keptKeys.sort(function (a, b) {
      var aLast = next.emails[a][next.emails[a].length - 1];
      var bLast = next.emails[b][next.emails[b].length - 1];
      return aLast - bLast;
    });
    var drop;
    for (drop = 0; drop < keptKeys.length - 80; drop += 1) delete next.emails[keptKeys[drop]];
  }
  var mine = next.emails[emailKey] ? next.emails[emailKey].slice() : [];
  if (mine.length >= FUNSTOCK.EMAIL_PER_HOUR || next.global.length >= FUNSTOCK.GLOBAL_PER_HOUR) {
    return { ok: false, state: state };
  }
  mine.push(nowMs);
  next.emails[emailKey] = mine;
  next.global.push(nowMs);
  return { ok: true, state: next };
};

FUNSTOCK.handle = function (body, nowMs, state, hasHeader) {
  var decision = FUNSTOCK.evaluateEnquiry(body, nowMs);
  if (!decision.ok) {
    return { ok: false, error: decision.error, state: state, row: null, writeHeader: false };
  }
  var rate = FUNSTOCK.applyRate(state, decision.emailKey, nowMs);
  if (!rate.ok) {
    return { ok: false, error: "rate", state: state, row: null, writeHeader: false };
  }
  return { ok: true, state: rate.state, row: decision.row, writeHeader: !hasHeader };
};

function funstockReadBody_(e) {
  var raw = "";
  if (e && e.postData && e.postData.contents) raw = String(e.postData.contents);
  if (!raw) return { ok: false, error: "empty" };
  if (raw.length > 20000) return { ok: false, error: "size" };
  try {
    return { ok: true, data: JSON.parse(raw) };
  } catch (err) {
    return { ok: false, error: "json" };
  }
}

function funstockJson_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function funstockOpenSheet_() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty("SPREADSHEET_ID");
  if (!id) throw new Error("SPREADSHEET_ID is not set");
  var ss = SpreadsheetApp.openById(id);
  var name = props.getProperty("SHEET_NAME");
  var sheet = name ? ss.getSheetByName(name) : ss.getSheets()[0];
  if (!sheet) throw new Error("Sheet tab not found");
  return sheet;
}

function doPost(e) {
  var parsed = funstockReadBody_(e);
  if (!parsed.ok) return funstockJson_({ ok: false, error: parsed.error });
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(8000);
  } catch (err) {
    return funstockJson_({ ok: false, error: "lock" });
  }
  try {
    var props = PropertiesService.getScriptProperties();
    var state = funstockLoadState_(props.getProperty("FUNSTOCK_RATE"));
    var sheet = funstockOpenSheet_();
    var hasHeader = sheet.getLastRow() > 0;
    var result = FUNSTOCK.handle(parsed.data, Date.now(), state, hasHeader);
    if (!result.ok) return funstockJson_({ ok: false, error: result.error });
    if (result.writeHeader) sheet.appendRow(FUNSTOCK.HEADERS);
    result.row[0] = Utilities.formatDate(new Date(), "Asia/Hong_Kong", "yyyy-MM-dd HH:mm:ss");
    sheet.appendRow(result.row);
    try {
      props.setProperty("FUNSTOCK_RATE", JSON.stringify(result.state));
    } catch (saveErr) {
      // The row is already on the Sheet. A missed counter can allow one extra
      // post. Returning ok:false here would make the visitor retry and append again.
    }
    return funstockJson_({ ok: true });
  } catch (err) {
    return funstockJson_({ ok: false, error: "write" });
  } finally {
    lock.releaseLock();
  }
}

function doGet() {
  return funstockJson_({ ok: true, service: "funstock-enquiry" });
}

/** Run once from the Apps Script editor, as Funstockhk, after SPREADSHEET_ID is set. */
function setupSheet() {
  var sheet = funstockOpenSheet_();
  if (sheet.getLastRow() === 0) sheet.appendRow(FUNSTOCK.HEADERS);
}
