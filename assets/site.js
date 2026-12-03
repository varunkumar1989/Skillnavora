/* Shared behaviour for every page. Settings live in assets/config.js. */
(function () {
  const S = typeof SITE !== "undefined" ? SITE : {};
  const C = typeof COURSES !== "undefined" ? COURSES : [];
  const $ = id => document.getElementById(id);
  const R = document.body.dataset.root || "";            // "" or "../" for pages in sub-folders
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const num = v => { const d = String(v || "").replace(/\D/g, ""); return d.length === 10 ? "91" + d : d; };
  const url = v => !v ? "" : /^https?:\/\//.test(v) ? v : "https://" + v.replace(/^\/+/, "");
  const phone = num(S.phone), wa = num(S.whatsapp), booking = url(S.booking);
  const waLink = t => wa ? "https://wa.me/" + wa + "?text=" + encodeURIComponent(t) : (S.email ? "mailto:" + S.email : R + "contact.html");
  const pretty = d => d.length === 12 && d.startsWith("91") ? "+91 " + d.slice(2, 7) + " " + d.slice(7) : "+" + d;
  const ext = h => /^https?:|^mailto:/.test(h) ? ' target="_blank" rel="noopener"' : "";
  window.SNsite = { esc, waLink, R };

  /* ---- Theme toggle (remembers the choice) ---- */
  const root = document.documentElement;
  const sysDark = () => matchMedia("(prefers-color-scheme: dark)").matches;
  document.querySelectorAll(".theme").forEach(b => b.addEventListener("click", () => {
    const cur = root.dataset.theme || (sysDark() ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark";
    root.dataset.theme = next;
    try { localStorage.setItem("theme", next); } catch (e) {}
  }));

  /* ---- Menu: drop-downs and phone menu ---- */
  const nav = $("nav"), burger = $("burger");
  // The open phone menu fills the screen below the header.
  const fit = () => { if (nav.classList.contains("open")) nav.style.height = Math.max(200, innerHeight - nav.parentNode.closest(".top").getBoundingClientRect().bottom) + "px"; };
  if (burger) burger.addEventListener("click", () => { const o = nav.classList.toggle("open"); burger.setAttribute("aria-expanded", o); document.body.style.overflow = o ? "hidden" : ""; document.body.classList.toggle("menu-open", o); nav.style.height = ""; fit(); });
  addEventListener("resize", fit);
  const hoverMode = matchMedia("(hover: hover) and (min-width: 1021px)").matches;
  let lastScroll = 0; addEventListener("scroll", () => { lastScroll = Date.now(); }, { passive: true });
  document.querySelectorAll(".dd").forEach(dd => {
    const btn = dd.querySelector("button");
    btn.addEventListener("click", e => {
      e.stopPropagation();
      // With a mouse the menu is already open from hovering, so a click keeps it open.
      const open = hoverMode || !dd.hasAttribute("data-open");
      document.querySelectorAll(".dd[data-open]").forEach(x => { x.removeAttribute("data-open"); x.querySelector("button").setAttribute("aria-expanded", "false"); });
      if (open) { dd.setAttribute("data-open", ""); btn.setAttribute("aria-expanded", "true"); }
    });
    if (hoverMode) {
      // Stay open while the page scrolls under the pointer; close shortly after the pointer really leaves.
      let t;
      const shut = () => { dd.removeAttribute("data-open"); btn.setAttribute("aria-expanded", "false"); };
      dd.addEventListener("mouseenter", () => { clearTimeout(t); document.querySelectorAll(".dd[data-open]").forEach(x => { if (x !== dd) x.removeAttribute("data-open"); }); dd.setAttribute("data-open", ""); btn.setAttribute("aria-expanded", "true"); });
      dd.addEventListener("mouseleave", () => { if (Date.now() - lastScroll < 500) return; clearTimeout(t); t = setTimeout(() => { if (!dd.matches(":hover")) shut(); }, 250); });
      document.addEventListener("mousemove", e => { if (dd.hasAttribute("data-open") && !dd.contains(e.target) && Date.now() - lastScroll > 500) { clearTimeout(t); t = setTimeout(() => { if (!dd.matches(":hover")) shut(); }, 250); } }, { passive: true });
    }
  });
  document.addEventListener("click", () => document.querySelectorAll(".dd[data-open]").forEach(x => x.removeAttribute("data-open")));
  // Fly-out sub-menus: hover opens them on desktop; a tap or click toggles them (touch and mobile menu).
  document.querySelectorAll(".dd-subt").forEach(b => b.addEventListener("click", e => {
    e.stopPropagation(); e.preventDefault();
    const sub = b.parentNode, open = !sub.hasAttribute("data-sub-open");
    sub.parentNode.querySelectorAll(".dd-sub[data-sub-open]").forEach(x => { x.removeAttribute("data-sub-open"); x.firstElementChild.setAttribute("aria-expanded", "false"); });
    if (open) { sub.setAttribute("data-sub-open", ""); b.setAttribute("aria-expanded", "true"); }
  }));
  document.addEventListener("keydown", e => { if (e.key === "Escape") document.querySelectorAll(".dd[data-open]").forEach(x => x.removeAttribute("data-open")); });
  // On phones the menu groups start open, so every option is visible without a tap. A tap still folds a group.
  if (matchMedia("(max-width: 1020px)").matches) document.querySelectorAll(".dd-sub").forEach(sub => { sub.setAttribute("data-sub-open", ""); sub.firstElementChild.setAttribute("aria-expanded", "true"); });

  /* ---- "Log in" becomes "My learning" when signed in ---- */
  const nl = $("nav-login");
  // Signed in: show "My courses" and an avatar menu, in the style of a learning platform.
  try {
    const key = nl && Object.keys(localStorage).find(k => /^sb-.+-auth-token$/.test(k));
    const ses = key && JSON.parse(localStorage.getItem(key)), u = ses && (ses.user || (ses.currentSession || {}).user);
    if (u) {
      const md = u.user_metadata || {}, nm = md.full_name || md.name || u.email || "?", pic = md.avatar_url || md.picture;
      nl.classList.add("signed"); nl.setAttribute("aria-label", "Account menu for " + nm);
      nl.querySelector("span").outerHTML = pic ? `<img class="ava" src="${esc(pic)}" alt="" width="32" height="32" referrerpolicy="no-referrer">` : `<span class="ava">${esc(nm.trim()[0].toUpperCase())}</span>`;
      const menu = nl.parentNode.querySelector(".dd-menu");
      menu.innerHTML = `<div class="who-m"><b>${esc(nm)}</b><small>${esc(u.email || "")}</small></div>
        <a href="${R}lms.html?tab=courses"><span><b>My courses</b></span></a><a href="${R}lms.html"><span><b>Dashboard</b></span></a>
        <a href="${R}lms.html?tab=handbook"><span><b>PM Handbook</b></span></a><a href="${R}lms.html?tab=achievements"><span><b>Achievements</b></span></a>
        <a href="${R}admin.html"><span><b>Admin panel</b></span></a><a href="#" data-out><span><b>Log out</b></span></a>`;
      menu.querySelector("[data-out]").addEventListener("click", e => { e.preventDefault(); try { localStorage.removeItem(key); } catch {} location.href = R + "index.html"; });
      const mc = document.createElement("a"); mc.className = "my-courses"; mc.href = R + "lms.html?tab=courses"; mc.textContent = "My courses";
      nl.parentNode.parentNode.insertBefore(mc, nl.parentNode);
    }
  } catch (e) {}

  /* ---- WhatsApp, counselling and enrol links ---- */
  const w = $("wa");
  if (w && wa) { w.href = waLink("Hi SkillNavora, I'd like to know more about your programs."); w.hidden = false; }
  const cf = $("callfab"), tel = String(S.phone || "").replace(/\D/g, "");
  if (cf && tel) { cf.href = "tel:+" + (tel.length === 10 ? "91" + tel : tel); cf.hidden = false; }
  document.querySelectorAll("[data-wa]").forEach(a => { a.href = waLink(a.dataset.wa || "Hi SkillNavora"); if (/^https?:/.test(a.href)) { a.target = "_blank"; a.rel = "noopener"; } });
  document.querySelectorAll("[data-counsel]").forEach(a => { a.href = "#counselling"; a.removeAttribute("target"); });
  // "Enroll now" opens the application form for that program.
  const enrollHref = c => R + "apply.html?program=" + encodeURIComponent(c.id);
  document.querySelectorAll("[data-enroll]").forEach(a => { const c = C.find(x => x.id === a.dataset.enroll); if (c) a.href = enrollHref(c); });

  /* ---- Announcement pill ---- */
  const ann = $("announce");
  if (ann) { if (S.announcement) { ann.querySelector("b").textContent = S.announcement; if (S.announcementLink) ann.href = R + S.announcementLink; ann.hidden = false; } }

  /* ---- Countdown ---- */
  const left = d => { const ms = new Date(d) - Date.now(); if (!(ms > 0)) return null; const s = Math.floor(ms / 1000);
    return Math.floor(s / 86400) + "d : " + Math.floor(s % 86400 / 3600) + "h : " + String(Math.floor(s % 3600 / 60)).padStart(2, "0") + "m : " + String(s % 60).padStart(2, "0") + "s"; };
  // Free launch offer: a programme whose fee is "$0" / "₹0" shows as free for the first 100 learners.
  const FREE_NOTE = "first 100 learners, till 27 January 2027";
  const isFree = c => /^\D*0$/.test(String(c.feeINR || c.fee || "").replace(/[\s,]/g, "")) && !!(c.feeINR || c.fee);
  // Fee strip on the learning pages of paid programmes: fee, next cohort and a link to the programme page.
  document.querySelectorAll("[data-fee-course]").forEach(el => {
    const c = C.find(x => x.id === el.dataset.feeCourse); if (!c) return;
    const fee = isFree(c) ? `Free (₹0 / $0) for the ${FREE_NOTE}` : c.feeINR ? `${esc(c.feeINR)}${c.fee ? " (about " + esc(c.fee) + ")" : ""}` : (c.fee ? esc(c.fee) : "shared when enrolment opens");
    el.innerHTML = `<span><b>Fee:</b> ${fee}</span><span><b>Next cohort:</b> ${esc(c.start || "dates announced soon")}</span>`
      + `<a href="${R}${esc(c.page)}">Programme details and how to apply →</a>`;
    el.hidden = false;
  });
  // Fee text: rupees first, then the approximate USD price. A struck-through earlier price shows only if one is set
  // in config.js (use it only for a price you have actually charged).
  function feeHtml(c) {
    if (isFree(c)) return `<b>Free</b> · ₹0 / $0 for the ${FREE_NOTE}`;
    const main = c.feeINR ? `${esc(c.feeINR)}${c.fee ? " (about " + esc(c.fee) + ")" : ""}` : esc(c.fee);
    const was = (c.feeWasINR || c.feeWas) ? `<s>${esc(c.feeWasINR || c.feeWas)}</s> ` : "";
    return was + `<b>${main}</b>`;
  }
  function strip(c) {
    if (c.deadline && left(c.deadline)) return `Enrolment closes in <span class="cd" data-deadline="${esc(c.deadline)}">${left(c.deadline)}</span>`;
    const eb = typeof OFFERS !== "undefined" && c.earlyBird && OFFERS.earlyBirdEnds;
    if (eb && left(eb)) return `Early-bird ends in <span class="cd" data-deadline="${esc(eb)}">${left(eb)}</span>`;
    if (c.start) return `Next cohort starts <b>${esc(c.start)}</b>`;
    return "Applications open · start date announced soon";
  }
  setInterval(() => document.querySelectorAll("[data-deadline]").forEach(el => { el.textContent = left(el.dataset.deadline) || "closed"; }), 1000);

  /* ---- Course cover art ---- */
  const PAL = [["#0f1f1c", "#5b3df5", "#a78bfa"], ["#0f1f1c", "#3b4fd8", "#67e8f9"], ["#0f1f1c", "#0e7490", "#34d399"]];
  // Course icons: rocket (product), chart (data engineering), sparkles (GenAI)
  const ART = {
    "ai-pm": p => `<g transform="rotate(40)"><path d="M-7 18Q0 44 7 18Z" fill="#a78bfa"/><path d="M-3.5 18Q0 33 3.5 18Z" fill="#67e8f9"/><path d="M-12 6L-24 20L-12 17Z" fill="${p[2]}"/><path d="M12 6L24 20L12 17Z" fill="${p[2]}"/><path d="M0-36C13-24 15-6 12 18H-12C-15-6-13-24 0-36Z" fill="#fff"/><path d="M0-36C6-30 9-24 10-18H-10C-9-24-6-30 0-36Z" fill="#a78bfa"/><circle cy="-4" r="6.5" fill="${p[0]}" stroke="#22d3ee" stroke-width="2.5"/></g>`,
    "ai-de": p => `<g><rect x="-30" y="6" width="11" height="22" rx="2" fill="#fff" fill-opacity=".85"/><rect x="-14" y="-6" width="11" height="34" rx="2" fill="#a78bfa"/><rect x="2" y="-16" width="11" height="44" rx="2" fill="#fff" fill-opacity=".85"/><rect x="18" y="-28" width="11" height="56" rx="2" fill="#22d3ee"/><path d="M-26-4L-8-18L8-12L24-36" fill="none" stroke="#67e8f9" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><g fill="#67e8f9"><circle cx="-26" cy="-4" r="3.5"/><circle cx="-8" cy="-18" r="3.5"/><circle cx="8" cy="-12" r="3.5"/><circle cx="24" cy="-36" r="3.5"/></g></g>`,
    "genai-launchpad": p => `<g><path d="M-4-30C-1-10 4-5 24-2C4 1-1 6-4 26C-7 6-12 1-32-2C-12-5-7-10-4-30Z" fill="#fff"/><path d="M22-34C23-26 25-24 33-23C25-22 23-20 22-12C21-20 19-22 11-23C19-24 21-26 22-34Z" fill="#a78bfa"/><path d="M20 12C21 18 22 19 28 20C22 21 21 22 20 28C19 22 18 21 12 20C18 19 19 18 20 12Z" fill="#34d399"/></g>`,
    compass: p => `<path d="M0-38l8 30-8 8-8-8z" fill="${p[2]}"/><path d="M0 38l-8-30 8-8 8 8z" fill="#fff"/><circle r="5" fill="${p[0]}" stroke="${p[2]}" stroke-width="3"/>`
  };
  window.SNcover = (i, title, badge) => { const p = PAL[i % PAL.length];
    return `<div class="cover"><svg class="art" viewBox="0 0 400 210" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="cg${i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${p[0]}"/><stop offset="1" stop-color="${p[1]}"/></linearGradient></defs><rect width="400" height="210" fill="url(#cg${i})"/><circle cx="330" cy="40" r="120" fill="${p[2]}" opacity=".18"/><circle cx="360" cy="180" r="70" fill="#fff" opacity=".08"/><g transform="translate(300 118)"><circle r="50" fill="#fff" fill-opacity=".07" stroke="#fff" stroke-opacity=".35" stroke-width="2"/>${ART[(C.find(c => c.name === title) || {}).id] ? ART[(C.find(c => c.name === title) || {}).id](p) : ART.compass(p)}</g></svg>${badge ? `<span class="ribbon">${esc(badge)}</span>` : ""}<span class="ct">${esc(title)}</span></div>`; };

  /* ---------- Resources for AI Tools: every tool from all programs, with its website ---------- */
  const TLK = typeof TOOL_LINKS !== "undefined" ? TOOL_LINKS : {};
  const toolsHtml = groups => { const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return ""; } };
    return Object.entries(groups).map(([n, ts]) => `<div class="card"><h3>${esc(n)}</h3><div class="chips">${[...ts].map(t => TLK[t]
      ? `<a class="tl" href="${esc(TLK[t])}" target="_blank" rel="noopener noreferrer"><b>${esc(t)} <i aria-hidden="true">↗</i></b><small>${esc(host(TLK[t]))}</small></a>` : `<span>${esc(t)}</span>`).join("")}</div></div>`).join(""); };
  if ($("res-tools")) {
    const groups = {};
    C.forEach(c => (c.toolGroups || []).forEach(g => { (groups[g.name] = groups[g.name] || new Set()); g.tools.forEach(t => groups[g.name].add(t)); }));
    $("res-tools").innerHTML = toolsHtml(groups);
  }
  /* Per-program tool lists on the public Resources & AI tools page */
  document.querySelectorAll("[data-res-tools]").forEach(el => {
    const c = C.find(x => x.id === el.dataset.resTools), groups = {};
    ((c && c.toolGroups) || []).forEach(g => { groups[g.name] = new Set(g.tools); });
    el.innerHTML = toolsHtml(groups);
  });

  /* ---- Program cards ---- */
  const cl = $("courses");
  if (cl) cl.innerHTML = C.map((c, i) => `<article class="course">
    ${SNcover(i, c.name, c.badge)}
    <div class="strip"><span>${strip(c)}</span>${c.cohort ? `<span class="tag g">${esc(c.cohort)}</span>` : ""}</div>
    <div class="body"><h3>${esc(c.name)}</h3><p>${esc(c.short)}</p>
      <div class="facts">${[c.duration, c.format].filter(Boolean).map(f => `<span>${esc(f)}</span>`).join("")}</div>${c.fee ? `<p class="feeline">${feeHtml(c)}</p>` : ""}
      <div class="acts"><a class="btn btn-primary btn-sm" href="${R + esc(c.page)}">Learn more →</a><a class="btn btn-line btn-sm" href="${esc(enrollHref(c))}">Enroll now</a></div></div></article>`).join("");

  /* ---- Program menu (keeps names in sync with config) ---- */
  document.querySelectorAll("[data-course-name]").forEach(el => { const c = C.find(x => x.id === el.dataset.courseName); if (c) el.textContent = c.name; });

  /* ---- Career support ---- */
  const sup = $("support");
  const SUP_ICO = ['<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h6"/>', '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>', '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>', '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/>'];
  if (sup && typeof SUPPORT !== "undefined") sup.innerHTML = SUPPORT.map((s, i) => `<div class="card"><div class="ico${i % 2 ? " g" : ""}"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${SUP_ICO[i % 4]}</svg></div><h3>${esc(s.title)}</h3><p>${esc(s.text)}</p></div>`).join("");

  /* ---- Public events ---- */
  const EV = typeof EVENTS !== "undefined" ? EVENTS.filter(e => e && e.title && e.date) : [];
  const evCard = (e, past) => { const d = new Date(e.date + "T00:00:00");
    const reg = e.register ? url(e.register) : waLink("Hi SkillNavora, please register me for " + e.title + " on " + e.date + ".");
    return `<div class="event"><div class="top-row"><div class="cal"><small>${d.toLocaleDateString("en-IN", { month: "short" })}</small><b>${d.getDate()}</b></div><div><h4>${esc(e.title)}</h4>${e.time ? `<div class="meta">${esc(e.time)}</div>` : ""}${e.text ? `<p class="meta" style="margin:6px 0 0">${esc(e.text)}</p>` : ""}</div></div>
      <div class="bottom">${past ? '<span class="meta">Completed</span>' : `<span>Free</span><a class="btn btn-primary btn-sm" href="${esc(reg)}" target="_blank" rel="noopener">Register</a>`}</div></div>`; };
  const today = new Date(); today.setHours(0, 0, 0, 0);
  if ($("pub-events")) {
    const up = EV.filter(e => new Date(e.date + "T00:00:00") >= today).sort((a, b) => a.date.localeCompare(b.date));
    const past = EV.filter(e => new Date(e.date + "T00:00:00") < today).sort((a, b) => b.date.localeCompare(a.date));
    $("pub-events").innerHTML = up.length ? up.map(e => evCard(e)).join("") : `<p class="empty" style="grid-column:1/-1">New events are announced soon. <a href="${esc(waLink("Hi SkillNavora, please tell me about upcoming events."))}" target="_blank" rel="noopener">Get updates on WhatsApp</a>.</p>`;
    $("pub-past").innerHTML = past.length ? past.map(e => evCard(e, true)).join("") : '<p class="empty" style="grid-column:1/-1">Past events will appear here.</p>';
  }

  /* ---- Community link ---- */
  document.querySelectorAll("[data-community]").forEach(a => { if (S.community) { a.href = url(S.community); a.target = "_blank"; a.rel = "noopener"; a.hidden = false; } });

  /* ---- Testimonials ---- */
  const tl = $("testimonials-list"), ts = $("testimonials"), T = (typeof TESTIMONIALS !== "undefined" ? TESTIMONIALS : []).filter(t => t && t.quote);
  if (T.length) document.querySelectorAll("[data-reviews-nav]").forEach(a => a.hidden = false);

  /* ---- FAQ with search and categories ---- */
  const fq = $("faq");
  if (fq && typeof FAQS !== "undefined") {
    const cats = ["All", ...new Set(FAQS.map(f => f.c))];
    $("faq-chips").innerHTML = cats.map((c, i) => `<button type="button" aria-pressed="${i === 0}" data-c="${esc(c)}">${esc(c)}</button>`).join("");
    fq.innerHTML = FAQS.map(f => `<details data-c="${esc(f.c)}"><summary><span class="tag">${esc(f.c)}</span><b>${esc(f.q)}</b></summary><p>${esc(f.a)}</p></details>`).join("") + '<p class="faq-empty" hidden>No questions match. Try another word, or ask us on WhatsApp.</p>';
    let cat = "All";
    const apply = () => { const q = $("faq-q").value.trim().toLowerCase(); let n = 0;
      fq.querySelectorAll("details").forEach(d => { const ok = (cat === "All" || d.dataset.c === cat) && (!q || d.textContent.toLowerCase().includes(q)); d.hidden = !ok; if (ok) n++; });
      fq.querySelector(".faq-empty").hidden = n > 0; };
    $("faq-q").addEventListener("input", apply);
    $("faq-chips").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; cat = b.dataset.c; $("faq-chips").querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); apply(); });
  }

  /* ---- Program page ---- */
  const pid = document.body.dataset.course, P = C.find(x => x.id === pid);
  if (P) {
    const set = (id, h) => { const el = $(id); if (el) el.innerHTML = h; };
    set("p-name", esc(P.name)); set("p-tagline", esc(P.tagline));
    set("p-fine", P.deadline && left(P.deadline) ? `⚡ Enrolment closes in <b data-deadline="${esc(P.deadline)}">${left(P.deadline)}</b>` : P.start ? `⚡ ${P.cohort ? esc(P.cohort) + " · " : ""}Live classes start <b>${esc(P.start)}</b>` : "⚡ Applications are open. Talk to a counsellor to reserve your seat.");
    set("p-facts", [["Duration", P.duration], ["Format", P.format], ["Time needed", P.effort], ["Next cohort", P.start || "Dates announced soon"]].map(([k, v]) => `<div class="fact"><small>${k}</small><b>${esc(v || "—")}</b></div>`).join(""));
    set("p-outcomes", (P.outcomes || []).map(x => `<li>${esc(x)}</li>`).join(""));
    set("p-curriculum", (P.curriculum || []).map((m, i) => `<details class="mod"${i === 0 ? " open" : ""}><summary><span class="n">${String(i + 1).padStart(2, "0")}</span><span>${esc(m.title)}</span></summary><ul>${(m.topics || []).map(t => `<li>${esc(t)}</li>`).join("")}</ul></details>`).join(""));
    set("p-projects", (P.projects || []).map((x, i) => `<div class="card"><div class="ico${i % 2 ? " g" : ""}"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2l3 7h7l-5.5 4.5L18 21l-6-4-6 4 1.5-7.5L2 9h7z"/></svg></div><h3>${esc(x)}</h3></div>`).join(""));
    if ($("p-cover")) $("p-cover").innerHTML = SNcover(C.indexOf(P), P.name, P.badge);
    set("p-glance", [["Duration", P.duration], ["Format", P.format], ["Time needed", P.effort], ["Fee", isFree(P) ? "Free (₹0 / $0), " + FREE_NOTE : (P.feeINR || P.fee) && ((P.feeINR || P.fee) + (P.feeINR && P.fee ? " (about " + P.fee + ")" : ""))], ["Next cohort", P.start || "Dates announced soon"]]
      .filter(x => x[1]).map(([k, v]) => `<li><small>${esc(k)}</small><b>${esc(v)}</b></li>`).join(""));
    if (isFree(P)) set("p-price", `Free <small class="inr">₹0 / $0 · ${FREE_NOTE}</small>`); else set("p-price", ((P.feeINR || P.fee) ? ((P.feeWasINR || P.feeWas) ? `<s>${esc(P.feeWasINR || P.feeWas)}</s> ` : "") + esc(P.feeINR || P.fee) : "Fees on request") + (P.feeINR && P.fee ? `<small class="inr">about ${esc(P.fee)} · EMI options available</small>` : ""));
    if (P.earlyBird && $("p-early")) { $("p-early").textContent = "🎉 " + P.earlyBird; $("p-early").hidden = false; }
    set("p-feenote", esc(P.feeNote || (P.fee ? "Talk to a counsellor about payment options." : "Fees are shared when enrolment opens. Talk to a counsellor for details.")));
    set("p-schedule", [["Cohort", P.cohort || "Next cohort"], ["Starts", P.start || "Dates announced soon"], ["Duration", P.duration], ["Format", P.format], ["Time needed", P.effort]].map(([k, v]) => `<li><span class="meta" style="min-width:110px;display:inline-block">${k}</span> <b>${esc(v || "—")}</b></li>`).join(""));
  }

  /* ---- Sticky enrol bar ---- */
  const st = $("sticky");
  if (st) {
    const c = P || C[0];
    if (c) {
      st.querySelector(".cohort span").textContent = c.cohort || "Enrolling";
      st.querySelector(".info b").textContent = c.name;
      st.querySelector(".info span").textContent = [c.duration, c.format, c.start ? "Starts " + c.start : ""].filter(Boolean).join(" · ");
      st.querySelector("[data-st-enroll]").href = enrollHref(c); st.querySelector("[data-st-enroll]").removeAttribute("target");
      st.querySelector("[data-st-counsel]").href = "#counselling";
      document.body.classList.add("has-sticky");
      // Appears once the visitor scrolls past the top section, so it never covers it.
      const hero = document.querySelector(".hero");
      const sync = () => st.classList.toggle("show", !hero || hero.getBoundingClientRect().bottom < 80);
      addEventListener("scroll", sync, { passive: true }); sync();
    }
  }

  document.querySelectorAll("[data-li]").forEach(a => { const u = S.founderLinkedin || S.linkedin; if (u) a.href = u; else a.hidden = true; });

  /* ---- Footer and contact ---- */
  if ($("yr")) $("yr").textContent = new Date().getFullYear();
  const social = $("social");
  const ICO = {
    X: '<path d="M18.9 2H22l-6.8 7.8L23 22h-6.2l-4.9-6.4L6.3 22H3.2l7.3-8.3L1 2h6.4l4.4 5.8zM17.8 20h1.7L6.3 3.9H4.5z"/>',
    Instagram: '<path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.3.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zm0 4.7a5.1 5.1 0 1 0 0 10.2 5.1 5.1 0 0 0 0-10.2zm0 8.4a3.3 3.3 0 1 1 0-6.6 3.3 3.3 0 0 1 0 6.6zm5.3-9.8a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4z"/>',
    LinkedIn: '<path d="M20.4 2H3.6A1.6 1.6 0 0 0 2 3.6v16.8A1.6 1.6 0 0 0 3.6 22h16.8a1.6 1.6 0 0 0 1.6-1.6V3.6A1.6 1.6 0 0 0 20.4 2zM8 19H5V9.5h3zM6.5 8.2a1.7 1.7 0 1 1 0-3.5 1.7 1.7 0 0 1 0 3.5zM19 19h-3v-4.6c0-1.1 0-2.5-1.5-2.5S12.8 13 12.8 14.3V19h-3V9.5h2.9v1.3a3.2 3.2 0 0 1 2.9-1.6c3.1 0 3.6 2 3.6 4.7z"/>',
    YouTube: '<path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.8 15.1V8.9l5.7 3.1z"/>',
    Facebook: '<path d="M22 12a10 10 0 1 0-11.6 9.9v-7H7.9V12h2.5V9.8c0-2.5 1.5-3.9 3.8-3.9 1.1 0 2.2.2 2.2.2v2.5h-1.3c-1.2 0-1.6.8-1.6 1.6V12h2.8l-.4 2.9h-2.4v7A10 10 0 0 0 22 12z"/>'
  };
  if (social) [["X", url(S.twitter)], ["Instagram", url(S.instagram)], ["LinkedIn", url(S.linkedin)], ["YouTube", url(S.youtube)], ["Facebook", url(S.facebook)]].filter(x => x[1])
    .forEach(([n, u]) => social.insertAdjacentHTML("beforeend", `<a href="${esc(u)}" target="_blank" rel="noopener" aria-label="SkillNavora on ${n === "X" ? "X (Twitter)" : n}" title="${n === "X" ? "X (Twitter)" : n}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">${ICO[n]}</svg></a>`));
  const fc = $("fcontact");
  if (fc) fc.innerHTML = [S.email ? `<li><a href="mailto:${esc(S.email)}">${esc(S.email)}</a></li>` : "", phone ? `<li><a href="tel:+${phone}">${pretty(phone)}</a></li>` : "", S.address ? `<li>${esc(S.address)}</li>` : ""].join("");
  const ICON = { mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>', phone: '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.5c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>', chat: '<path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.4L3 21l2.1-5.7A8.5 8.5 0 1 1 21 11.5z"/>', cal: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M8 2v4M16 2v4"/>', pin: '<path d="M21 10c0 7-9 13-9 13S3 17 3 10a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>' };
  const clist = $("clist");
  if (clist) {
    const add = (ic, label, text, href) => clist.insertAdjacentHTML("beforeend", `<li>${href ? `<a href="${esc(href)}"${ext(href)}>` : "<div>"}<span class="ci"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${ICON[ic]}</svg></span><span><small>${label}</small><b>${esc(text)}</b></span>${href ? "</a>" : "</div>"}</li>`);
    if (wa) add("chat", "WhatsApp", "Chat with us", waLink("Hi SkillNavora, I'd like to know more."));
    add("cal", "Counselling", "Book a free counselling session", booking || waLink("Hi SkillNavora, I'd like a free counselling session."));
    if (phone) add("phone", "Call", pretty(phone), "tel:+" + phone);
    if (S.email) add("mail", "Email", S.email, "mailto:" + S.email);
    if (S.address) add("pin", "Address", S.address);
  }
  const form = $("form"), msg = $("msg");
  if (form) {
    form.addEventListener("submit", async e => {
      e.preventDefault(); const d = new FormData(form), topic = d.get("interest") || "General";
      const v = k => String(d.get(k) || "").trim(), phone = v("phone");
      if (!v("name")) { msg.textContent = "Please enter your name."; return; }
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v("email"))) { msg.textContent = "Please enter a valid email."; return; }
      if (!/^[0-9+ ()-]{7,20}$/.test(phone) || phone.replace(/\D/g, "").length < 7) { msg.textContent = "Please enter a valid phone or WhatsApp number."; return; }
      const row = { kind: "contact", first_name: v("name"), email: v("email"), phone,
        role: topic.slice(0, 80), message: [v("company") && "Company: " + v("company"), v("message")].filter(Boolean).join("\n").slice(0, 2000) || null };
      const b = form.querySelector("button[type=submit]"); b.disabled = true; msg.textContent = "Sending…";
      const ok = window.SNsaveLead ? await window.SNsaveLead(row) : false; b.disabled = false;
      if (ok) { msg.textContent = "Thanks, " + row.first_name + "! Your message has been sent. We'll get back to you soon."; form.reset(); return; }
      msg.innerHTML = 'Couldn\'t send right now. <a href="' + waLink("Hi SkillNavora, I'm " + row.first_name + " (" + row.email + "). " + (v("message") || "")) + '" target="_blank" rel="noopener">Send it on WhatsApp instead</a>.';
    });
  }
})();

/* Ask AI side tab: on every page, a tab on the left edge opens AI Studio shortcuts and a quick question box. */
(function () {
  if (document.body.hasAttribute("data-app") || /admin\.html$/.test(location.pathname) || document.getElementById("askai")) return;
  const R = (window.SNsite && window.SNsite.R) || document.body.dataset.root || "";
  const T = [["ai-tutor.html", "💬", "AI Tutor", "Ask any study question"], ["prd-writer.html", "📝", "PRD / BRD / FRD Writer", "Write requirements with AI"],
    ["pm-toolkit.html", "🧰", "AI PM Toolkit", "Discovery, sizing, A/B tests…"], ["speaking-coach.html", "🎤", "Speaking Coach", "English & interviews"],
    ["practice.html", "🎯", "AI mock interview", "Get scored"], ["ai.html", "✨", "All of AI Studio", "Every free AI tool"]];
  const css = document.createElement("style");
  css.textContent = `#askai-tab{position:fixed;left:0;top:50%;transform:translateY(-50%);z-index:9990;writing-mode:vertical-rl;rotate:180deg;border:0;border-radius:0 12px 12px 0;padding:14px 9px;background:linear-gradient(180deg,#54e0c4,#2fbfa6);color:#04211c;font:800 17px/1.1 var(--body,system-ui);letter-spacing:.04em;cursor:pointer;box-shadow:0 8px 24px rgba(10,60,50,.35)}
#askai-tab:hover{padding-left:12px}#askai{position:fixed;left:0;top:0;bottom:0;width:min(340px,88vw);z-index:9995;background:var(--surface,#fff);color:var(--ink,#0d1630);border-right:1px solid var(--line,#e1e6f0);box-shadow:16px 0 50px rgba(13,27,24,.25);transform:translateX(-105%);transition:transform .22s ease;display:flex;flex-direction:column;padding:18px;gap:12px;overflow:auto}
#askai.open{transform:none}#askai-bg{position:fixed;inset:0;z-index:9994;background:rgba(7,16,15,.35);display:none}#askai-bg.open{display:block}
#askai h2{font-size:19px;margin:0}#askai .x{position:absolute;right:12px;top:10px;border:0;background:none;font-size:24px;cursor:pointer;color:inherit}
#askai form{display:flex;flex-direction:column;gap:8px}#askai textarea{min-height:70px;border:1px solid var(--line,#e1e6f0);border-radius:12px;padding:10px 12px;font:inherit;background:var(--bg,#f5f7fc);color:inherit;resize:vertical}
#askai a.t{display:flex;gap:10px;align-items:center;text-decoration:none;color:inherit;border:1px solid var(--line,#e1e6f0);border-radius:12px;padding:9px 12px}#askai a.t:hover{border-color:var(--brand,#6C4CF5)}#askai a.t span{font-size:20px}#askai a.t small{display:block;color:var(--mu,#55607a);font-size:12.5px}
@media (max-width:760px){#askai-tab{top:auto;bottom:16px;left:12px;transform:none;rotate:none;writing-mode:horizontal-tb;border-radius:99px;padding:10px 16px;font-size:14px;box-shadow:0 8px 20px rgba(10,60,50,.3)}#askai-tab:hover{padding-left:16px}body.has-sticky #askai-tab{bottom:92px}}@media print{#askai-tab,#askai{display:none}}`;
  document.head.appendChild(css);
  const tab = document.createElement("button"); tab.id = "askai-tab"; tab.type = "button"; tab.textContent = "✨ AI Studio"; tab.setAttribute("aria-controls", "askai"); tab.setAttribute("aria-expanded", "false");
  const bg = document.createElement("div"); bg.id = "askai-bg";
  const box = document.createElement("aside"); box.id = "askai"; box.setAttribute("aria-label", "AI Studio");
  box.innerHTML = `<button class="x" type="button" aria-label="Close">×</button><div><div class="kicker" style="font-size:12px">Free</div><h2>AI Studio</h2></div>
<div id="askai-quick" style="display:flex;flex-wrap:wrap;gap:6px"><button class="btn btn-line btn-sm" type="button" data-q="What is the fee for AI-First Product Management?">Fee: AI PM</button><button class="btn btn-line btn-sm" type="button" data-q="What is the fee for AI-First Data Engineer?">Fee: Data Eng</button><button class="btn btn-line btn-sm" type="button" data-q="What free courses and resources are there?">Free courses</button><button class="btn btn-line btn-sm" type="button" data-q="Why should I join SkillNavora?">Why join?</button><button class="btn btn-line btn-sm" type="button" data-q="Do you guarantee a job or placement?">Jobs?</button><button class="btn btn-line btn-sm" type="button" data-q="How can I contact SkillNavora?">Contact</button></div>
<div id="askai-ans" role="status" aria-live="polite" hidden style="border:1px solid var(--line,#e1e6f0);border-radius:12px;padding:12px;background:var(--bg,#f5f7fc);font-size:14.5px;line-height:1.55"></div>
<form><textarea maxlength="2000" placeholder="Ask about fees, programmes, free courses, careers… or anything else" aria-label="Your question"></textarea><button class="btn btn-primary btn-sm" type="submit">Get answer →</button></form>
${T.map(([h, i, n, s]) => `<a class="t" href="${R + h}"><span>${i}</span><span><b>${n}</b><small>${s}</small></span></a>`).join("")}`;
  document.body.append(tab, bg, box);
  const set = o => { box.classList.toggle("open", o); bg.classList.toggle("open", o); tab.setAttribute("aria-expanded", o); if (o) setTimeout(() => box.querySelector("textarea").focus(), 60); };
  tab.addEventListener("click", () => set(true)); bg.addEventListener("click", () => set(false)); box.querySelector(".x").addEventListener("click", () => set(false));
  document.addEventListener("keydown", e => { if (e.key === "Escape") set(false); });
  const ta = box.querySelector("textarea");
  box.querySelector("form").addEventListener("submit", e => { e.preventDefault(); const q = ta.value.trim(); const path = location.pathname.split("/").filter(Boolean).slice(-2).join("/");
    const u = new URL(R + "ai-tutor.html", location.href); if (q) u.searchParams.set("q", q); if (path && !/ai-tutor/.test(path)) u.searchParams.set("page", "/" + location.pathname.replace(/^\/+/, ""));
    location.href = u.href; });
  ta.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); box.querySelector("form").requestSubmit(); } });

  /* Answers for the panel: Q&A first (same knowledge as the WhatsApp agent), then the page, lesson and PDF index. */
  let KB = null, CONTENT = null;
  const ans = box.querySelector("#askai-ans");
  const norm = w => (w.length > 3 && w.endsWith("s") && !w.endsWith("ss") ? w.slice(0, -1) : w);
  const words = t => String(t).toLowerCase().split(/[^a-z0-9]+/).filter(w => w.length > 2).map(norm);
  function scoreQA(row, msg) {
    let n = 0;
    String(row.keywords || "").split(/[,|]/).map(p => p.trim().toLowerCase()).filter(p => p.length >= 3).forEach(p => { if (msg.indexOf(p) > -1) n += 3; });
    const mw = new Set(words(msg)); words(row.question || "").forEach(w => { if (mw.has(w)) n += 1; });
    return n;
  }
  function bestQA(msg) { let top = null, s = 0; KB.forEach(r => { if (r.topic === "Fallback") return; const v = scoreQA(r, msg); if (v > s) { s = v; top = r; } }); return s >= 3 ? top : null; }
  const FILLER = new Set(['tell','about','what','where','which','when','how','does','with','from','this','that','have','there','give','show','find','info','information','please','want','need','know','know','can','you','your','the','and','for','are','was','about','topic','explain','any','all','more','some','should','would','could','will','its','them','they','lesson','course','page']);
  function bestContent(msg) {
    const mw = new Set(words(msg).filter(w => !FILLER.has(w)));
    return CONTENT.map(c => { let n = 0; new Set(words(c.title)).forEach(w => { if (mw.has(w)) n += 3; }); new Set(words(c.desc)).forEach(w => { if (mw.has(w)) n += 1; }); return { c, n }; })
      .filter(x => x.n >= 3).sort((a, b) => b.n - a.n).slice(0, 3).map(x => x.c);
  }
  function show(parts) {
    ans.hidden = false; ans.innerHTML = "";
    parts.forEach(part => {
      if (part.links) {
        part.links.forEach(l => { const a = document.createElement("a"); a.href = l.link; a.target = "_blank"; a.rel = "noopener"; a.className = "t"; a.style.marginTop = "6px";
          const b = document.createElement("span"); b.textContent = l.type === "PDF" ? "📄" : l.type === "Lesson" ? "🎓" : "🔗";
          const t = document.createElement("span"); const strong = document.createElement("b"); strong.textContent = l.title; const sm = document.createElement("small"); sm.textContent = l.type; t.appendChild(strong); t.appendChild(sm);
          a.appendChild(b); a.appendChild(t); ans.appendChild(a); });
      } else if (part.link) {
        const a = document.createElement("a"); a.href = part.link; a.target = "_blank"; a.rel = "noopener"; a.textContent = part.linkText || "Open the page"; a.style.display = "block"; a.style.margin = "6px 0"; ans.appendChild(a);
      } else { const p = document.createElement("p"); p.style.margin = "0 0 6px"; p.textContent = part.text; ans.appendChild(p); }
    });
  }
  async function ensure() {
    if (!KB) KB = await fetch(R + "assets/knowledge_qa.json").then(r => r.json());
    if (!CONTENT) CONTENT = await fetch(R + "assets/content_index.json").then(r => r.json()).catch(() => []);
  }
  async function answer(q) {
    const msg = String(q).toLowerCase().trim();
    await ensure();
    if (/\b(where|find|pdf|pdfs|file|files|download|handbook|notes|template|link)\b/.test(msg)) {
      const first = bestContent(msg);
      if (first.length) { show([{ text: "Here is where to find it:" }, { links: first }]); return true; }
    }
    const r = bestQA(msg);
    if (r) {
      const parts = [{ text: r.answer }];
      if (r.confirm) parts.push({ text: "(A counsellor will confirm the latest details before you enrol.)" });
      if (r.link) parts.push({ text: "Open the page", link: r.link });
      show(parts);
      return true;
    }
    const found = bestContent(msg);
    if (found.length) {
      show([{ text: "Here is where to find it:" }, { links: found }]);
      return true;
    }
    return false;
  }
  box.querySelectorAll("#askai-quick [data-q]").forEach(b => b.addEventListener("click", () => { ta.value = b.dataset.q; answer(b.dataset.q).catch(() => show([{ text: "Sorry, the answers are unavailable right now. Please try again." }])); }));
  function noAnswer(q) {
    ans.hidden = false; ans.innerHTML = "";
    const p = document.createElement("p"); p.style.margin = "0 0 8px";
    p.textContent = "I couldn't find that on the website. Message us on Instagram and someone from our team will reply to you directly.";
    try { navigator.clipboard.writeText(q).then(() => { p.textContent += " Your question is copied, so you can paste it there."; }, () => {}); } catch (err) {}
    const ig = document.createElement("a"); ig.href = (typeof SITE !== "undefined" && SITE.instagramDM) || "https://ig.me/m/skillnavora"; ig.target = "_blank"; ig.rel = "noopener"; ig.className = "ig-dm";
    ig.textContent = "💬 Chat with our team on Instagram";
    const tu = new URL(R + "ai-tutor.html", location.href); tu.searchParams.set("q", q);
    const t = document.createElement("a"); t.href = tu.href; t.textContent = "Study question? Ask the AI Tutor →"; t.style.cssText = "display:block;margin-top:8px;font-size:.9em";
    ans.appendChild(p); ans.appendChild(ig); ans.appendChild(t);
  }
  const originalSubmit = box.querySelector("form");
  originalSubmit.addEventListener("submit", e => {
    const q = ta.value.trim();
    if (!q) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    answer(q).then(ok => { if (!ok) noAnswer(q); }).catch(() => noAnswer(q));
  }, true);
})();

/* Phone numbers on every form: SNphone(countryCode, typedNumber) -> { ok, value, msg }.
   value is the clean number to save, for example "+91 9876543210". The same rules run on the server
   (functions/api/lead.js), so a form that skips this check is still refused there. */
window.SNphone = (function () {
  const RULES = { "91": [/^[6-9]\d{9}$/, 10, "a 10-digit Indian mobile number starting with 6, 7, 8 or 9"],
                  "971": [/^5\d{8}$/, 9, "a 9-digit UAE mobile number starting with 5"],
                  "1": [/^[2-9]\d{9}$/, 10, "a 10-digit US or Canada number"],
                  "44": [/^7\d{9}$/, 10, "a 10-digit UK mobile number starting with 7"],
                  "65": [/^[89]\d{7}$/, 8, "an 8-digit Singapore mobile number starting with 8 or 9"],
                  "61": [/^4\d{8}$/, 9, "a 9-digit Australian mobile number starting with 4"] };
  const fake = d => /^(\d)\1+$/.test(d) || "01234567890123456789".includes(d) || "98765432109876543210".includes(d);
  return function (cc, raw) {
    let code = String(cc || "").replace(/\D/g, ""), d = String(raw || "").trim();
    if (!code) { const m = d.match(/^\+(\d{1,3})[\s-]*(.*)$/); if (m && RULES[m[1]]) { code = m[1]; d = m[2]; } else if (/^\+/.test(d)) { const g = d.replace(/\D/g, ""); code = g.slice(0, g.length > 11 ? 3 : 2); d = g.slice(code.length); } else code = "91"; }
    d = d.replace(/\D/g, "");
    const r = RULES[code];
    if (r && d.length === r[1] + code.length && d.startsWith(code)) d = d.slice(code.length);   // typed with the country code
    if (code === "91" && d.length === 11 && d[0] === "0") d = d.slice(1);                        // typed with a leading 0
    if (r ? !r[0].test(d) : !/^\d{6,14}$/.test(d)) return { ok: false, msg: "Please enter " + (r ? r[2] : "a valid phone number with its country code") + "." };
    if (fake(d)) return { ok: false, msg: "Please enter your own phone number, not an example number." };
    return { ok: true, value: "+" + code + " " + d };
  };
})();

/* Scrollable tab bars: a mouse wheel moves them sideways, so every tab can be reached on a computer */
document.addEventListener("wheel", e => {
  const bar = e.target.closest && e.target.closest(".tabs");
  if (!bar || bar.scrollWidth <= bar.clientWidth || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
  bar.scrollLeft += e.deltaY; e.preventDefault();
}, { passive: false });
