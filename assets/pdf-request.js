/* PDFs are shared on request. Clicking a PDF link (or opening read.html?doc=...pdf) checks with the server whether this
   visitor may open it (admins and emails the owner approved). Everyone else gets a short request form: the details are
   saved as a "resource" lead (Admin -> Applications, plus the usual email/WhatsApp alert) and the owner sends the PDF
   by hand. The server (functions/_middleware.js) blocks the PDF files themselves, so this form is the only way in.
   Loaded by assets/gate.js and data-science/assets/gate.js. Listens on window (capture), so it runs before the gates. */
(function () {
  if (window.SNpdfRequest) return;
  const PDF = /\.pdf(?:[?#]|$)/i, READ = /\/read(\.html)?$/;
  const API = location.hostname.endsWith("skillnavora.in") || location.hostname === "localhost" ? "/api/lead" : "https://www.skillnavora.in/api/lead";
  const ok = {};
  const pdfOf = href => {
    let u; try { u = new URL(href, location.href); } catch { return ""; }
    if (u.origin !== location.origin) return "";
    if (READ.test(u.pathname)) { const d = u.searchParams.get("doc") || ""; return PDF.test(d) && !d.includes("..") ? "/" + d.replace(/^\/+/, "") : ""; }
    return PDF.test(u.pathname) ? u.pathname : "";
  };
  const allowed = async path => {
    if (path in ok) return ok[path];
    try { const r = await fetch(path, { method: "HEAD", redirect: "manual", credentials: "same-origin", cache: "no-store" }); ok[path] = r.type !== "opaqueredirect" && r.status > 0 && r.status < 300; }
    catch { ok[path] = false; }
    return ok[path];
  };
  // Signed-in admins (flag set by assets/auth.js) whose one-day file pass has run out get it renewed here, using the
  // Supabase sign-in kept in this browser, instead of the request form.
  const isAdmin = () => { try { const a = JSON.parse(localStorage.getItem("sn_admin") || "null"); return !!a && Date.now() - a.t < 30 * 864e5; } catch { return false; } };
  let renewed = false;
  // Admins only: the Supabase sign-in token goes in a cookie (sn_sb) so the server can recognise them on PDF requests
  // (functions/api/pdf-access.js adminFromSignIn). An expired token is refreshed with the stored refresh token first.
  const SB_URL = (typeof AUTH !== "undefined" && AUTH.supabaseUrl) || "https://rnncabqtcxxivuyjwoja.supabase.co";
  const SB_KEY = (typeof AUTH !== "undefined" && AUTH.supabaseKey) || "sb_publishable_9sKPYxU3MHQfNT43n3d95A_bVLZi7BP";
  const sbKey = () => { try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^sb-.+-auth-token$/.test(k)) return k; } } catch {} return ""; };
  const setCookie = (tok, secs) => { document.cookie = "sn_sb=" + (tok || "") + "; Path=/; Max-Age=" + (tok ? Math.max(60, Math.min(secs, 3600)) : 0) + "; Secure; SameSite=Lax"; };
  const syncAdmin = async (force) => {
    if (!isAdmin()) { if (/(?:^|;\s*)sn_sb=/.test(document.cookie)) setCookie("", 0); return false; }
    const k = sbKey(); if (!k) return false;
    let t; try { t = JSON.parse(localStorage.getItem(k) || "null"); } catch { t = null; }
    if (!t || !t.access_token) return false;
    const left = (t.expires_at || 0) - Date.now() / 1000;
    if ((left < 120 || force) && t.refresh_token) {
      try {
        const r = await fetch(SB_URL.replace(/\/$/, "") + "/auth/v1/token?grant_type=refresh_token", { method: "POST", headers: { apikey: SB_KEY, "content-type": "application/json" }, body: JSON.stringify({ refresh_token: t.refresh_token }) });
        if (r.ok) { const n = await r.json(); if (n && n.access_token) { t = { ...t, ...n, expires_at: n.expires_at || Math.floor(Date.now() / 1000) + (n.expires_in || 3600) }; localStorage.setItem(k, JSON.stringify(t)); } }
      } catch {}
    }
    const secs = (t.expires_at || 0) - Date.now() / 1000;
    if (secs < 30) return false;
    setCookie(t.access_token, secs); return true;
  };
  syncAdmin(false);
  const renew = async () => {
    if (await syncAdmin(false)) { renewed = true; return true; }
    try {
      for (let i = 0; i < localStorage.length; i++) {
        const k = localStorage.key(i); if (!/^sb-.+-auth-token$/.test(k)) continue;
        const t = JSON.parse(localStorage.getItem(k) || "null"); if (!t || !t.access_token) continue;
        if (t.expires_at && t.expires_at * 1000 < Date.now()) continue;
        const r = await fetch("/api/pdf-access", { method: "POST", headers: { authorization: "Bearer " + t.access_token } });
        if (r.ok) { try { localStorage.setItem("sn_pass_t", String(Date.now())); } catch {} renewed = true; return true; }
      }
    } catch {}
    return false;
  };
  const allowedAdmin = async path => {
    if (await allowed(path)) return true;
    if (!isAdmin()) return false;
    for (const k in ok) delete ok[k];
    return (await renew()) && allowed(path);
  };
  const adminNote = () => {
    const d = document.createElement("div");
    d.innerHTML = 'Admin: your sign-in needs refreshing to open PDFs. <a href="/admin.html" style="color:#fff;text-decoration:underline">Open the admin panel</a>, then try again.';
    d.setAttribute("style", "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:10001;background:#17614F;color:#fff;padding:12px 16px;border-radius:12px;font:600 14px/1.4 system-ui,sans-serif;max-width:min(92vw,480px);box-shadow:0 10px 30px rgba(0,0,0,.3)");
    document.body.appendChild(d); setTimeout(() => d.remove(), 9000);
  };
  const nice = s => decodeURIComponent((s || "").split("/").pop().split(/[?#]/)[0]).replace(/\.pdf$/i, "").replace(/[-_]+/g, " ").trim();
  const label = a => ((a.dataset && a.dataset.gateLabel) || a.textContent || "").replace(/\s+/g, " ").replace(/[↗⬇→]/g, "").trim().slice(0, 90);

  let box, cur = null, leaveOnClose = false;
  const build = () => {
    const st = document.createElement("style");
    st.textContent = "#sn-pdfreq{position:fixed;inset:0;z-index:10000;background:rgba(15,12,30,.72);display:flex;align-items:center;justify-content:center;padding:max(16px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) max(16px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));overflow:auto}#sn-pdfreq[hidden]{display:none!important}"
      + "#sn-pdfreq form,#sn-pdfreq .done{background:#fff;color:#17142E;border-radius:16px;max-width:440px;width:100%;padding:22px;font:14px/1.5 Inter,system-ui,sans-serif;box-shadow:0 20px 60px rgba(20,10,60,.35);position:relative}"
      + "#sn-pdfreq h2{margin:0 0 4px;font-size:20px;color:#17142E}#sn-pdfreq p{margin:0 0 12px;color:#4A4660}#sn-pdfreq label{display:block;font-weight:600;margin:8px 0 3px;color:#17142E}"
      + "#sn-pdfreq input,#sn-pdfreq select{width:100%;box-sizing:border-box;padding:9px 10px;border:1px solid #d9d3ee;border-radius:9px;font:15px Inter,system-ui,sans-serif;background:#fff;color:#17142E}"
      + "#sn-pdfreq .ph{display:flex;gap:6px}#sn-pdfreq .ph select{width:96px;flex:none}#sn-pdfreq .chip{background:#F1EEFD;border-radius:9px;padding:7px 10px;margin:0 0 6px;font-size:13px}"
      + "#sn-pdfreq .ck{display:flex;gap:8px;align-items:flex-start;font-weight:400;font-size:13px}#sn-pdfreq .ck input{width:auto;margin-top:3px}#sn-pdfreq .err{color:#B42318;min-height:18px;margin:8px 0 0}"
      + "#sn-pdfreq .go{width:100%;margin-top:6px;padding:11px;border:0;border-radius:10px;background:#6C4CF5;color:#fff;font:700 15px Inter,system-ui,sans-serif;cursor:pointer}#sn-pdfreq .go[disabled]{opacity:.6}"
      + "#sn-pdfreq .x{position:absolute;top:10px;right:12px;border:0;background:none;font-size:22px;line-height:1;cursor:pointer;color:#4A4660}";
    document.head.appendChild(st);
    box = document.createElement("div"); box.id = "sn-pdfreq"; box.hidden = true; box.setAttribute("role", "dialog"); box.setAttribute("aria-modal", "true"); box.setAttribute("aria-labelledby", "sn-pdfreq-h");
    box.innerHTML = '<form novalidate><button class="x" type="button" data-x aria-label="Close">×</button><h2 id="sn-pdfreq-h">Request this PDF</h2>'
      + '<p>PDFs are shared on request. Send your details and we will email or WhatsApp you the PDF after review. The lesson pages on the website stay free to read.</p>'
      + '<div class="chip">PDF: <b data-l></b></div>'
      + '<label for="snpr-n">Full name</label><input id="snpr-n" name="name" autocomplete="name" maxlength="80">'
      + '<label for="snpr-e">Email</label><input id="snpr-e" name="email" type="email" autocomplete="email" maxlength="120">'
      + '<label for="snpr-p">Phone (WhatsApp)</label><span class="ph"><select name="cc" aria-label="Country code"><option>+91</option><option>+971</option><option>+1</option><option>+44</option><option>+65</option><option>+61</option></select><input id="snpr-p" name="phone" inputmode="tel" maxlength="15" autocomplete="tel-national"></span>'
      + '<label for="snpr-r">I am a</label><select id="snpr-r" name="role"><option value="">Choose…</option><option>Student</option><option>Working professional</option><option>Career switcher</option><option>Hiring manager / recruiter</option><option>Other</option></select>'
      + '<label class="ck"><input type="checkbox" name="consent"> <span>I agree that SkillNavora may contact me about this request and its programs. <a href="/privacy.html" target="_blank" rel="noopener" data-nogate>Privacy policy</a></span></label>'
      + '<p class="err" data-err></p><button class="go" type="submit">Send request</button></form>'
      + '<div class="done" hidden><button class="x" type="button" data-x aria-label="Close">×</button><h2>Request received</h2><p>Thank you. We will share <b data-l2></b> with you by email or WhatsApp after review, usually within one working day.</p><button class="go" type="button" data-x>Close</button></div>';
    document.body.appendChild(box);
    const f = box.querySelector("form"), done = box.querySelector(".done"), err = box.querySelector("[data-err]");
    const close = () => { box.hidden = true; document.documentElement.style.overflow = ""; if (leaveOnClose) { let back = false; try { back = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch {} if (back) history.back(); else location.href = "/"; } };
    box.addEventListener("click", e => { if (e.target === box || e.target.closest("[data-x]")) close(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !box.hidden) close(); });
    f.addEventListener("submit", async e => {
      e.preventDefault();
      const v = n => f.elements[n].value.trim(), say = t => { err.textContent = t; };
      if (!/\p{L}.*\p{L}/u.test(v("name"))) return say("Please enter your full name.");
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v("email"))) return say("Please enter a valid email.");
      const digits = v("phone").replace(/\D/g, "");
      if (digits.length < 7 || digits.length > 15) return say("Please enter a valid phone number.");
      if (!v("role")) return say("Please choose who you are.");
      if (!f.elements.consent.checked) return say("Please tick the box to continue.");
      say("");
      const b = f.querySelector(".go"); b.disabled = true; b.textContent = "Sending…";
      const row = { kind: "resource", first_name: v("name"), email: v("email"), phone: (f.elements.cc.value + " " + digits).trim(), role: v("role"), source: "pdf-request",
        message: ("[PDF request] " + cur.label + " | File: " + cur.path + " | Page: " + location.pathname).slice(0, 1900) };
      let sent = false;
      try { const r = await fetch(API, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(row), keepalive: true }); sent = r.ok; } catch {}
      if (!sent && window.SNsaveLead) { try { sent = await window.SNsaveLead(row); } catch {} }
      b.disabled = false; b.textContent = "Send request";
      if (!sent) return say("We could not send your request. Please try again, or message us on WhatsApp.");
      f.reset(); f.hidden = true; done.querySelector("[data-l2]").textContent = cur.label; done.hidden = false; done.querySelector("button.go").focus();
    });
  };
  const ask = (path, lab, leave) => {
    if (!box) build();
    cur = { path, label: lab || nice(path) || "this PDF" }; leaveOnClose = !!leave;
    box.querySelector("[data-l]").textContent = cur.label;
    box.querySelector("form").hidden = false; box.querySelector(".done").hidden = true; box.querySelector("[data-err]").textContent = "";
    box.hidden = false; document.documentElement.style.overflow = "hidden";
    setTimeout(() => box.querySelector("input[name=name]").focus(), 30);
  };

  window.addEventListener("click", e => {
    if (e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const a = e.target.closest && e.target.closest("a[href]"); if (!a) return;
    if (a.hasAttribute("data-pdf-direct") || a.dataset.pdfOk === "1") return;
    const path = pdfOf(a.href); if (!path) return;
    // Admins open PDFs as normal (the site's own viewer); the server checks their pass, and the reader page renews it.
    if (isAdmin() || ok[path]) return;
    e.preventDefault(); e.stopImmediatePropagation();
    const lab = label(a);
    allowedAdmin(path).then(yes => {
      if (!yes) return isAdmin() ? adminNote() : ask(path, lab);
      // Approved visitor: the click was held for the check, so open it directly.
      const w = a.target === "_blank" ? window.open(a.href, "_blank", "noopener") : null; if (!w) location.href = a.href;
    });
  }, true);
  window.addEventListener("auxclick", e => {
    const a = e.target.closest && e.target.closest("a[href]"); if (!a || e.button !== 1) return;
    const path = pdfOf(a.href); if (!path || ok[path] || isAdmin()) return;
    e.preventDefault(); e.stopImmediatePropagation(); allowedAdmin(path).then(yes => { if (yes) window.open(a.href, "_blank", "noopener"); else if (isAdmin()) adminNote(); else ask(path, label(a)); });
  }, true);

  // Opening the reader page for a PDF directly (a bookmark or a shared link).
  const here = READ.test(location.pathname) ? pdfOf(location.href) : "";
  if (here) {
    const run = () => allowedAdmin(here).then(yes => { if (yes) { if (renewed) location.reload(); return; } if (isAdmin()) adminNote(); else ask(here, nice(here), true); });
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", run); else run();
  }
  window.SNpdfRequest = { ask, isPdf: href => !!pdfOf(href) };
})();
