/* Resource gate: handbooks, PDFs and files open after the visitor shares their details once.
   The details are saved as a "resource" lead (Supabase + email/WhatsApp alert, same as every other form),
   so you can see how many people use your resources. This is a visitor-tracking gate, not security:
   it asks once per browser and remembers the answer. */
(function () {
  // PDFs are shared on request (assets/pdf-request.js): loaded first so its click handler runs before this gate's.
  try { if (!document.querySelector("script[data-pdfreq]")) { const s = document.createElement("script"); s.src = "/assets/pdf-request.js?v=3"; s.setAttribute("data-pdfreq", ""); (document.head || document.documentElement).appendChild(s); } } catch {}
  const KEY = "sn_access", FILE = /\.(pdf|xlsx|xls|csv|zip|pptx|docx)(?:[?#]|$)/i, DIR = /\/(handbook|classes|brochures|data-handbook)\//i;
  // In-site reader pages (read.html?doc=...pdf) show a document too, so they are gated the same way.
  const READ_DOC = /[?&]doc=[^&]*\.(pdf|xlsx|xls|csv|zip|pptx|docx)(?:&|$)/i;
  // Paywall (set by the server for an hour while the PAYWALL setting is on): files need a purchase, so the free
  // details form is skipped and the visitor goes to the buy page when a file is not theirs. The server checks every file.
  const PAYWALL = /(?:^|;\s*)sn_pw=1(?:;|$)/.test(document.cookie);
  const ROOT = () => (document.body && document.body.dataset.root) || "";
  const fileOf = href => {
    let u; try { u = new URL(href, location.href); } catch { return ""; }
    if (u.origin !== location.origin) return "";
    if (/\/read(\.html)?$/.test(u.pathname) && READ_DOC.test(u.search)) { const d = u.searchParams.get("doc") || ""; return d && !d.includes("..") ? "/" + d.replace(/^\/+/, "") : ""; }
    return FILE.test(u.pathname) || DIR.test(u.pathname) ? u.pathname : "";
  };
  const canOpen = async path => { try { const r = await fetch(path, { method: "HEAD", redirect: "manual", credentials: "same-origin", cache: "no-store" }); return r.type !== "opaqueredirect" && r.status < 300; } catch { return true; } };
  const loadScript = src => new Promise((ok, bad) => { const sc = document.createElement("script"); sc.src = src; sc.onload = ok; sc.onerror = () => bad(new Error("We could not load the email check. Please refresh the page.")); document.head.appendChild(sc); });
  const toBuy = path => { location.href = ROOT() + "buy.html?for=" + encodeURIComponent(path); };
  const LEAD_API = (window.SNsite && window.SNsite.R ? window.SNsite.R : "") + "api/lead";
  const get = k => { try { return localStorage.getItem(k); } catch { return null; } }, set = (k, v) => { try { localStorage.setItem(k, v); } catch {} };
  // Arriving from skillnavora.in with details already given (the handbook site is on another address)
  try { if (/[?&]sn=1\b/.test(location.search)) set(KEY, get(KEY) || JSON.stringify({ t: Date.now(), via: "link" })); } catch {}
  // Signed-in admins (flag set by the admin panel, cleared on sign-out) skip the form and are not counted as visitors.
  const isAdmin = () => { try { const a = JSON.parse(get("sn_admin") || "null"); return !!a && Date.now() - a.t < 30 * 864e5; } catch { return false; } };
  // Free access period ended (set to 0 on 8 Nov 2026): handbooks and PDFs now need the details form again.
  // To end it early, set FREE_UNTIL to 0. After this date the details form returns automatically.
  const FREE_UNTIL = 0;
  const has = () => isAdmin() || Date.now() < FREE_UNTIL || !!get(KEY);
  if (isAdmin()) document.addEventListener("DOMContentLoaded", () => { const b = document.createElement("div"); b.textContent = "Admin view · details form off"; b.setAttribute("style", "position:fixed;left:12px;bottom:12px;z-index:9998;background:#17614F;color:#fff;font:600 12px/1 system-ui,sans-serif;padding:7px 11px;border-radius:999px;opacity:.9;pointer-events:none"); document.body.appendChild(b); });
  const SKIP = /^(mailto:|tel:|javascript:|#)/i;

  const gated = a => {
    if (!a || a.hasAttribute("data-nogate")) return false;
    const href = a.getAttribute("href") || ""; if (!href || SKIP.test(href) || /wa\.me|whatsapp\.com/i.test(href)) return false;
    if (a.hasAttribute("data-gate")) return true;
    let u; try { u = new URL(a.href, location.href); } catch { return false; }
    if (/(^|\.)claude\.ai$/i.test(u.hostname) && /^\/artifact/.test(u.pathname)) return true;
    // Full class content (interactive academy) opens only after details are given; links from inside the academy page itself are fine.
    if (u.hostname === location.hostname && /\/ai-academy-interactive\.html$/.test(u.pathname) && u.pathname !== location.pathname) return true;
    if (u.hostname === location.hostname && /\/read(\.html)?$/.test(u.pathname) && READ_DOC.test(u.search)) return true;
    return u.hostname === location.hostname && (FILE.test(u.pathname) || DIR.test(u.pathname));
  };
  const labelOf = a => (a.dataset.gateLabel || a.textContent || a.getAttribute("href") || "").replace(/\s+/g, " ").replace(/[↗→]/g, "").trim().slice(0, 90);
  const withTag = href => { try { const u = new URL(href, location.href); if (/github\.io$|netlify\.app$/i.test(u.hostname) && !u.searchParams.has("sn")) u.searchParams.set("sn", "1"); return u.href; } catch { return href; } };

  let modal, pending = null, pending0 = "";
  // PDFs open inside the page (browser's own PDF viewer in a frame) so learners and admins stay on the site.
  const PDFX = /\.pdf(?:[?#]|$)/i;
  const canInline = () => navigator.pdfViewerEnabled !== false && !/Android|iPhone|iPad/i.test(navigator.userAgent);
  let viewer;
  const openPdf = (href, label) => {
    if (!viewer) {
      const st = document.createElement("style");
      st.textContent = ".snpv{position:fixed;inset:0;z-index:9999;background:rgba(15,12,30,.72);display:flex;flex-direction:column;padding:max(10px,env(safe-area-inset-top)) max(10px,env(safe-area-inset-right)) max(10px,env(safe-area-inset-bottom)) max(10px,env(safe-area-inset-left))}.snpv[hidden]{display:none}.snpv-bar{display:flex;gap:8px;align-items:center;background:#fff;color:#17142E;border-radius:10px 10px 0 0;padding:8px 12px;font:600 14px/1.3 system-ui,sans-serif}.snpv-bar b{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.snpv-bar a,.snpv-bar button{font:600 13px system-ui,sans-serif;border:1px solid #d9d3ee;background:#fff;color:#17142E;border-radius:8px;padding:6px 10px;cursor:pointer;text-decoration:none}.snpv iframe{flex:1;width:100%;border:0;background:#fff;border-radius:0 0 10px 10px}";
      document.head.appendChild(st);
      viewer = document.createElement("div"); viewer.className = "snpv"; viewer.hidden = true; viewer.setAttribute("role", "dialog"); viewer.setAttribute("aria-modal", "true");
      viewer.innerHTML = '<div class="snpv-bar"><b></b><a target="_blank" rel="noopener" data-nogate data-pdf-direct>Open in new tab ↗</a><button type="button" data-close>Close ✕</button></div><iframe title="Document"></iframe>';
      document.body.appendChild(viewer);
      const close = () => { viewer.hidden = true; viewer.querySelector("iframe").src = "about:blank"; document.documentElement.style.overflow = ""; };
      viewer.querySelector("[data-close]").addEventListener("click", close);
      viewer.addEventListener("click", e => { if (e.target === viewer) close(); });
      document.addEventListener("keydown", e => { if (e.key === "Escape" && !viewer.hidden) close(); });
    }
    viewer.querySelector("b").textContent = label || decodeURIComponent(href.split("/").pop().split(/[?#]/)[0]);
    viewer.querySelector("a").href = href; viewer.querySelector("iframe").src = href;
    viewer.hidden = false; document.documentElement.style.overflow = "hidden"; viewer.querySelector("[data-close]").focus();
  };

  // The owner's GitHub repositories: admins open them; everyone else sends an access request for the owner to approve.
  const OWNER_GH = /(?!)/;  // owner GitHub links are no longer shown on the site, so nothing matches
  const ghAdmin = () => { try { const a = JSON.parse(localStorage.getItem("sn_admin") || "null"); return !!a && Date.now() - a.t < 30 * 864e5; } catch { return false; } };
  let ghBox;
  const ghRequest = repo => {
    if (!ghBox) {
      ghBox = document.createElement("div"); ghBox.setAttribute("style", "position:fixed;inset:0;z-index:9999;background:rgba(15,12,30,.72);display:flex;align-items:center;justify-content:center;padding:16px"); ghBox.hidden = true; const ghs = document.createElement("style"); ghs.textContent = "[data-ghbox][hidden]{display:none!important}"; document.head.appendChild(ghs); ghBox.setAttribute("data-ghbox", "");
      ghBox.innerHTML = '<form style="background:#fff;color:#17142E;border-radius:14px;max-width:420px;width:100%;padding:20px;font:14px/1.45 system-ui,sans-serif" novalidate><h2 style="margin:0 0 4px;font-size:19px">Request GitHub access</h2><p style="margin:0 0 12px;color:#4A4660">The code repositories are private. Send a request and the owner will add you after approving it.</p>' +
        '<label style="display:block;font-weight:600;margin:6px 0 3px">Full name</label><input name="name" maxlength="80" style="width:100%;padding:8px;border:1px solid #d9d3ee;border-radius:8px">' +
        '<label style="display:block;font-weight:600;margin:6px 0 3px">Email</label><input name="email" type="email" maxlength="120" style="width:100%;padding:8px;border:1px solid #d9d3ee;border-radius:8px">' +
        '<label style="display:block;font-weight:600;margin:6px 0 3px">GitHub username</label><input name="gh" maxlength="40" style="width:100%;padding:8px;border:1px solid #d9d3ee;border-radius:8px">' +
        '<label style="display:block;font-weight:600;margin:6px 0 3px">Why do you need access?</label><input name="why" maxlength="200" style="width:100%;padding:8px;border:1px solid #d9d3ee;border-radius:8px">' +
        '<p data-msg style="color:#B42318;min-height:18px;margin:8px 0 0"></p><div style="display:flex;gap:8px;margin-top:8px"><button type="submit" style="flex:1;padding:10px;border:0;border-radius:9px;background:var(--brand,#6C4CF5);color:var(--on-brand,#fff);font-weight:700;cursor:pointer">Send request</button><button type="button" data-close style="padding:10px 14px;border:1px solid #d9d3ee;border-radius:9px;background:#fff;cursor:pointer">Cancel</button></div></form>';
      document.body.appendChild(ghBox);
      const f = ghBox.querySelector("form"), m = ghBox.querySelector("[data-msg]");
      ghBox.querySelector("[data-close]").addEventListener("click", () => ghBox.hidden = true);
      f.addEventListener("submit", async e => {
        e.preventDefault(); const v = n => f.elements[n].value.trim();
        if (!v("name")) return m.textContent = "Please enter your name.";
        if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v("email"))) return m.textContent = "Please enter a valid email.";
        if (!/^[A-Za-z0-9-]{1,39}$/.test(v("gh"))) return m.textContent = "Please enter your GitHub username.";
        m.textContent = "";
        const row = { kind: "resource", first_name: v("name"), email: v("email"), role: "GitHub access request", source: "github-request",
          message: ("[GitHub access request] GitHub user: " + v("gh") + " | Repo: " + ghBox.dataset.repo + " | Reason: " + v("why") + " | Page: " + location.pathname).slice(0, 1900) };
        try { await (window.SNsaveLead ? window.SNsaveLead(row) : fetch(LEAD_API, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(row) })); } catch {}
        f.reset(); ghBox.hidden = true;
        const d = document.createElement("div"); d.textContent = "Request sent. You will get access once the owner approves it."; d.setAttribute("style", "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:10000;background:#17142E;color:#fff;padding:10px 16px;border-radius:10px;font:600 14px system-ui,sans-serif"); document.body.appendChild(d); setTimeout(() => d.remove(), 4000);
      });
    }
    ghBox.dataset.repo = repo; ghBox.hidden = false; ghBox.querySelector("input").focus();
  };
  document.addEventListener("click", e => {
    const a = e.target.closest && e.target.closest("a"); if (!a || !OWNER_GH.test(a.href) || ghAdmin()) return;
    e.preventDefault(); e.stopImmediatePropagation(); ghRequest(a.href);
  }, true);
  // Lessons and handbook pages open in the same in-page viewer when clicked from hub pages (resources, handbooks, LMS, tools, tests),
  // so learners stay on the tab they were browsing. Inside lessons themselves, links navigate normally.
  const HUB_PAGE = !/\/data-science\/(lessons|index)|\/handbooks\/pm\//.test(location.pathname) && window.self === window.top;
  const sameOriginLesson = href => { try { const u = new URL(href, location.href); return HUB_PAGE && u.origin === location.origin && /\/(data-science\/lessons\/[^/]+|handbooks\/pm\/[^/]+)\.html$/.test(u.pathname); } catch { return false; } };
  const sameOriginPdf = href => { try { const u = new URL(href, location.href); return u.origin === location.origin && PDFX.test(u.pathname); } catch { return false; } };
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const a = e.target.closest && e.target.closest("a"); if (!a || a.hasAttribute("data-pdf-direct")) return;
    if (sameOriginLesson(a.href)) { e.preventDefault(); openPdf(a.href, (a.textContent || "").replace(/\s+/g, " ").replace(/[↗⬇→]/g, "").trim().slice(0, 90)); return; }
    if (!sameOriginPdf(a.href) || !canInline()) return;
    if (typeof has === "function" && !has() && typeof gated === "function" && gated(a)) return;   // the details form handles it first
    e.preventDefault(); openPdf(a.href, (a.textContent || "").replace(/\s+/g, " ").replace(/[↗⬇→]/g, "").trim().slice(0, 90));
  });

  const build = () => {
    modal = document.createElement("div"); modal.className = "modal"; modal.id = "m-gate"; modal.setAttribute("role", "dialog"); modal.setAttribute("aria-modal", "true"); modal.setAttribute("aria-labelledby", "gate-h");
    modal.innerHTML = `<div class="mbox gate"><button class="mclose" type="button" data-gate-close aria-label="Close">×</button><div class="in">
      <div class="kicker">Free resources</div><h2 id="gate-h">Get free access</h2><div class="rule"></div>
      <p>Tell us a little about you, once. Then open every handbook page, lesson and practice file on SkillNavora. PDFs are shared on request.</p>
      <form id="f-gate" novalidate><div class="gate-res" id="gate-res"></div>
        <label><span class="req">Full name</span><input name="name" autocomplete="name" maxlength="80" placeholder="Your name"></label>
        <label><span class="req">Email</span><input name="email" type="email" autocomplete="email" maxlength="120" placeholder="you@example.com"></label>
        <label><span class="req">Phone number</span><span class="phone"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option><option value="+65">🇸🇬 +65</option><option value="+61">🇦🇺 +61</option></select><input name="phone" inputmode="tel" maxlength="15" autocomplete="tel-national" placeholder="98765 43210"></span></label>
        <label><span class="req">I am a</span><select name="role"><option value="">Choose…</option><option>Student</option><option>Working professional</option><option>Career switcher</option><option>Hiring manager / recruiter</option><option>Other</option></select></label>
        <label><span>Interested in</span><select name="interest"><option value="">Not sure yet</option><option>Product management</option><option>Data engineering</option><option>Generative AI</option></select></label>
        <label class="chk"><input type="checkbox" name="consent"> <span>I agree that SkillNavora may contact me about learning resources and programs. <a href="privacy.html" target="_blank" rel="noopener" data-nogate>Privacy policy</a></span></label>
        <div class="notice" id="gate-msg" hidden></div>
        <button class="btn btn-primary" type="submit">Unlock access</button>
      </form></div></div>`;
    document.body.appendChild(modal);
    const base = document.body.dataset.root || "";
    modal.querySelectorAll("a[href='privacy.html']").forEach(a => a.setAttribute("href", base + "privacy.html"));
    const closeGate = () => { modal.classList.remove("open"); if (modal.dataset.readerGate && !has()) location.href = (document.body.dataset.root || "") + "index.html"; };
    modal.addEventListener("click", e => { if (e.target === modal || e.target.closest("[data-gate-close]")) closeGate(); });
    document.addEventListener("keydown", e => { if (e.key === "Escape") modal.classList.remove("open"); });
    const f = modal.querySelector("#f-gate"), msg = modal.querySelector("#gate-msg");
    const say = t => { msg.className = "notice error"; msg.textContent = t; msg.hidden = !t; };
    f.addEventListener("submit", async e => {
      e.preventDefault();
      const v = n => f.elements[n].value.trim();
      if (!/\p{L}.*\p{L}/u.test(v("name"))) return say("Please enter your full name.");
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(v("email"))) return say("Please enter a valid email.");
      const ph = window.SNphone ? window.SNphone(f.elements.cc.value, v("phone")) : { ok: v("phone").replace(/\D/g, "").length >= 7, value: (f.elements.cc.value + " " + v("phone")).trim(), msg: "Please enter a valid phone number." };
      if (!ph.ok) return say(ph.msg);
      if (!v("role")) return say("Please choose who you are.");
      if (!f.elements.consent.checked) return say("Please tick the box to continue.");
      say("");
      const b = f.querySelector("button[type=submit]"), t = b.textContent; b.disabled = true;
      // Confirm with a one-time code (email or text message) before unlocking (switch: AUTH.verifyEmail in assets/config.js).
      let tok = null;
      if (typeof AUTH === "undefined" || AUTH.verifyEmail !== false) {
        b.textContent = "Sending a code…";
        try {
          if (!window.SNverify) await loadScript(ROOT() + "assets/verify.js");
          tok = (await window.SNverify.choose({ email: v("email"), phone: ph.value, name: v("name") })).token;
        } catch (err) {
          b.disabled = false; b.textContent = t;
          return say(err && err.cancelled ? "Please confirm with the code to unlock the resources." : (err && err.message) || "We could not check your details. Please try again.");
        }
      }
      b.textContent = "Unlocking…";
      const row = { kind: "resource", first_name: v("name"), email: v("email"), phone: ph.value, role: v("role"),
        message: ("[Resource access] " + (pending ? pending.label : "") + (v("interest") ? " | Interested in: " + v("interest") : "") + " | Page: " + location.pathname).slice(0, 1900) };
      try { if (window.SNsaveLead) await window.SNsaveLead(row, tok); } catch {}
      set(KEY, JSON.stringify({ t: Date.now(), n: v("name").split(" ")[0] }));
      b.disabled = false; b.textContent = t; f.reset(); modal.classList.remove("open");
      toast("Access unlocked. Thank you!");
      window.dispatchEvent(new Event("sn-access"));
      if (pending && modal.dataset.readerGate) { pending = null; modal.dataset.readerGate = ""; return; }
      if (pending) { const p = pending; pending = null; pending0 = p.label; if (p.href) go(p.href, p.blank); }
    });
  };
  const toast = text => { const d = document.createElement("div"); d.className = "gate-toast"; d.textContent = text; document.body.appendChild(d); setTimeout(() => d.remove(), 3200); };
  const go = (href, blank) => { if (sameOriginPdf(href) && canInline()) return openPdf(href, pending0); href = withTag(href); if (blank) { const w = window.open(href, "_blank", "noopener"); if (!w) location.href = href; } else location.href = href; };
  const ask = a => {
    if (!modal) build();
    pending = { href: a.href, blank: a.target === "_blank" || /\.(pdf)(?:[?#]|$)/i.test(a.href), label: labelOf(a) };
    modal.querySelector("#gate-res").innerHTML = pending.label ? `<div class="gate-chip">Opening: <b></b></div>` : "";
    const b = modal.querySelector(".gate-chip b"); if (b) b.textContent = pending.label;
    modal.classList.add("open"); setTimeout(() => modal.querySelector("input[name=name]").focus(), 30);
  };

  // Opening a document directly (a bookmark, a shared link, typing the address) asks for details first too.
  // Closing the form without giving details sends the visitor back, so the document is not left open.
  if (PAYWALL && /\/read(\.html)?$/.test(location.pathname) && READ_DOC.test(location.search)) {
    const f = fileOf(location.href); if (f) canOpen(f).then(ok => { if (!ok) location.replace(ROOT() + "buy.html?for=" + encodeURIComponent(f)); });
  } else if (/\/read(\.html)?$/.test(location.pathname) && READ_DOC.test(location.search) && !/doc=[^&]*\.pdf(?:&|$)/i.test(location.search) && !isAdmin() && !has()) {
    const label = decodeURIComponent((location.search.match(/doc=([^&]+)/) || [])[1] || "").split("/").pop().replace(/\.pdf$/i, "").replace(/[-_]+/g, " ");
    const fake = { href: location.href, target: "", dataset: {}, textContent: label, getAttribute: () => location.href };
    document.addEventListener("DOMContentLoaded", () => { ask(fake); modal.dataset.readerGate = "1"; });
  }
  document.addEventListener("click", e => {
    if (e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey) return;
    const a = e.target.closest("a"); if (!a || !gated(a)) return;
    const paid = PAYWALL ? fileOf(a.href) : "";
    if (paid) {
      e.preventDefault();
      canOpen(paid).then(ok => {
        if (!ok) return toBuy(paid);
        if (sameOriginPdf(a.href) && canInline()) return openPdf(a.href, labelOf(a));
        if (a.target === "_blank") { const w = window.open(a.href, "_blank", "noopener"); if (!w) location.href = a.href; } else location.href = a.href;
      });
      return;
    }
    if (has()) { if (/github\.io$|netlify\.app$/i.test(new URL(a.href, location.href).hostname)) { e.preventDefault(); go(a.href, a.target === "_blank"); } return; }
    e.preventDefault(); ask(a);
  }, true);
  // Middle-click / context menu on gated links ask too
  document.addEventListener("auxclick", e => { const a = e.target.closest && e.target.closest("a"); if (a && gated(a) && !has() && e.button === 1) { e.preventDefault(); ask(a); } }, true);
  // Pages that hold full class content lock themselves (blurred) until the visitor gives details; admins and returning visitors skip it.
  const lockPage = el => {
    if (has() || el.classList.contains("sn-locked")) return;
    if (/\/read(\.html)?$/.test(location.pathname) && /doc=[^&]*\.pdf(?:&|$)/i.test(location.search)) return;   // PDFs: assets/pdf-request.js handles these
    const label = el.getAttribute("data-gate-lock") || "this page";
    if (!document.getElementById("sn-lock-css")) { const st = document.createElement("style"); st.id = "sn-lock-css";
      st.textContent = ".sn-locked{filter:blur(7px);pointer-events:none;user-select:none;max-height:75vh;overflow:hidden}.sn-lockbar{position:sticky;top:90px;z-index:60;max-width:560px;margin:24px auto -140px;background:#fff;color:#17142E;border:2px solid var(--brand,#6C4CF5);border-radius:16px;padding:18px 20px;text-align:center;box-shadow:0 18px 50px rgba(30,20,80,.25)}.sn-lockbar p{margin:6px 0 12px;color:#4a5270}"; document.head.appendChild(st); }
    el.classList.add("sn-locked");
    const bar = document.createElement("div"); bar.className = "sn-lockbar"; bar.setAttribute("data-nogate", "");
    bar.innerHTML = "<b style=\"font-size:18px\">Free access: enter your details to read the classes</b><p>Tell us a little about you once. Then every class and tab opens. PDFs are shared on request.</p><button type=\"button\" class=\"btn btn-primary\">Unlock free access</button>";
    el.parentNode.insertBefore(bar, el);
    const open = () => { if (!modal) build(); pending = { href: "", blank: false, label }; modal.querySelector("#gate-res").innerHTML = '<div class="gate-chip">Opening: <b></b></div>'; modal.querySelector(".gate-chip b").textContent = label; modal.classList.add("open"); setTimeout(() => modal.querySelector("input[name=name]").focus(), 30); };
    bar.querySelector("button").addEventListener("click", open);
    window.addEventListener("sn-access", () => { el.classList.remove("sn-locked"); bar.remove(); }, { once: true });
    open();
  };
  const initLocks = () => document.querySelectorAll("[data-gate-lock]").forEach(lockPage);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initLocks); else initLocks();
  window.SNgate = { has, ask: href => { const a = document.createElement("a"); a.href = href; ask(a); } };
})();
