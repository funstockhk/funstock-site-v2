/* FUNSTOCK front-end behaviour.
   Form endpoint, GA4 ID, and WhatsApp number come from assets/js/config.js.
   Leave formEndpoint empty (TODO) until a real endpoint exists. Never put secrets here.
   An empty or stand-in whatsappE164 hides WhatsApp controls instead of showing a tip.
*/
(function () {
  "use strict";

  if (window.__funstockInit) return;
  window.__funstockInit = true;

  var cfg = window.FUNSTOCK_CONFIG || {};
  var PLACEHOLDER_GA = "G-XXXXXXXXXX";
  var MIN_MS = 3000;
  var MAX_MS = 12 * 60 * 60 * 1000;
  var SUBMIT_TIMEOUT_MS = 8000;
  var loadedAt = Date.now();

  function gaId() {
    return String(cfg.gaMeasurementId || "").trim();
  }

  function endpoint() {
    return String(cfg.formEndpoint || "").trim();
  }

  function gtag() {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(arguments);
  }

  window.gtag = window.gtag || gtag;

  function gaReady() {
    var id = gaId();
    return /^G-[A-Z0-9]+$/.test(id) && id !== PLACEHOLDER_GA;
  }

  function loadGa() {
    if (!gaReady() || window.__funstockGaLoaded) return;
    window.__funstockGaLoaded = true;
    var id = gaId();
    var script = document.createElement("script");
    script.async = true;
    script.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(script);
    gtag("js", new Date());
    gtag("config", id);
  }

  function track(name, params) {
    loadGa();
    gtag("event", name, params || {});
  }

  window.FUNSTOCK_TRACK = track;
  loadGa();

  function queryValue(name) {
    try {
      return new URLSearchParams(window.location.search).get(name) || "";
    } catch (err) {
      return "";
    }
  }

  function initNav() {
    var btn = document.querySelector("[data-nav-toggle]");
    var nav = document.getElementById("site-nav");
    if (!btn || !nav) return;
    var openLabel = btn.getAttribute("data-label-open") || btn.textContent;
    var closeLabel = btn.getAttribute("data-label-close") || openLabel;

    function setOpen(open) {
      nav.classList.toggle("is-open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      btn.textContent = open ? closeLabel : openLabel;
    }

    btn.addEventListener("click", function () {
      setOpen(btn.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") setOpen(false);
    });
  }

  function whatsappDigits() {
    var raw = String(cfg.whatsappE164 || "").trim();
    var key = raw.toLowerCase();
    if (
      !raw ||
      key === "todo" ||
      key === "placeholder" ||
      key === "xxx" ||
      key === "xxxxxxxx" ||
      key === "whatsapp" ||
      key === "wa" ||
      key === "tbd" ||
      key === "none" ||
      key === "n/a" ||
      key === "na"
    ) {
      return "";
    }
    if (/[A-Za-z]/.test(raw)) return "";
    var digits = raw.replace(/\D/g, "");
    if (digits.length < 8 || digits.length > 15) return "";
    if (/^0+$/.test(digits)) return "";
    return digits;
  }

  function initWhatsApp() {
    var digits = whatsappDigits();
    var buttons = document.querySelectorAll("[data-whatsapp]");
    Array.prototype.forEach.call(buttons, function (el) {
      if (!digits) {
        var slot = el.closest ? el.closest("[data-whatsapp-slot]") : null;
        if (slot) slot.hidden = true;
        el.hidden = true;
        var parent = el.parentElement;
        var status = parent ? parent.querySelector("[data-whatsapp-status]") : null;
        if (status) status.hidden = true;
        return;
      }
      el.addEventListener("click", function () {
        track("whatsapp_click", {
          event_category: "contact",
          has_number: "true"
        });
        window.open("https://wa.me/" + digits, "_blank", "noopener,noreferrer");
      });
    });
  }

  var SENT_FLAG = "funstock-enquiry-sent";

  function rememberSent() {
    try {
      sessionStorage.setItem(SENT_FLAG, "1");
    } catch (err) {}
  }

  function sentWasReal() {
    try {
      return sessionStorage.getItem(SENT_FLAG) === "1";
    } catch (err) {
      return false;
    }
  }

  function initThanks() {
    var nodes = {
      sent: document.querySelector("[data-thanks-sent]"),
      preview: document.querySelector("[data-thanks-preview]"),
      fallback: document.querySelector("[data-thanks-default]")
    };
    if (!nodes.sent && !nodes.preview && !nodes.fallback) return;
    var status = queryValue("status");
    var show = "fallback";
    // A crafted ?status=sent URL has no flag from this tab's successful submit.
    // Show the same preview state as an unsent visit, so the heading does not say it was sent.
    if (status === "sent" && sentWasReal() && nodes.sent) show = "sent";
    else if ((status === "preview" || status === "sent") && nodes.preview) show = "preview";
    Object.keys(nodes).forEach(function (key) {
      if (!nodes[key]) return;
      nodes[key].hidden = key !== show;
    });
    var kicker = document.querySelector("[data-thanks-kicker]");
    if (kicker) {
      var kickerLabel = show === "sent" ? kicker.getAttribute("data-kicker-sent") : kicker.getAttribute("data-kicker-preview");
      if (kickerLabel) kicker.textContent = kickerLabel;
    }
    var heading = document.querySelector("[data-thanks-heading]");
    if (show === "sent" && heading) {
      var sentHeading = heading.getAttribute("data-sent-heading");
      var sentTitle = heading.getAttribute("data-sent-title");
      if (sentHeading) heading.textContent = sentHeading;
      if (sentTitle) document.title = sentTitle;
    }
  }

  function fieldValue(form, name) {
    var input = form.querySelector('[name="' + name + '"]');
    return input ? String(input.value || "").trim() : "";
  }

  function clearErrors(form) {
    var invalid = form.querySelectorAll("[aria-invalid]");
    Array.prototype.forEach.call(invalid, function (el) {
      el.removeAttribute("aria-invalid");
      el.removeAttribute("aria-describedby");
    });
    var slots = form.querySelectorAll(".field-error");
    Array.prototype.forEach.call(slots, function (el) {
      el.textContent = "";
    });
    var banner = form.querySelector("[data-form-error]");
    if (banner) banner.textContent = "";
  }

  function markInvalid(input, message) {
    var wrap = input.closest ? input.closest(".field") : null;
    var slot = wrap ? wrap.querySelector(".field-error") : null;
    input.setAttribute("aria-invalid", "true");
    if (slot) {
      if (!slot.id) slot.id = input.id + "-error";
      slot.textContent = message;
      input.setAttribute("aria-describedby", slot.id);
    }
  }

  function initForm() {
    var form = document.getElementById("rfq-form");
    if (!form) return;
    var button = form.querySelector("[data-submit]");
    var defaultLabel = button ? button.textContent : "";

    var timestamp = form.querySelector('input[name="timestamp"]');
    var utm = form.querySelector('input[name="utm_source"]');
    var landing = form.querySelector('input[name="landing_page"]');
    if (timestamp) timestamp.value = String(loadedAt);
    if (utm) utm.value = queryValue("utm_source").trim().slice(0, 200);
    if (landing) {
      landing.value = String(window.location.href || "").split("#")[0].slice(0, 500);
    }

    var category = queryValue("category");
    var select = form.querySelector('select[name="category"]');
    if (select && category) {
      Array.prototype.forEach.call(select.options, function (option) {
        if (option.value === category) select.value = category;
      });
    }

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      if (form.getAttribute("data-submitting") === "1") return;
      form.removeAttribute("data-blocked");
      clearErrors(form);

      var requiredMsg = form.getAttribute("data-msg-required") || "Required";
      var emailMsg = form.getAttribute("data-msg-email") || "Invalid email";
      var timeMsg = form.getAttribute("data-msg-timestamp") || "Please wait and try again";
      var genericMsg = form.getAttribute("data-msg-generic") || "Could not submit";
      var sending = form.getAttribute("data-msg-submitting") || "...";
      var firstInvalid = null;

      ["name", "company", "country", "email", "category", "quantity_range", "target_market"].forEach(function (name) {
        var input = form.querySelector('[name="' + name + '"]');
        if (!input) return;
        if (!String(input.value || "").trim()) {
          markInvalid(input, requiredMsg);
          if (!firstInvalid) firstInvalid = input;
        }
      });

      var email = form.querySelector('[name="email"]');
      if (email && String(email.value || "").trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(String(email.value).trim())) {
        markInvalid(email, emailMsg);
        if (!firstInvalid) firstInvalid = email;
      }

      if (firstInvalid) {
        var banner = form.querySelector("[data-form-error]");
        if (banner) banner.textContent = requiredMsg;
        firstInvalid.focus();
        return;
      }

      var honeypot = form.querySelector('[name="website"]');
      if (honeypot && String(honeypot.value || "").trim()) {
        form.setAttribute("data-blocked", "honeypot");
        return;
      }

      var stamped = timestamp ? Number(timestamp.value) : NaN;
      var age = Date.now() - loadedAt;
      if (!timestamp || !isFinite(stamped) || Math.abs(stamped - loadedAt) > 5000 || age < MIN_MS || age > MAX_MS) {
        var timeBanner = form.querySelector("[data-form-error]");
        if (timeBanner) timeBanner.textContent = timeMsg;
        form.setAttribute("data-blocked", "timestamp");
        return;
      }

      form.setAttribute("data-submitting", "1");
      if (button) {
        button.disabled = true;
        button.setAttribute("aria-busy", "true");
        button.textContent = sending;
      }

      var payload = {
        name: fieldValue(form, "name"),
        company: fieldValue(form, "company"),
        country: fieldValue(form, "country"),
        email: fieldValue(form, "email"),
        category: fieldValue(form, "category"),
        quantity_range: fieldValue(form, "quantity_range"),
        target_market: fieldValue(form, "target_market"),
        whatsapp: fieldValue(form, "whatsapp"),
        wechat: fieldValue(form, "wechat"),
        certifications: fieldValue(form, "certifications"),
        lead_time: fieldValue(form, "lead_time"),
        notes: fieldValue(form, "notes"),
        utm_source: fieldValue(form, "utm_source"),
        landing_page: fieldValue(form, "landing_page"),
        timestamp: fieldValue(form, "timestamp"),
        language: fieldValue(form, "language") || (document.documentElement.lang || ""),
        user_agent: String((navigator && navigator.userAgent) || "").slice(0, 500),
        website: ""
      };

      var thanks = form.getAttribute("data-thanks") || "thanks/";
      var url = endpoint();

      function release() {
        form.removeAttribute("data-submitting");
        if (button) {
          button.disabled = false;
          button.removeAttribute("aria-busy");
          button.textContent = defaultLabel;
        }
        var failBanner = form.querySelector("[data-form-error]");
        if (failBanner) failBanner.textContent = genericMsg;
      }

      function go(status) {
        if (status === "sent") rememberSent();
        track("form_submit", {
          event_category: "rfq",
          form_id: "rfq-form",
          category: payload.category,
          transport: status
        });
        var join = thanks.indexOf("?") >= 0 ? "&" : "?";
        window.location.assign(thanks + join + "status=" + encodeURIComponent(status));
      }

      if (!url) {
        release();
        return;
      }

      var controller = typeof AbortController === "function" ? new AbortController() : null;
      var timer = setTimeout(function () {
        if (controller) controller.abort();
      }, SUBMIT_TIMEOUT_MS);

      // text/plain keeps the Apps Script call a simple CORS request. The web app
      // still reads JSON from the body. Redirect only on HTTP 2xx and {"ok":true}:
      // Apps Script returns HTTP 200 with {"ok":false} when it refuses a post.
      fetch(url, {
        method: "POST",
        headers: {
          "Content-Type": "text/plain;charset=utf-8",
          Accept: "application/json"
        },
        body: JSON.stringify(payload),
        signal: controller ? controller.signal : undefined
      }).then(function (response) {
        clearTimeout(timer);
        if (!response.ok) throw new Error("Request failed");
        return response.text();
      }).then(function (text) {
        var body = {};
        try {
          body = JSON.parse(text);
        } catch (err) {
          body = {};
        }
        if (!body || body.ok !== true) throw new Error("Request failed");
        go("sent");
      }).catch(function () {
        clearTimeout(timer);
        release();
      });
    });

    if (button) button.disabled = false;
  }

  initNav();
  initWhatsApp();
  initThanks();
  initForm();
})();
