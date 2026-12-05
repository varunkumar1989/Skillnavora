import re
import make_money_page as _mm
import claude_free_page as _cf
import trading_page as _tp
import guide_site as _gs
#!/usr/bin/env python3
"""Generate the SkillNavora LMS site into /home/user/skillnavora."""
import os, re, html, shutil, json

OUT = "/home/user/skillnavora"
# New SkillNavora logo (lockup = badge + wordmark). Light and dark wordmark variants; CSS shows the right one per theme.
LOGO_LOCKUP_R = '<img class="lg lg-light" src="{r}assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="{r}assets/skillnavora-lockup-dark.png" alt="" height="36">'
LOGO_LOCKUP = LOGO_LOCKUP_R.replace("{r}", "")

DOMAIN = "https://www.skillnavora.in"
E = html.escape
SB = ('<script src="{r}assets/vendor/supabase-2.117.3.js"></script>'
      '<script src="{r}assets/auth.js"></script>')

PROGRAMS = [("ai-pm", "program/ai-product-management.html", "AI-First Product Management", "Become a confident, AI-first PM",
             '<path d="M12 2l3 7h7l-5.5 4.5L18 21l-6-4-6 4 1.5-7.5L2 9h7z"/>'),
            ("ai-de", "program/ai-data-engineering.html", "AI-First Data Engineer", "Build data pipelines and AI data platforms",
             '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>'),
            ("genai-launchpad", "program/genai-launchpad.html", "GenAI Launchpad", "Practical GenAI for every professional",
             '<path d="M4.5 16.5c-1.5 1.26-2 5-2 5s3.74-.5 5-2c.71-.84.7-2.13-.09-2.91a2.18 2.18 0 0 0-2.91-.09z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.95A12.88 12.88 0 0 1 22 2c0 2.72-.78 7.5-6 11a22.35 22.35 0 0 1-4 2z"/>')]
OTHER_MAIN_KEYS = ("guides/sfmc.html", "guides/digital-marketing.html", "guides/fde.html", "guides/public-speaking.html")
OTHER_PROGRAMS = [("guides/sfmc.html", "SFMC training", "Salesforce Marketing Cloud: Email Studio to Journey Builder", '<path d="M17.5 19a4.5 4.5 0 1 0-1.4-8.8A6 6 0 0 0 4.5 13 3.5 3.5 0 0 0 6 19z"/>'),
           ("guides/digital-marketing.html", "Digital marketing", "SEO, ads, social, email and analytics, end to end", '<path d="M3 11l18-8-8 18-2-8z"/>'),
           ("guides/content-creation.html", "Content creation", "Strategy, writing, video, design and AI for creators", '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>'),
           ("guides/fde.html", "Forward Deployed Engineer", "The FDE role: customers, AI deployment and integrations", '<path d="M16 18l6-6-6-6M8 6l-6 6 6 6"/>'),
           ("guides/public-speaking.html", "Public speaking", "Speak with confidence: talks, meetings, interviews and video", '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3"/>')]
JOB_PORTALS = [
    ("https://www.linkedin.com/jobs/", "LinkedIn Jobs", "Roles, alerts and recruiters"),
    ("https://www.naukri.com", "Naukri", "India's largest job portal"),
    ("https://in.indeed.com", "Indeed India", "Job search and company reviews"),
    ("https://wellfound.com", "Wellfound", "Start-up jobs"),
    ("https://www.instahyre.com", "Instahyre", "Curated tech and product roles"),
    ("https://cutshort.io", "Cutshort", "Tech and data roles with skills matching"),
    ("https://www.hirist.tech", "Hirist", "IT jobs in India"),
    ("https://internshala.com", "Internshala", "Internships and fresher jobs"),
    ("https://www.linkedin.com/jobs/", "LinkedIn job alerts", "Save a search and get daily emails"),
    ("https://www.naukri.com/", "Naukri job alerts", "Create alerts by role, city and salary"),
    ("https://www.foundit.in/", "foundit (Monster India)", "Jobs and alerts across India"),
    ("https://www.glassdoor.co.in/", "Glassdoor", "Jobs, salaries and company reviews"),
    ("https://www.workatastartup.com/", "Y Combinator: Work at a Startup", "Jobs at YC start-ups worldwide"),
    ("https://remotive.com/", "Remotive", "Remote tech jobs"),
    ("https://weworkremotely.com/", "We Work Remotely", "Remote jobs board"),
    ("https://www.google.com/search?q=product+manager+jobs+india&ibp=htl;jobs", "Google Jobs search", "Search all boards at once"),
]
def job_portal_items():
    RARR = '<svg class="dd-arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg>'
    """One collapsible group under Job board: the job portals open in a new tab."""
    icon = '<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.3-4.3"/>'
    links = "".join(f'<a href="{h}" target="_blank" rel="noopener"><span class="dd-ico">{SVG(icon)}</span><span><b>{E(n)} ↗</b><small>{E(sm)}</small></span></a>' for h, n, sm in JOB_PORTALS)
    return (f'<div class="dd-sub"><button type="button" class="dd-subt" aria-expanded="false"><span class="dd-ico">{SVG(icon)}</span>'
            f'<span><b>Job portal</b><small>Search and alerts on 16 job sites</small></span>{RARR}</button>'
            f'<div class="dd-subm">{links}</div></div>')

OTHER_MAIN = [x for x in OTHER_PROGRAMS if x[0] in OTHER_MAIN_KEYS]
ABOUT = [("about.html", "About SkillNavora", "Our story, mission and team", '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>'),
         ("about.html#team", "SkillNavora team", "Meet our team and mentors", '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/>'),
         ("about.html#why-us", "Why us", "What makes SkillNavora different", '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21.2l8.8-8.8a5.5 5.5 0 0 0 0-7.8z"/>'),
         ("reviews.html", "Reviews", "What learners say", '<path d="M12 2l3 7h7l-5.5 4.5L18 21l-6-4-6 4 1.5-7.5L2 9h7z"/>'),
         ("mentor.html", "Become a mentor", "Guide learners, run sessions and mock interviews", '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>'),
         ("careers.html", "Careers at SkillNavora", "Open roles and how to join our team", '<path d="M20 7h-4V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2z"/>'),
         ("contact.html", "Contact us", "Talk to our team", '<path d="M4 4h16v16H4z"/><path d="M22 6l-10 7L2 6"/>')]
UPSKILL = [("", "Practice & test yourself", "", ""),
           ("tests.html", "Practice tests", "W3Schools-style tests with hints and solutions", '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>'),
           ("questions.html", "Top 100 questions", "Interview questions with answers for PM, data and GenAI", '<circle cx="12" cy="12" r="10"/><path d="M12 16v.01M12 13a2 2 0 1 0-2-2"/>'),
           ("quiz.html", "Quiz zone", "Test yourself with quick quizzes", '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3M12 17h.01"/>'),
           ("challenges.html", "Challenges", "Solve real product and AI problems", '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/>'),
           ("practice.html", "Practice with AI", "Mock interview questions with AI feedback", '<path d="M21 11.5a8.4 8.4 0 0 1-12.3 7.4L3 21l2.1-5.7A8.5 8.5 0 1 1 21 11.5z"/>'),
           # ("events.html", "Events", ...) is hidden until events are scheduled; add it back here when the events page has dates.
           ("", "Resources & AI tools", "", ""),
           ("resources.html", "Resources & AI tools", "All handbooks, PDFs, AI tools and useful links in four tabs", '<path d="M3 7h18M3 12h18M3 17h18"/><circle cx="7" cy="7" r="1"/><circle cx="7" cy="12" r="1"/><circle cx="7" cy="17" r="1"/>'),
           ("tools.html", "Tool tutorials", "Every tool in our programs: free tutorial, official site and our lesson", '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18v3h3l6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>'),
           ("tools.html#complete-guides", "Claude, ChatGPT & Git guides", "Complete step-by-step guides with PDFs, checked November 2026", '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M8 7h8M8 11h6"/>'),
           ("handbooks/index.html", "SkillNavora Handbooks", "Data Science, Tableau, GenAI, DSA and PM handbooks with every PDF", '<path d="M2 4h7a3 3 0 0 1 3 3v13a2 2 0 0 0-2-2H2z"/><path d="M22 4h-7a3 3 0 0 0-3 3v13a2 2 0 0 1 2-2h8z"/>'),
           ("resources.html#pm", "Resources for PM", "Handbook, templates, tools and interview practice", '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/>'),
           ("resources.html#data", "Resources for Data Engineers", "Data Science & AI handbook, DSA, practice and tools", '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>'),
           ("resources.html#genai", "Resources for GenAI", "GenAI handbook, AI tools and free courses", '<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>'),
           ("resources.html#more", "Other resources & links", "Communities, YouTube, certifications and datasets", '<path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/>')]
CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M6 9l6 6 6-6"/></svg>'
SVG = lambda p, w=2: f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'
WA = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>'

G = '<svg width="20" height="20" viewBox="0 0 24 24"><path fill="#4285F4" d="M23.5 12.3c0-.8-.1-1.6-.2-2.3H12v4.5h6.5a5.6 5.6 0 0 1-2.4 3.6v3h3.9c2.2-2.1 3.5-5.1 3.5-8.8z"/><path fill="#34A853" d="M12 24c3.2 0 6-1.1 8-2.9l-3.9-3c-1.1.7-2.5 1.2-4.1 1.2-3.1 0-5.8-2.1-6.7-5H1.3v3.1A12 12 0 0 0 12 24z"/><path fill="#FBBC05" d="M5.3 14.3a7.2 7.2 0 0 1 0-4.6V6.6H1.3a12 12 0 0 0 0 10.8z"/><path fill="#EA4335" d="M12 4.8c1.8 0 3.3.6 4.6 1.8l3.4-3.4A12 12 0 0 0 1.3 6.6l4 3.1c.9-2.8 3.6-4.9 6.7-4.9z"/></svg>'
urls = []
SEARCH_IDX = []  # public pages for the site search (assets/search-index.json)
import hashlib
VER = {f: hashlib.md5(open(os.path.join(OUT, "assets", f), "rb").read()).hexdigest()[:8] for f in os.listdir(os.path.join(OUT, "assets")) if f.endswith((".css", ".js", ".svg"))}


TOPBAR_HTML = '''<div class="topbar" id="topbar" hidden><div class="wrap"><span class="dot"></span><b></b><a class="cta" href="#">Apply now →</a><span class="tag"></span><button class="x" type="button" aria-label="Close announcement">×</button></div></div>
'''
ART = '''<svg viewBox="0 0 200 120" aria-hidden="true"><circle cx="40" cy="30" r="18" fill="#fff" stroke="#e1e6f0"/><circle cx="40" cy="25" r="6" fill="#55607a"/><path d="M29 41a11 11 0 0 1 22 0" fill="#55607a"/><circle cx="53" cy="42" r="5" fill="#22c55e" stroke="#fff" stroke-width="2"/>
<rect x="55" y="38" width="88" height="48" rx="14" fill="#0d1630"/><path d="M70 86l-4 16 18-16z" fill="#0d1630"/><circle cx="84" cy="62" r="5" fill="#8a96b5"/><circle cx="99" cy="62" r="5" fill="#8a96b5"/><circle cx="114" cy="62" r="5" fill="#8a96b5"/>
<rect x="120" y="62" width="76" height="42" rx="12" fill="#fff" stroke="#e1e6f0"/><rect x="132" y="75" width="48" height="5" rx="2.5" fill="#cdd5e6"/><rect x="132" y="87" width="34" height="5" rx="2.5" fill="#cdd5e6"/>
<path d="M165 26l2 6 6 2-6 2-2 6-2-6-6-2 6-2z" fill="#ff8a3d"/><path d="M22 74l1.5 4 4 1.5-4 1.5-1.5 4-1.5-4-4-1.5 4-1.5z" fill="#ff8a3d" opacity=".7"/></svg>'''
MODALS_HTML = f'''<div class="modal" id="m-counsel" role="dialog" aria-modal="true" aria-labelledby="mc-h"><div class="mbox wide">
  <div class="mside">
    <h2>Have questions about the course unanswered?</h2>
    <div class="kicker" style="color:#cfe0ff">Our recommendation</div>
    <p class="mside-sub">Talk to our team</p>
    <div class="mperson">
      <div class="pcard"><div class="pt">Free 1:1 · 15 minutes · No sales pitch</div><div class="pb"><b>SkillNavora team</b><span>Programmes, fees and career questions</span></div></div></div>
  </div>
  <div class="mform">
    <div class="mhead"><h2 id="mc-h">Talk to a counsellor</h2><button class="mclose" type="button" data-close aria-label="Close">×</button></div>
    <div class="mprog"><span id="mc-bar"></span></div>
    <form id="f-counsel" novalidate>
      <div class="mstep" data-step="1">
        <fieldset><legend><span class="req">Select your highest qualification</span></legend><div class="radios">
          {''.join(f'<label><input type="radio" name="qual" value="{q}"> {q}</label>' for q in ["12th", "Diploma", "Graduate", "Postgraduate"])}</div></fieldset>
        <fieldset><legend><span class="req">Select your graduation year</span></legend><div class="radios">
          {''.join(f'<label><input type="radio" name="grad" value="{q}"> {q}</label>' for q in ["Before 2015", "2015 – 2020", "2021 – 2025", "2026 or later", "Haven't joined college yet"])}</div></fieldset>
      </div>
      <div class="mstep" data-step="2" hidden>
        <fieldset><legend><span class="req">Your work experience</span></legend><div class="radios">
          {''.join(f'<label><input type="radio" name="exp" value="{q}"> {q}</label>' for q in ["Student / Fresher", "0 – 2 years", "2 – 5 years", "5 – 10 years", "10+ years"])}</div></fieldset>
        <fieldset><legend><span class="req">Which program interests you?</span></legend><div class="radios" id="mc-courses"></div></fieldset>
      </div>
      <div class="mstep" data-step="3" hidden>
        <label><span class="req">Name</span><input name="name" maxlength="80" autocomplete="name" placeholder="Enter your name"></label>
        <label><span class="req">Phone number</span><span class="phone"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option></select><input name="phone" inputmode="tel" maxlength="15" autocomplete="tel-national" placeholder="98765 43210"></span></label>
        <label>Email <span class="meta">(optional)</span><input name="email" type="email" maxlength="200" autocomplete="email" placeholder="you@gmail.com"></label>
        <label>Best time to call<select name="time"><option>Morning (9–12)</option><option>Afternoon (12–5)</option><option selected>Evening (5–9)</option><option>Weekend</option></select></label>
      </div>
      <p class="notice error" id="mc-err" hidden role="alert"></p>
      <div class="mfoot"><button class="btn btn-line" type="button" id="mc-back" hidden>← Back</button><button class="btn btn-primary" type="submit" id="mc-next">Next →</button></div>
      <a class="meta" id="counsel-book" href="#" target="_blank" rel="noopener" hidden style="display:block;text-align:center;margin-top:10px">Or pick a time on our calendar →</a>
    </form>
    <div id="counsel-done" class="done-box" hidden><div class="big">🎉</div><h3>You're booked in!</h3><p class="meta">We'll call you at your preferred time. You can also message us on WhatsApp any time.</p></div>
  </div></div></div>
<div class="modal" id="m-unsure" role="dialog" aria-modal="true" aria-labelledby="mu-h"><div class="mbox">
  <button class="mclose" type="button" data-close aria-label="Close">×</button>
  <div class="art">{ART}</div>
  <div class="in"><h2 id="mu-h">Not sure if this is for you?</h2><div class="rule"></div>
    <p>Find out by connecting 1:1 with our team and ask any questions you have.</p>
    <button class="btn btn-dark" type="button" id="unsure-call">Book a free 1:1 call →</button>
    <a class="btn btn-wa" id="unsure-wa" href="#" target="_blank" rel="noopener">{WA} Ask on WhatsApp</a>
    <div class="mnote"><i>✓</i>15 minutes · No sales pitch · Free</div>
    <button class="mskip" type="button" data-close>I'm just browsing</button>
  </div></div></div>
<a class="refab" href="{{r}}refer.html" aria-label="Refer and earn" title="Refer &amp; earn"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12v10H4V12"/><path d="M2 7h20v5H2zM12 22V7"/><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7zM12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"/></svg><span>Refer &amp; earn</span></a>
<button class="chat-fab" id="chat-fab" type="button" hidden aria-label="Ask SkillNavora AI"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9z"/></svg><span>Ask AI</span></button>
<div class="chat" id="chat" role="dialog" aria-label="SkillNavora AI assistant">
  <div class="chat-h"><img src="{{r}}assets/logo-badge.png" alt="" width="32" height="32"><span><b>SkillNavora assistant</b><small>Answers about programs, fees and careers</small></span><button type="button" id="chat-x" aria-label="Close chat">×</button></div>
  <div class="chat-b" id="chat-b" aria-live="polite"></div>
  <form class="chat-f" id="chat-f"><textarea id="chat-in" rows="1" maxlength="1500" placeholder="Ask a question…" aria-label="Your question"></textarea><button type="submit" aria-label="Send"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/></svg></button></form>
  <div class="chat-n">AI answers can be wrong. Confirm fees and dates with a counsellor.</div>
</div>'''


import aipages, academy

def short_desc(text, limit=158):
    """Search results show about 155-160 characters. Cut long descriptions at a word boundary, ending with a full stop."""
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    stop = cut.rfind(". ")
    if stop > 80:
        return cut[:stop + 1]
    return cut[:cut.rfind(" ")].rstrip(" ,;:") + "…"

def page(path, title, desc, body, active=None, scripts="", noindex=False, attrs="", sticky=False, wa=True, footer=True, app=False):
    r = "../" * path.count("/")
    canon = DOMAIN + "/" + ("" if path == "index.html" else path.replace(".html", ""))
    cur = lambda h: ' aria-current="page"' if h.split('#')[0] == active else ""
    prog_menu = "".join(f'<a href="{r}{p}"{cur(p)}><span class="dd-ico">{SVG(ic)}</span><span><b data-course-name="{cid}">{E(n)}</b><small>{E(s)}</small></span></a>' for cid, p, n, s, ic in PROGRAMS)
    RARR = '<svg class="dd-arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M9 6l6 6-6 6"/></svg>'
    item = lambda p, n, sm, ic: f'<a href="{r}{p}"{cur(p)}><span class="dd-ico">{SVG(ic)}</span><span><b>{E(n)}</b><small>{E(sm)}</small></span></a>'
    sub = lambda n, sm, ic, items: (f'<div class="dd-sub"><button type="button" class="dd-subt" aria-expanded="false"><span class="dd-ico">{SVG(ic)}</span><span><b>{E(n)}</b><small>{E(sm)}</small></span>{RARR}</button>'
                                    f'<div class="dd-subm">{"".join(item(*x) for x in items)}</div></div>')
    other_menu = "".join(f'<a href="{r}{p}"{cur(p)}><span class="dd-ico">{SVG(ic)}</span><span><b>{E(n)}</b><small>{E(sm)}</small></span></a>' for p, n, sm, ic in OTHER_PROGRAMS)
    about_menu = "".join(f'<a href="{r}{p}"{cur(p)}><span class="dd-ico">{SVG(ic)}</span><span><b>{E(n)}</b><small>{E(sm)}</small></span></a>' for p, n, sm, ic in ABOUT if p in ("about.html", "about.html#team", "reviews.html", "contact.html"))
    _AB = {p: (n, sm, ic) for p, n, sm, ic in ABOUT}
    dd_head = lambda t: '<p class="dd-h">' + E(t) + '</p>'
    # Jobs & Careers, in three labelled groups
    jobs_menu = (dd_head("For learners")
                 + item("ai-jobs-2027.html", "AI Jobs 2027 roadmap", "7-week sprint, role tracks and a 2027 plan", '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/><path d="M15 8h5v5"/>')
                 + item("jobs.html", "Job board", "All job portals, alerts and openings", '<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>')
                 + dd_head("For employers")
                 + item("hire.html", "Hire from SkillNavora", "Pre-trained product, data and AI talent", '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>')
                 + dd_head("Work with us")
                 + item("careers.html", *_AB["careers.html"])
                 + item("mentor.html", *_AB["mentor.html"]))
    U = {p: (p, n, sm, ic) for p, n, sm, ic in UPSKILL if p}
    Q = lambda h, n, sm: ("questions.html#" + h, n, sm, U["questions.html"][3])
    _RI = U["resources.html"][3]
    _TOOLS_IC = '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.1-.6-.6-2.1z"/>'
    # Option 2 (approved): Upskill for free has four flat items, no nested menus
    _PR_IC = U["questions.html"][3]
    # Upskill for free: learn (courses, programme pages, handbooks, members), then resources, tools, practice and events
    _LOCK_IC = '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'
    _BOOK_IC = '<path d="M4 19.5V5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v14.5"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20V17H6.5A2.5 2.5 0 0 0 4 19.5z"/>'
    _LP_IC = '<path d="M4 4h16v4H4zM4 12h7v8H4zM13 12h7v8h-7z"/>'
    # Upskill for free (clean, five top items): AI Course (AI Studio inside), Learning Platform, Free Resources
    # (Members library inside, Handbooks & PDFs under it), Interview Preparation, Events
    up_menu = (sub("AI Course", "Courses and AI Studio tools, free", aipages.AI_NAV[1][3], [
                   ("ai-academy.html", "All AI courses", "Every AI skills course, plus the Vaitis AI library", aipages.AI_NAV[1][3]),
                   ("ai.html", "AI Studio", "AI tutor, PRD writer and speaking coach, free", aipages.AI_NAV[0][3])])
               + item("learning-platform.html", "Learning Platform", "One page per programme: content, tools and links", _LP_IC)
               + sub("Free Resources", "Tools, members library and handbooks", _RI, [
                   ("resources.html", "All free resources", "Tools, context engineering, evals, LLMs and RAG", _RI),
                   ("members.html", "Members library", "Interactive handbooks for members (access needed)", _LOCK_IC),
                   ("handbooks/index.html", "Handbooks & PDFs", "Open to approved Members library members", _BOOK_IC)])
               + item("practice-hub.html", "Interview Preparation", "Interview questions, practice tests and quizzes", _PR_IC))
    # Events is left out of the menu until events are scheduled (add + item(...) back here then).
    on = lambda group: " on" if active in group else ""
    head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<script>/* One address for everyone: logins are saved per address, so skillnavora.in and skillnavora.pages.dev move to www.skillnavora.in */if(/^(skillnavora\.in|skillnavora\.pages\.dev)$/.test(location.hostname))location.replace("https://www.skillnavora.in"+location.pathname+location.search+location.hash)</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(short_desc(desc))}">
<meta name="facebook-domain-verification" content="ybd1dlqexjq4xj7a0y3waspphihzjj">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{canon}">'}
<meta property="og:type" content="website"><meta property="og:site_name" content="SkillNavora">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{DOMAIN}/assets/og.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{DOMAIN}/assets/og.png">
<meta name="theme-color" content="#07100f">
<script>try{{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<link rel="icon" href="{r}assets/logo-badge.png" type="image/png"><link rel="icon" href="{r}assets/favicon-64.png" type="image/png" sizes="64x64"><link rel="apple-touch-icon" href="{r}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="{r}assets/site.css">
</head>
<body data-root="{r}"{attrs}{' data-app' if app else ''}>
{TOPBAR_HTML if not app and not path.startswith("program/") else ""}<header class="top"><div class="wrap">
  <a class="brand" href="{r}index.html" aria-label="SkillNavora home"><img class="lg lg-light" src="{r}assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="{r}assets/skillnavora-lockup-dark.png" alt="" height="36"></a>
  <nav class="nav" id="nav" aria-label="Main">
    <div class="dd{on([p for _, p, *_ in PROGRAMS] + ['programs.html', 'business.html'])}"><button type="button" aria-expanded="false">Programs {CHEV}</button><div class="dd-menu">{prog_menu}{sub("Other programs", "SFMC training, digital marketing, FDE and public speaking", '<path d="M3 3h7v7H3zM14 3h7v7h-7zM14 14h7v7h-7zM3 14h7v7H3z"/>', OTHER_MAIN + [("other-programs.html", "All other programs", "Content creation and every other program, with reading", '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/>'), ("programs.html", "All programs", "Compare programs, fees and FAQs", '<path d="M4 6h16M4 12h16M4 18h10"/>')])}<a href="{r}business.html"{cur('business.html')}><span class="dd-ico">{SVG('<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2"/>')}</span><span><b>For business</b><small>AI training for teams and colleges</small></span></a></div></div>
    <div class="dd{on([p.split('#')[0] for p, *_ in UPSKILL if p] + ['study-library.html', 'master-freelancing.html', 'tools-and-resources.html', 'learning-platform.html', 'practice-hub.html', 'ai.html', 'ai-academy.html', 'handbooks/index.html', 'members.html', 'buy.html'])}"><button type="button" aria-expanded="false">Upskill for Free {CHEV}</button><div class="dd-menu">{up_menu}</div></div>
    <div class="dd{on(['jobs.html', 'hire.html', 'ai-jobs-2027.html', 'careers.html', 'mentor.html'])}"><button type="button" aria-expanded="false">Jobs &amp; Careers {CHEV}</button><div class="dd-menu">{jobs_menu}</div></div>
    <a href="{r}blogs.html"{cur('blogs.html')}>Blogs</a>
    <a href="#" data-community hidden>Community</a>
    <div class="dd{on(['about.html', 'reviews.html', 'contact.html'] + (['blogs.html'] if path.startswith('blog/') else []))}"><button type="button" aria-expanded="false">About Us {CHEV}</button><div class="dd-menu">{about_menu}</div></div>
  </nav>
  <div class="tools">
    <a class="icon-btn search-btn" href="{r}search.html" aria-label="Search the site" title="Search">{SVG('<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>')}</a>
    <button class="icon-btn theme" type="button" aria-label="Switch light or dark mode">{SVG('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>').replace('<svg', '<svg class="sun"')}{SVG('<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>').replace('<svg', '<svg class="moon"')}</button>
    <div class="dd login-dd"><button type="button" class="btn-login" id="nav-login" aria-expanded="false"><span>Log in</span> {CHEV}</button><div class="dd-menu">
      <a href="{r}login.html" id="nav-student"><span class="dd-ico">{SVG('<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>')}</span><span><b>Student login</b><small>Your LMS, courses, handbook and resources</small></span></a>
      <a href="{r}login.html?next=teach.html"><span class="dd-ico">{SVG('<path d="M2 3h20v14H2z"/><path d="M8 21h8M12 17v4"/>')}</span><span><b>Mentor login</b><small>Your courses, students and reviews</small></span></a>
      <a href="{r}login.html?role=admin&amp;next=admin.html"><span class="dd-ico">{SVG('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>')}</span><span><b>Admin login</b><small>For the SkillNavora team</small></span></a></div></div>
    <button class="icon-btn burger" id="burger" type="button" aria-label="Menu" aria-expanded="false" aria-controls="nav">{SVG('<path d="M3 6h18M3 12h18M3 18h18"/>')}</button>
  </div>
</div></header>
"""
    foot = f"""
<footer><div class="wrap">
  <div class="cols">
    <div><a class="brand" href="{r}index.html"><img class="lg lg-light" src="{r}assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="{r}assets/skillnavora-lockup-dark.png" alt="" height="36"></a>
      <p>AI-first programs in product management, data engineering and generative AI, with live classes, an LMS and career support.</p>
      <div class="follow"><h4>Follow us</h4><div id="social" class="soc"></div></div></div>
    <div><h4>Programs</h4><ul>{''.join(f'<li><a href="{r}{p}" data-course-name="{cid}">{E(n)}</a></li>' for cid, p, n, *_ in PROGRAMS)}<li><a href="{r}programs.html">All programs and FAQs</a></li></ul></div>
    <div><h4>Upskill for free</h4><ul><li><a href="{r}handbooks/index.html">SkillNavora Handbooks</a></li><li><a href="{r}resources.html">Resources &amp; AI tools</a></li><li><a href="{r}tests.html">Practice tests</a></li><li><a href="{r}questions.html">Top 100 questions</a></li><li><a href="{r}ai.html">AI Studio</a></li><li><a href="{r}blogs.html">Blogs</a></li></ul></div>
    <div><h4>Company</h4><ul><li><a href="{r}jobs.html">Job board</a></li><li><a href="{r}hire.html">Hire from us</a></li><li><a href="{r}business.html">For business</a></li><li><a href="{r}mentor.html">Become a mentor</a></li><li><a href="{r}careers.html">Careers at SkillNavora</a></li><li><a href="{r}refer.html">Refer &amp; earn</a></li></ul></div>
    <div><h4>Contact us</h4><ul id="fcontact"></ul><ul style="margin-top:14px"><li><a href="{r}login.html">Member login</a></li><li><a href="{r}privacy.html">Privacy policy</a></li><li><a href="{r}terms.html">Terms and conditions</a></li><li><a href="{r}refund.html">Cancellation and refund policy</a></li></ul></div>
  </div>
  <div class="base"><span>© <span id="yr"></span> SkillNavora. All rights reserved.</span><span class="madeby">Made with care in India</span></div>
</div></footer>""" if footer else ""
    sticky_html = """
<div class="sticky" id="sticky" aria-label="Enrol"><div class="wrap">
  <span class="cohort"><i></i><span>Enrolling</span></span>
  <div class="info"><b></b><span></span></div>
  <div class="acts"><a class="btn btn-ghost btn-sm" data-st-counsel href="#counselling">Talk to counsellor</a><a class="btn btn-primary btn-sm" data-st-enroll href="#">Enroll now →</a></div>
</div></div>""" if sticky else ""
    tail = f"""{foot}
{sticky_html}
{'<a class="callfab" id="callfab" hidden aria-label="Call us" title="Call us"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg></a>' if wa else ''}{f'<a class="wa" id="wa" hidden target="_blank" rel="noopener" aria-label="Chat on WhatsApp"><span>{WA}</span><em class="t">Chat on WhatsApp</em></a>' if wa else ''}
{MODALS_HTML.replace('{r}', r) if not app else ''}
<script src="{r}assets/config.js"></script>
<script src="{r}assets/site.js"></script>{scripts.replace('{r}', r)}{f'<script src="{r}assets/gate.js"></script>' if app else f'<script src="{r}assets/engage.js"></script><script src="{r}assets/gate.js"></script>'}
</body>
</html>
"""
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    doc = head + "<main>\n" + body.replace("{R}", r) + "\n</main>" + tail
    doc = re.sub(r'((?:href|src)="(?:\.\./)*assets/([a-z0-9-]+\.(?:css|js|svg)))"', lambda m: f'{m.group(1)}?v={VER[m.group(2)]}"', doc)
    open(full, "w").write(doc)
    if not noindex and path != "404.html":
        urls.append(canon)
        if not app:
            SEARCH_IDX.append({"u": "/" + ("" if path == "index.html" else path), "t": re.sub(r"\s*[·|]\s*SkillNavora$", "", title), "d": desc})


def sec(kicker, h, sub="", inner="", cls="", center=False, sid=""):
    return f"""<section{f' id="{sid}"' if sid else ''}{f' class="{cls}"' if cls else ''}><div class="wrap{' center' if center else ''}">
  <div class="kicker">{kicker}</div><h2 class="sec-h">{h}</h2>{f'<p class="sub">{sub}</p>' if sub else ''}
  {inner}
</div></section>"""


def band(h, p, btns):
    return f'<section class="tight"><div class="wrap"><div class="band"><div><h2>{h}</h2><p>{p}</p></div><div class="acts">{btns}</div></div></div></section>'


FAQ_BLOCK = f"""<div class="faq-tools"><div class="search">{SVG('<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>')}<input id="faq-q" type="search" placeholder="Search for a question…" aria-label="Search questions"></div><div class="fchips" id="faq-chips"></div></div><div class="faq" id="faq"></div>
<p class="center meta" style="margin-top:28px"><i>Still have questions? We're happy to help.</i></p>
<div class="center" style="display:flex;gap:12px;justify-content:center;flex-wrap:wrap"><a class="btn btn-primary" href="{{R}}programs.html">Apply now</a><a class="btn btn-line" data-counsel href="#">Join a counselling session</a></div>"""

STEPS = """<div class="steps">
  <div class="step"><h3>Talk to a counsellor</h3><p>A free call to understand your background and pick the right program.</p></div>
  <div class="step"><h3>Learn live</h3><p>Live classes with instructors, recordings in your LMS and weekly assignments.</p></div>
  <div class="step"><h3>Build your portfolio</h3><p>Projects, a capstone and feedback on every submission.</p></div>
  <div class="step"><h3>Get interview-ready</h3><p>Resume reviews, mock interviews and career guidance.</p></div>
</div>"""

TESTI = """<section id="testimonials" class="tint" hidden><div class="wrap center"><div class="kicker">Reviews</div><h2 class="sec-h">What our learners say</h2><div class="grid g3" id="testimonials-list" style="text-align:left;margin-top:30px"></div></div></section>"""

# ================================================================ SHARED SECTIONS (v3)
AUD = lambda cls="": sec("Who is this for", "Built for where you are today", "Whether you're starting out, working full-time, switching careers or aiming for a bigger role and salary.", '<div class="grid g4 aud" id="audience"></div>', cls=cls, center=True)
MOAT_S = lambda cls="", course="PM course": sec("Our moat", "What makes SkillNavora different", f"The things you won't find together in a typical {course}.", '<div class="moat" id="moat"></div>', cls=cls)
CMP_S = lambda cls="": sec("What's included", "Everything you get with SkillNavora", "", '<div class="cmp table-wrap" id="compare"></div>', cls=cls)
TOOLS_S = lambda h="Every tool a modern PM needs", cls="", sub="Hands-on with the tools product teams use every day, from Jira and Figma to Claude and Claude Code.": sec("Tools you'll master", h, sub, '<div class="tgroups" id="toolgroups"></div>', cls=cls)
JA_S = lambda cls="": sec("Get interview-ready", "Career guidance and intensive interview preparation", "Capstone, mock tests and interview preparation, so you finish the program ready to apply.", '''<div class="ja">
  <div class="card dark"><h3>Career guidance</h3><ul class="checks" id="ja-program" style="margin-top:14px"></ul></div>
  <div class="card"><h3>Intensive interview preparation</h3><ul class="checks" id="ja-interview" style="margin-top:14px"></ul></div></div>''', cls=cls)
MENTORS_S = '<section id="mentors" hidden><div class="wrap center"><div class="kicker">Mentors</div><h2 class="sec-h">Learn from practising product leaders</h2><p class="sub">Mentors and guest speakers who build products every day.</p><div class="mentors" id="mentors-list" style="text-align:left"></div></div></section>'
REVIEWS_S = '<section id="home-reviews" class="tint" hidden><div class="wrap"><div class="center"><div class="kicker">Testimonials and reviews</div><h2 class="sec-h">Careers that changed, <span class="g">in their own words.</span></h2></div><div class="reviews" id="home-reviews-list" style="margin-top:30px"></div><p class="center"><a class="btn btn-line btn-sm" href="{R}reviews.html">All reviews →</a></p></div></section>'

BIG_LOGO = '<div class="biglogo" style="max-width:150px;margin:0 auto">' + LOGO_LOCKUP_R.replace('height="36"', 'height="40"') + '</div>'
COMPASS_SIDE = '''  <div class="hero-art side" aria-hidden="true">''' + BIG_LOGO.replace("{r}", "") + '''</div>
'''
FREE_TRACKS = [("AI for Product Managers", "LLMs, RAG, vibe coding and agentic AI, explained for PMs.", "3 modules", "AI Product"),
               ("Claude for daily PM work", "PRDs, research, analysis and stakeholder updates with Claude.", "1 module", "AI Tools"),
               ("Claude Code: basic to advanced", "Build and ship real apps and websites with an AI coding agent.", "1 module", "Build with AI"),
               ("Lovable and AI app builders", "Turn an idea into a working prototype without writing code.", "2 modules", "No-code"),
               ("Automation with Zapier, Make and n8n", "Automate repetitive work and connect your tools with AI.", "1 module", "Automation"),
               ("Chatbots and voice agents", "Build WhatsApp, Slack, web chatbots and voice agents for businesses.", "2 modules", "AI Agents")]
FREE_COURSES_S = sec("Free AI courses", "Start learning AI for free", "Self-paced courses from the SkillNavora PM Master Handbook. Free for everyone, no login needed.",
  '<div class="grid g3">' + "".join(f'<a class="card fcourse" href="resources.html"><span class="ftag">{E(t)}</span><h3>{E(n)}</h3><p>{E(d)}</p><div class="fmeta"><span>Free</span><span>{E(m)}</span><span>Self-paced</span></div><span class="go">Start free →</span></a>' for n, d, m, t in FREE_TRACKS) + '</div>', sid="free-courses")
WORKSHOPS = [("AI tools every PM should know", "A live tour of the AI tools product teams use, with real examples.", "90 min"),
             ("Build a website with Claude Code", "Go from idea to a live website in one session, step by step.", "2 hours"),
             ("Crack PM interviews with AI", "Practise product sense and metrics questions with AI feedback.", "90 min")]
WORKSHOPS_S = sec("Free live workshops", "Learn live, for free", "Short, hands-on live sessions on the skills that matter right now. Join one before you decide on a program.",
  '<div class="grid g3">' + "".join(f'<div class="card wshop"><span class="live">● Live online</span><h3>{E(n)}</h3><p>{E(d)}</p><div class="fmeta"><span>Free</span><span>{E(dur)}</span></div><div class="wacts"><a class="btn btn-primary btn-sm" href="events.html">See dates</a><a class="btn btn-line btn-sm" data-wa="Hi SkillNavora, please notify me about the free workshop: {E(n)}" href="#">Notify me</a></div></div>' for n, d, dur in WORKSHOPS) + '</div>', cls="tint", sid="workshops")

OFFERS_S = """<section id="offers" class="offers-s"><div class="wrap"><div class="offers">
  <div class="disc"><div class="kicker">Launch offer</div><h2 class="sec-h">Free for the <span class="g">first 100 learners</span></h2><p class="meta" style="margin:-4px 0 0">₹0 / $0 for every programme when you enrol by 27 January 2027.</p>
    <div class="dgrid2" id="offer-list"></div><p class="meta" id="offer-note" style="margin:14px 0 0"></p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:14px"><a class="btn btn-primary btn-sm" href="{R}apply.html">Apply for a free seat →</a><a class="btn btn-line btn-sm" data-wa="Hi SkillNavora, I'd like a free seat (first 100 learners)." href="#">Ask on WhatsApp</a></div></div>
</div></div></section>"""
SKILLS_MARQUEE = ["Product strategy", "Product discovery", "Prioritisation", "Product analytics", "SQL", "Experimentation", "Generative AI", "Prompt engineering", "PRD writing", "Stakeholder management", "Roadmapping", "Data storytelling", "Customer research", "Metrics and OKRs", "AI tools", "Go-to-market"]
COMPANIES = SKILLS_MARQUEE
def _row(names): return "".join(f'<span>{E(n)}</span>' for n in names)
MARQUEE_S = f"""<section class="logos-s" aria-label="Skills"><div class="wrap"><h2 class="sec-h center" style="font-size:clamp(22px,2.6vw,30px)">Build the skills <span class="g">product teams</span> look for</h2>
  <div class="marquee"><div class="track">{_row(COMPANIES[:12])}{_row(COMPANIES[:12])}</div></div>
  <div class="marquee rev"><div class="track">{_row(COMPANIES[12:])}{_row(COMPANIES[12:])}</div></div>
  <p class="meta center" style="margin:14px 0 0;font-size:12.5px">Companies hiring for product, data and AI roles. SkillNavora isn't affiliated with these companies.</p></div></section>"""
PS_ITEMS = [('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 13h6M9 17h4"/>', "Resume review", "Perfect your resume with detailed feedback from mentors, so you don't miss out on getting shortlisted for your dream role."),
            ('<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>', "1:1 mock interviews with mentors", "Crack interviews at top tech companies by practising with industry professionals and getting honest feedback."),
            ('<circle cx="12" cy="5" r="2.5"/><circle cx="5" cy="19" r="2.5"/><circle cx="19" cy="19" r="2.5"/><path d="M12 7.5v4M12 11.5l-5.5 5.5M12 11.5l5.5 5.5"/>', "Practise real-world interview questions", "Practise from our bank of real interview questions on product sense, metrics, strategy, RCA and guesstimates."),
            ('<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1M9 13l2 2 4-4"/>', "Career guidance sessions", "Guidance on your resume, portfolio and how to approach applications. We do not place candidates or guarantee jobs.")]
PLACE_S = f"""<section class="place-s" id="placement"><div class="wrap">
  <h2 class="sec-h" style="max-width:20ch">1 Year Assistance to Prepare and Apply for Roles</h2>
  <p class="sub" style="margin-bottom:34px">Clear the cut-off marks in your capstone project to get access to 1 year of assistance.</p>
  <div class="pgrid">{"".join(f'<div class="pitem"><span class="pico">{SVG(ic)}</span><h3>{E(t)}</h3><p>{E(d)}</p></div>' for ic, t, d in PS_ITEMS)}</div>
  <p class="meta" style="margin:26px 0 0;font-size:12.5px">Assistance helps you prepare and apply. It is not a job guarantee.</p>
</div></section>"""
REFER_S = """<section class="refer-s"><div class="wrap"><div class="refer-band">
  <div><div class="kicker">Refer &amp; earn</div><h2 class="sec-h">Know someone who should be here?</h2><p class="sub" style="margin:0">Refer a friend to a SkillNavora program, or a candidate to one of our hiring partners, and earn a reward when it works out.</p></div>
  <div class="acts"><a class="btn btn-primary" href="refer.html">Refer &amp; earn →</a><a class="btn btn-line" href="hire.html">Hiring? Get in touch</a></div></div></div></section>"""
LEARN_S = '''<section class="learn-s" aria-label="How you'll learn"><div class="wrap"><div class="learn">
  <div><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4M10 8.5v5l4-2.5z"/></svg><span><b>Live weekend classes</b><small>Learn with instructors, ask questions live</small></span></div>
  <div><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V3H6.5A2.5 2.5 0 0 0 4 5.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg><span><b>Recordings in your LMS</b><small>Rewatch any class, any time</small></span></div>
  <div><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/></svg><span><b>Assignments with feedback</b><small>Weekly work on 25+ real case studies</small></span></div>
  <div><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg><span><b>Quizzes and mock tests</b><small>Check what you've learnt every week</small></span></div>
  <div><svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/></svg><span><b>Capstone and career support</b><small>Build a portfolio and prepare for interviews</small></span></div>
</div></div></section>'''
STATS_S = '<section class="stats-band" id="stats" hidden><div class="wrap"><div class="statgrid" id="statgrid"></div><p class="meta center" id="stats-note" style="margin:14px 0 0"></p></div></section>'
# ================================================================ HOME
up_cards = "".join(f'<a class="card tool" href="{p}"><div class="ico{" g" if i % 2 else ""}">{SVG(ic)}</div><h3>{E(n)}</h3><p>{E(s)}</p><span class="go">Start free →</span></a>' for i, (p, n, s, ic) in enumerate(x for x in UPSKILL if x[0]))
home = f"""<div class="hero split"><div class="wrap"><div>
  <a class="pill" id="announce" href="programs.html" hidden><i></i><b></b> →</a>
  <h1>Become a confident, <span class="g">skilled</span> AI&#8209;first professional</h1>
  <p class="lead">Live, hands-on programs in product management, data engineering and generative AI. Work on real-world case studies, build your own AI product, and get career guidance until you're ready to apply.</p>
  <div class="acts"><a class="btn btn-primary" data-counsel href="#counselling">Book a free counselling session →</a><a class="btn btn-ghost" data-enroll="ai-pm" href="apply.html">Apply now</a></div>
  <div class="hl"><span>Real-world case studies</span><span>Capstone and mock tests</span><span>1:1 mentoring</span><span>Career guidance</span></div>
  <div class="quick"><span>Quick links →</span><a href="#programs">Programs</a><a href="#who">Who it's for</a><a href="#why">Why us</a><a href="#placement">Career support</a><a href="#faqs">FAQs</a></div>
  </div>
  <div class="hero-form card" id="lead">
    <h3>Book a free live class and counselling session</h3>
    <button class="gbtn alt" id="lead-google" type="button" hidden>{G}Sign up with Google</button>
    <div class="or" id="lead-or" hidden>or</div>
    <form id="f-lead" class="form" novalidate>
      <label><span class="req">Name</span><input name="name" maxlength="80" autocomplete="name" placeholder="Enter your name"></label>
      <label><span class="req">Email</span><input name="email" type="email" maxlength="200" autocomplete="email" placeholder="you@gmail.com"></label>
      <label><span class="req">Phone number</span><span class="phone"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option></select><input name="phone" inputmode="tel" maxlength="15" autocomplete="tel-national" placeholder="98765 43210"></span></label>
      <fieldset><legend><span class="req">Your program of interest</span></legend><div class="radios row">
        <label><input type="radio" name="course" value="ai-pm" checked> AI Product Management</label>
        <label><input type="radio" name="course" value="ai-de"> Data Engineer</label>
        <label><input type="radio" name="course" value="genai-launchpad"> GenAI Launchpad</label></div></fieldset>
      <label class="chk"><input type="checkbox" name="wa" checked> Send me updates on WhatsApp</label>
      <p class="notice error" id="lead-err" hidden role="alert"></p>
      <button class="btn btn-primary" type="submit">Book my free session →</button>
      <p class="meta center" style="margin:0;font-size:12.5px">By continuing, you agree to our <a href="terms.html">terms</a> and <a href="privacy.html">privacy policy</a>.</p>
    </form>
    <div id="lead-done" class="done-box" hidden><div class="big">🎉</div><h3>You're in!</h3><p class="meta">We'll call you soon to schedule your free live class and counselling session.</p><a class="btn btn-line btn-sm" data-wa="Hi SkillNavora, I just booked a free session." href="#">Message us on WhatsApp</a></div>
  </div>
</div></div>
{sec("Programs", "Our flagship programs", "Choose your track. Every program includes live classes, case studies, assignments with feedback, a capstone and career support.", '<div class="courses" id="courses"></div>', sid="programs")}
{sec("Your learning journey", "How you'll learn at SkillNavora", "A clear, guided path from your first counselling call to your first PM interview.", STEPS)}
{AUD("tint").replace('<section', '<section id="who"', 1)}
{MOAT_S().replace('<section', '<section id="why"', 1)}
{STATS_S}
{PLACE_S}
{sec("Upskill for free", "Start learning for free", "Free handbooks, AI courses, practice tests and interview questions. Try SkillNavora before you enrol.", f'<div class="grid g4">{up_cards}</div><p class="meta" style="margin:14px 0 0"><a href="ai-academy.html">Free AI courses</a> · <a href="handbooks/index.html">Handbooks</a> · <a href="tools.html">Tool tutorials</a> · <a href="tools.html#complete-guides">Claude, ChatGPT and Git guides</a></p>')}
{MENTORS_S}
{REVIEWS_S}
{sec("FAQs", "Got questions? We have answers.", "Everything you need to know before joining SkillNavora.", FAQ_BLOCK, cls="tint", center=True, sid="faqs")}
{band("Not sure which program fits you?", "Book a free 1:1 counselling session. We'll look at your background and goals and suggest the right path.", '<a class="btn btn-primary" data-counsel href="#counselling">Book free counselling</a><a class="btn btn-ghost" data-wa="Hi SkillNavora!" href="#">Chat on WhatsApp</a>')}
"""
page("index.html", "SkillNavora · AI-first programs in product, data engineering and GenAI",
     "Live AI-first programs in product management, data engineering and generative AI: real-world case studies, a capstone, mock tests, 1:1 mentoring and career guidance.", home, "index.html", sticky=True)

HB_CORE = [("01","Fundamentals","Fundamentals of Product Management"),("02","Strategy","Product Strategy and Strategic Thinking"),("03","Discovery","Problem Discovery and Market Research"),("04","Prioritization","Problem Framing and Prioritization"),("05","UX-Design","UX and Design Collaboration"),("06","Communication","Effective Communication and Stakeholder Management"),("07","Analytics","Product Analytics and Metrics"),("08","Growth","Product Launch, Growth, and Monetization"),("09","Tech-System-Design","Tech 101 and System Design for PMs"),("10","LLM-RAG","LLMs, RAGs, and AI Foundations"),("11","Vibe-Coding","Vibe Coding for Product Managers"),("12","Agentic-AI","Agentic AI and AI Systems")]
HB_AI = [("13","AI-Tools-Landscape","AI Tools Landscape and Your Starter Stack"),("14","Claude-Daily-Work","Claude for Daily PM Work"),("15","Claude-Code","Claude Code: Basic to Advanced"),("16","Lovable","Lovable: Basic to Advanced"),("17","Replit-and-App-Builders","Replit and Other AI App Builders"),("18","Figma","Figma and AI Design Tools"),("19","Notion-and-PRD-Tools","Notion, PRD Tools and AI Documentation"),("20","Automation","Automation with Zapier, Make and n8n"),("21","Business-Chatbots","AI Chatbots for Business"),("22","Voice-Agents","Voice Agents for Businesses"),("23","Learning-Paths","Learning Paths, Courses and Communities")]
HB_BIZ = [("24","Business-AI-Stack-Map","The business AI stack: tools and where to learn them"),("25","Nextjs-Dashboards","Next.js: customer-facing dashboards"),("26","Zoho-CRM","Zoho CRM: managing customers and leads"),("27","WhatsApp-Business","WhatsApp Business Platform: customer messaging"),("28","Deployment-Vercel-AWS","Deployment with Vercel and AWS"),("29","Jira","Jira: tracking product and development work"),("30","Digital-Marketing-Meta-Social-PPC","Meta Business Suite, social media marketing and Google Ads"),("31","One-Page-Site-Lead-Generation","A one-page website that generates leads")]
HB_GUIDES = [("01","n8n-Automation","n8n: workflows, Gmail and an AI reply agent"),("02","Make-Automation","Make: scenarios, routers and lead routing"),("03","Zapier-Automation","Zapier: invoices from Gmail to Drive and a sheet"),("04","Webhooks","Webhooks: how apps talk in real time"),("05","Replit-Web-and-Mobile","Replit: one app for the web and a phone"),("06","Lovable-Apps","Lovable: a job application tracker"),("07","Figma-Design","Figma: components, auto layout and handoff"),("08","Claude-Code","Claude Code: an AI coding agent in your project"),("09","MCP","MCP: connecting AI assistants to your tools"),("10","LLM-Foundations","LLMs: how they work and how to call them"),("11","RAG","RAG: answers from your own documents"),("12","AI-Agents","AI agents: a job-search agent with approvals"),("13","Agentic-AI","Agentic AI: planning, guardrails and teams"),("14","Generative-AI","Generative AI: uses, limits and a weekly report"),("15","Other-AI-Tools","Other AI tools: choosing one per job")]
HB_LIB = [("Framework-Library","Framework Library","29 frameworks with worked examples and templates"),("Case-Study-Library","Case Study Library","12 product case studies"),("Practical-Projects","Practical Projects and Portfolio","5 end-to-end portfolio projects"),("Interview-Handbook","Interview Handbook","100+ PM interview questions with model answers"),("AI-Tools-Lab","AI Tools Lab","Every AI tools class with step-by-step labs")]
HB_ART = "https://claude.ai/artifact/51eByvQUgCYBHLAYmyGzVJ"
HB_EXTRA = {"01": [("handbook/Module-01-Fundamentals-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/MS8ypMH8oBvKv1yUh1cvnz", "Lab"), ("handbook/classes/Class-Slides-Module-01.pdf", "Class slides")], "02": [("handbook/Module-02-Strategy-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/DkwwfdWHRvKZLsdLcEbMpn", "Lab"), ("handbook/classes/Class-Slides-Module-02.pdf", "Class slides")], "03": [("handbook/Module-03-Discovery-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/K3T1UMe4CNJkCjKj7Ez8fx", "Lab"), ("handbook/classes/Class-Slides-Module-03.pdf", "Class slides")], "04": [("handbook/Module-04-Prioritization-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/72TUSZifJJeTFbWomzQFyh", "Lab"), ("handbook/classes/Class-Slides-Module-04.pdf", "Class slides")], "05": [("handbook/Module-05-UX-Design-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/Qtqufc9m3ynUAAYPpgD7Wv", "Lab")], "08": [("handbook/Module-08-Growth-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/TYRGzQiiB2heA8UthxbkhF", "Lab")], "09": [("handbook/Module-09-Tech-System-Design-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/7nVGHVjD72D1CtiuDV264U", "Lab")], "10": [("handbook/Module-10-LLM-RAG-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/Eapbg7p1qQnsj44sU5di6r", "Lab")], "11": [("handbook/Module-11-Vibe-Coding-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/HzNTTHDX2mBESFu3BpniQX", "Lab")], "12": [("handbook/Module-12-Agentic-AI-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/XJjeLHnBouyE9LnFdHmt2N", "Lab")],
            "06": [("handbook/Module-06-Communication-Detailed.pdf", "Detailed PDF"), ("https://claude.ai/artifact/DawNga87iUtE7ChHx1Gc5y", "Lab"), ("classes/week-06-effective-communication.html", "Class slides"), ("classes/week-06-effective-communication.pdf", "Slides PDF")],
            "07": [("handbook/Module-07-Analytics-Quick-Notes.pdf", "Quick notes"), ("handbook/Module-07-Analytics-Metrics-Detailed.pdf", "Deck supplement"), ("https://claude.ai/artifact/8v2C1aN7HkPE1g4xTjSEMd", "Lab"), ("classes/week-07-analytics-and-metrics.pdf", "Class slides")]}
# Modules 1 to 7: every row shows PDF, Detailed PDF, Slide PDF, Handbook (in that order)
_ART17 = {"01": "https://claude.ai/artifact/MS8ypMH8oBvKv1yUh1cvnz", "02": "https://claude.ai/artifact/DkwwfdWHRvKZLsdLcEbMpn",
          "03": "https://claude.ai/artifact/K3T1UMe4CNJkCjKj7Ez8fx", "04": "https://claude.ai/artifact/72TUSZifJJeTFbWomzQFyh",
          "05": "https://claude.ai/artifact/Qtqufc9m3ynUAAYPpgD7Wv", "06": "https://claude.ai/artifact/DawNga87iUtE7ChHx1Gc5y",
          "07": "https://claude.ai/artifact/8v2C1aN7HkPE1g4xTjSEMd"}
_SLIDES17 = {"01": "handbook/classes/Class-Slides-Module-01.pdf", "02": "handbook/classes/Class-Slides-Module-02.pdf",
             "03": "handbook/classes/Class-Slides-Module-03.pdf", "04": "handbook/classes/Class-Slides-Module-04.pdf",
             "05": "handbook/classes/Class-Slides-Module-05.pdf", "06": "classes/week-06-effective-communication.pdf",
             "07": "classes/week-07-analytics-and-metrics.pdf"}
for _n in ["01","02","03","04","05","06","07"]:
    HB_EXTRA[_n] = [(f"handbook/Module-{_n}-DETAILED-PLACEHOLDER.pdf", "Detailed PDF"), (_SLIDES17[_n], "Slide PDF"), (_ART17[_n], "Handbook")]
HB_EXTRA["01"][0] = ("handbook/Module-01-Fundamentals-Detailed.pdf", "Detailed PDF")
HB_EXTRA["02"][0] = ("handbook/Module-02-Strategy-Detailed.pdf", "Detailed PDF")
HB_EXTRA["03"][0] = ("handbook/Module-03-Discovery-Detailed.pdf", "Detailed PDF")
HB_EXTRA["04"][0] = ("handbook/Module-04-Prioritization-Detailed.pdf", "Detailed PDF")
HB_EXTRA["05"][0] = ("handbook/Module-05-UX-Design-Detailed.pdf", "Detailed PDF")
HB_EXTRA["06"][0] = ("handbook/Module-06-Communication-Detailed.pdf", "Detailed PDF")
HB_EXTRA["07"][0] = ("handbook/Module-07-Analytics-Detailed.pdf", "Detailed PDF")
_DETAIL = {"01": "handbook/Module-01-Fundamentals-Detailed.pdf", "02": "handbook/Module-02-Strategy-Detailed.pdf",
           "03": "handbook/Module-03-Discovery-Detailed.pdf", "04": "handbook/Module-04-Prioritization-Detailed.pdf",
           "05": "handbook/Module-05-UX-Design-Detailed.pdf", "06": "handbook/Module-06-Communication-Detailed.pdf",
           "07": "handbook/Module-07-Analytics-Detailed.pdf", "08": "handbook/Module-08-Growth-Detailed.pdf",
           "09": "handbook/Module-09-Tech-System-Design-Detailed.pdf", "10": "handbook/Module-10-LLM-RAG-Detailed.pdf",
           "11": "handbook/Module-11-Vibe-Coding-Detailed.pdf", "12": "handbook/Module-12-Agentic-AI-Detailed.pdf"}
_CLASS = {"01": "handbook/classes/Class-Slides-Module-01.pdf", "02": "handbook/classes/Class-Slides-Module-02.pdf",
          "03": "handbook/classes/Class-Slides-Module-03.pdf", "04": "handbook/classes/Class-Slides-Module-04.pdf",
          "05": "handbook/classes/Class-Slides-Module-05.pdf", "06": "classes/week-06-effective-communication.pdf",
          "07": "classes/week-07-analytics-and-metrics.pdf", "08": "handbook/classes/Class-Slides-Module-08.pdf",
          "09": "handbook/classes/Class-Slides-Module-09.pdf", "10": "handbook/classes/Class-Slides-Module-10.pdf",
          "11": "handbook/classes/Class-Slides-Module-11.pdf", "12": "handbook/classes/Class-Slides-Module-12.pdf"}
_LAB = {"01": "product-thinking", "02": "strategy", "03": "discovery", "04": "prioritisation", "05": "ux-evaluation",
        "06": "communication", "07": "analytics", "08": "growth", "09": "tech-system-design", "10": "llm-rag",
        "11": "vibe-coding", "12": "agentic-ai"}
def _hb_row(n, f, t):
    """Four tabs per module, all opened in this browser tab: PDF, Detailed PDF, Handbook, Class Slides."""
    if n not in _DETAIL:  # other handbooks (AI tools, business stack) keep their single link
        return f'<a class="hb-row" href="handbook/Module-{n}-{f}.pdf" target="_blank" rel="noopener"><span class="hb-n">{int(n)}</span><span>{t}</span><small>PDF ↗</small></a>'
    rd_ = lambda path: f"read.html?doc={path}&page=1"
    links = [(rd_(f"handbook/Module-{n}-{f}.pdf"), "PDF"), (rd_(_DETAIL[n]), "Detailed PDF"),
             (f"labs/lab-m{int(n)}-{_LAB[n]}.html", "Handbook"), (rd_(_CLASS[n]), "Class Slides")]
    return (f'<div class="hb-row hb-multi"><span class="hb-n">{int(n)}</span><span>{t}<em>Handbook chapter, detailed PDF, handbook and class slides</em></span>'
            f'<span class="hb-links">' + "".join(f'<a href="{u}">{l}</a>' for u, l in links) + '</span></div>')
def _hb_mods(rows): return "".join(_hb_row(n, f, t) for n, f, t in rows)
HB_LIBROWS = "".join(f'<a class="hb-row" href="handbook/{f}.pdf" target="_blank" rel="noopener"><span class="hb-n">★</span><span>{t}<em>{d}</em></span><small>PDF ↗</small></a>' for f, t, d in HB_LIB)
CLASSROWS = '<a class="hb-row" href="classes/week-06-effective-communication.html" target="_blank" rel="noopener"><span class="hb-n">6</span><span>Week 6 · Effective Communication as a PM<em>67-slide class deck: frameworks, templates, case study, assignment and interview prep</em></span><small>Slides ↗</small></a><a class="hb-row" href="classes/week-06-effective-communication.pdf" target="_blank" rel="noopener"><span class="hb-n">6</span><span>Week 6 · Effective Communication as a PM<em>Same deck as a PDF to download</em></span><small>PDF ↗</small></a>'
HB_PANEL = f'''    <div class="panel" id="p-handbook" hidden>
      <div class="hb-hero"><div><div class="kicker">Free for everyone</div><h2 class="h2s" style="margin:4px 0 6px">Product Management Master Handbook</h2>
        <p class="meta" style="margin:0 0 14px">23 modules, 670 pages: the 12 Product Core modules, an 11-class AI Tools Lab, frameworks, case studies, projects and interview prep. Created by SkillNavora.</p>
        <div class="hb-acts"><a class="btn btn-primary btn-sm" href="{HB_ART}" target="_blank" rel="noopener">Open the interactive handbook ↗</a><a class="btn btn-line btn-sm" href="handbook/Complete-PM-Master-Handbook.pdf" target="_blank" rel="noopener">Complete handbook PDF (670 pages, 20 MB) ↗</a></div></div></div>
      <h3 class="h3s hb-h">Product Core modules</h3><div class="hb-list">{_hb_mods(HB_CORE)}</div>
      <h3 class="h3s hb-h">AI Tools Lab</h3><div class="hb-list">{_hb_mods(HB_AI)}</div><h3 class="h3s hb-h">Business AI Stack (chapters 24 to 31)</h3><div class="hb-list">{_hb_mods(HB_BIZ)}</div><h3 class="h3s hb-h">Complete AI tool guides (15)</h3><div class="hb-list">{"".join(f'<a class="hb-row" href="handbook/Guide-{n}-{f}.pdf" target="_blank" rel="noopener"><span class="hb-n">{int(n)}</span><span>{E(t)}</span><small>PDF ↗</small></a>' for n, f, t in HB_GUIDES)}</div><p class="meta"><a href="handbook/Complete-AI-Tools-Guides.pdf" target="_blank" rel="noopener">Complete AI tool guides (one PDF, 30 pages) ↗</a></p><p class="meta"><a href="handbook/Business-AI-Stack-Handbook.pdf" target="_blank" rel="noopener">Complete Business AI Stack handbook (PDF) ↗</a></p>
      <h3 class="h3s hb-h">Libraries</h3><div class="hb-list">{HB_LIBROWS}</div>
      <p class="meta" style="margin-top:18px">The handbook is also on the Resources &amp; AI tools page, free for every visitor.</p>
    </div>
'''



# ================================================================ ALL PROGRAMS
allp = f"""<div class="hero"><div class="wrap">
  <div class="kicker">Programs</div><h1>Pick your <span class="g">AI&#8209;first</span> career track</h1>
  <p class="lead">Three live programs with assignments, a capstone and career support. Compare them below, or talk to a counsellor for advice.</p>
  <div class="acts"><a class="btn btn-ghost" data-counsel href="#">Talk to a counsellor</a></div>
</div></div>
<section><div class="wrap"><div class="courses" id="courses"></div></div></section>
{OFFERS_S.replace("{R}", "")}
{AUD("tint")}
{MOAT_S()}
{CMP_S("tint")}
{JA_S()}
{sec("FAQs", "Got questions? We have answers.", "", FAQ_BLOCK, center=True, sid="faqs")}"""
page("programs.html", "Programs · SkillNavora", "Compare SkillNavora's AI-First Product Management, AI-First Data Engineer and GenAI Launchpad programs.", allp, "programs.html", sticky=True)

# ================================================================ PROGRAM PAGES
INSTRUCTOR_S = """<section id="instructor"><div class="wrap"><div class="kicker">Who teaches</div><h2 class="sec-h">Learn from practising professionals</h2>
  <div class="inst card"><div><h3>Instructors and mentors</h3><p class="meta" style="margin:2px 0 12px">Announced for each cohort</p>
    <p>Classes are taught by people who do this work every day, with honest feedback on your assignments and the AI tools teams use now. The instructors and guest mentors for each cohort are introduced before it starts.</p>
    <div class="inst-acts"><a class="btn btn-line btn-sm" href="../contact.html">Ask about the next cohort</a></div></div></div>
</div></section>"""
TOOLS_SUB = {"ai-pm": "Hands-on with the tools product teams use every day, from Jira and Figma to Claude and Claude Code.",
             "ai-de": "Hands-on with the tools data engineering teams use every day, from SQL, Python and Airflow to Spark, Snowflake and AI assistants.",
             "genai-launchpad": "Hands-on with the AI tools professionals use every day, with no coding needed."}

ART = "https://claude.ai/artifact/7278116b7jCN2ny9XnmtVM"
def _hbsec(kicker, title, text, links):
    btns = "".join(f'<a class="btn {"btn-primary" if i == 0 else "btn-line"} btn-sm" href="{h}"{" target=\"_blank\" rel=\"noopener\"" if h.startswith("http") else ""}>{E(t)}</a>' for i, (t, h) in enumerate(links))
    return f'<section id="handbooks"><div class="wrap"><div class="kicker">{E(kicker)}</div><h2 class="sec-h">{E(title)}</h2><p class="meta" style="max-width:70ch">{E(text)}</p><div class="acts" style="flex-wrap:wrap;gap:10px;margin-top:18px">{btns}</div></div></section>'
PROG_HB = {
    "ai-de": _hbsec("Free handbooks", "Data Science & AI and DSA handbooks",
                    "116 class-wise lessons (Excel, SQL, Power BI, Tableau, Python, DSA, statistics, machine learning, GenAI and career) with real outputs, diagrams, quizzes, practice datasets and a PDF for every lesson. Share your details once to open any PDF or file.",
                    [("Open the Data Science & AI handbook", "../data-science/index.html"), ("DSA handbook (interactive) ↗", ART + "#dsa"), ("All SkillNavora handbooks", "../handbooks/index.html"),
                     ("Complete handbook PDFs", "../data-science/index.html#downloads"), ("Resources for Data Engineers", "../resources.html#data")]),
    "genai-launchpad": _hbsec("Free handbook", "GenAI Launchpad Handbook",
                    "LLMs, prompting, APIs, embeddings, RAG, tool use, agents, MCP, evaluation, fine-tuning, GenAI for data work and a capstone app, plus the AI Tools Lab, in one 482-page PDF and interactive lessons.",
                    [("Open the GenAI Launchpad handbook", "../handbooks/index.html#genai"), ("Interactive handbook ↗", ART + "#genai"), ("GenAI lessons", "../data-science/index.html#t-genai"), ("Resources for GenAI", "../resources.html#genai")]),
}
BIZ_LINKS = [("Open the Business AI Stack handbook (all chapters)", "../handbook/Business-AI-Stack-Handbook.pdf")] + [(f"Chapter {n}: {t}", f"../handbook/Module-{n}-{f}.pdf") for n, f, t in HB_BIZ]
GUIDE_LINKS = [("Complete AI tool guides (one PDF)", "../handbook/Complete-AI-Tools-Guides.pdf")] + [(f"{int(n)}. {t}", f"../handbook/Guide-{n}-{f}.pdf") for n, f, t in HB_GUIDES]
BIZ_SEC = ('<section id="handbooks"><div class="wrap"><div class="kicker">Business AI stack</div><h2 class="sec-h">Tools every AI team uses: chapters 24 to 31 and the complete guides</h2>'
          '<p class="meta" style="max-width:70ch">Automation, AI models, database, backend, dashboards, CRM, WhatsApp, deployment, Jira, digital marketing and one-page lead generation, each with steps and a checklist.</p>'
          '<div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">' + "".join(f'<a class="btn {"btn-primary" if i == 0 else "btn-line"} btn-sm" href="{h}" target="_blank" rel="noopener" style="max-width:100%;white-space:normal;text-align:left;line-height:1.3">{E(t)}</a>' for i, (t, h) in enumerate(BIZ_LINKS + GUIDE_LINKS)) + '</div></div></section>')
PROG_HB.setdefault("ai-pm", "")
for _k in list(PROG_HB): PROG_HB[_k] = PROG_HB[_k] + BIZ_SEC

_UP_COMMON = [
    ("resources.html#learn", "Learning sites by program", "140+ free tutorials: SQL, PM, GenAI, no-code and coding"),
    ("ai-builder-tools.html", "AI builder tools: how-to", "Claude, ChatGPT/Codex, Gemini and Lovable: build sites and connect tools"),
    ("tools.html", "Tool tutorials", "Every tool in our programs: a free tutorial, the official site and our lesson"),
    ("handbooks/index.html", "SkillNavora handbooks", "Handbooks and PDFs for every program, free with your details"),
    ("resources.html#other", "Other resources and links", "Communities, YouTube, certifications and datasets"),
    ("lab.html", "Practice Lab: run code", "SQL, Excel, Python, Power BI, PM and GenAI challenges in your browser"),
    ("tests.html", "Practice tests", "Tests with hints and solutions"),
    ("quiz.html", "Quiz zone", "Quick quizzes with explanations"),
    ("challenges.html", "Challenges", "Solve real product and AI problems"),
    ("practice.html", "Practice with AI", "Mock interview questions with AI feedback"),
]
_UP_PROG = {
    "ai-pm": ("What we teach", "Product discovery, metrics, prioritisation, AI product strategy, PRDs and launch. Every topic is taught with a real product case.",
              ("resources.html#pm", "Resources for PM", "Handbook, templates, tools and interview practice"),
              ("questions.html#pm", "PM interview questions", "Product sense, metrics, prioritisation and AI product sense, with answers")),
    "ai-de": ("What we teach", "SQL, Python, data pipelines, cloud data platforms and AI data work, taught on realistic datasets.",
              ("resources.html#data", "Resources for Data Engineers", "Data Science and AI handbook, DSA, practice and tools"),
              ("questions.html#data", "Data and AI interview questions", "SQL, Excel, Python, Power BI and ML, with answers")),
    "genai-launchpad": ("What we teach", "Prompting, LLMs, RAG, agents and MCP, plus the no-code and AI tools professionals use every day.",
              ("resources.html#genai", "Resources for GenAI", "GenAI handbook, AI tools and free courses"),
              ("questions.html#genai", "GenAI interview questions", "LLMs, RAG, agents, MCP and AI tools, with answers")),
}
_UP_EXTRA = {"ai-de": [("ml-class-guide.html", "Machine learning class guide", "Every class mapped to lessons, plus companion lessons with code")]}
def UP_SECTION(cid):
    what, teach, prog_res, qs = _UP_PROG.get(cid, _UP_PROG["ai-pm"])
    R = lambda h: '../' + h  # program pages live in program/
    free = "".join(f'<li><a href="{R(h)}"><b>{E(n)}</b><small>{E(sm)}</small></a></li>' for h, n, sm in [prog_res] + _UP_EXTRA.get(cid, []) + _UP_COMMON)
    qlist = f'<li><a href="{R(qs[0])}"><b>{E(qs[1])}</b><small>{E(qs[2])}</small></a></li>'
    return (f'<section id="upskill" class="tint"><div class="wrap"><div class="kicker">Upskill for free</div>'
            f'<h2 class="sec-h">Start learning before you enrol</h2>'
            f'<p class="sub">Free resources for this program, with the AI tools every course uses.</p>'
            f'<h3 style="margin-top:22px">{E(what)}</h3><p>{E(teach)}</p>'
            f'<h3 style="margin-top:22px">Free for everyone</h3><ul class="checks two">{free}</ul>'
            f'<h3 style="margin-top:22px">Interview questions for this program</h3><ul class="checks two">{qlist}</ul>'
            f'</div></section>')
for cid, path, name, short, _ in PROGRAMS:
    import json as _j
    _ld = _j.dumps({"@context": "https://schema.org", "@type": "Course", "name": name, "description": short,
                    "provider": {"@type": "Organization", "name": "SkillNavora", "sameAs": DOMAIN},
                    "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online"}})
    body = f"""<script type="application/ld+json">{_ld}</script><div class="hero split prog"><div class="wrap"><div>
  <a class="pill" href="../programs.html"><i></i><b>SkillNavora program</b></a>
  <h1 id="p-name">{E(name)}</h1>
  <p class="lead" id="p-tagline"></p>
  <div class="acts"><a class="btn btn-primary" data-enroll="{cid}" href="../apply.html?program={cid}">Enroll now →</a><a class="btn btn-ghost" data-counsel="{cid}" href="#counselling">Join a counselling session</a></div>
  <p class="fine" id="p-fine"></p>
  <div class="hl" id="p-hl"></div>
  <div class="quick"><span>Quick links →</span><a href="#curriculum">Curriculum</a><a href="#tools">Tools</a><a href="#instructor">Instructor</a><a href="#jobready">Career guidance</a><a href="#fees">Fees</a><a href="#faqs">FAQs</a></div>
  </div>
  <aside class="glance" aria-label="Program at a glance"><div class="glance-cover" id="p-cover"></div>
    <ul class="glance-list" id="p-glance"></ul>
    <a class="btn btn-line btn-block" href="../brochures/{cid}.pdf" download>{SVG('<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>')}Download brochure (PDF)</a></aside>
</div></div>
{AUD()}
<section id="outcomes" class="tint"><div class="wrap"><div class="kicker">Outcomes</div><h2 class="sec-h">What you'll be able to do</h2><ul class="checks two" id="p-outcomes" style="margin-top:24px"></ul></div></section>
{PROG_HB.get(cid, '')}
{UP_SECTION(cid)}
{sec("Curriculum", "What you'll learn", "Each module mixes live classes, real-world case studies, hands-on assignments and feedback. Recordings and materials stay in your LMS.", '<div class="mods" id="p-curriculum"></div>', sid="curriculum")}
{academy.program_section(cid) if cid in ("ai-pm", "genai-launchpad") else ""}
{TOOLS_S("Tools you'll use", "tint", TOOLS_SUB.get(cid, TOOLS_SUB["ai-pm"])).replace('<section', '<section id="tools"', 1)}
{INSTRUCTOR_S}
{sec("Projects", "Build a portfolio recruiters notice", "", '<div class="grid g3" id="p-projects"></div>')}
{MOAT_S("tint", "PM course" if cid == "ai-pm" else "online course").replace('<section', '<section id="why"', 1)}
{CMP_S()}
{PLACE_S}
{JA_S("tint").replace('<section', '<section id="jobready"', 1)}
{MENTORS_S}
{OFFERS_S.replace("{R}", "../").replace('id="offers"', 'id="offers-p"')}
<section id="fees"><div class="wrap"><div class="kicker">Fees and schedule</div><h2 class="sec-h" id="schedule">Invest in your career</h2>
  <div class="fee" style="margin-top:28px"><div class="l"><div class="kicker" style="color:#9fbaff">Program fee</div><div class="price" id="p-price"></div><p id="p-feenote"></p>
    <p id="p-early" class="pill" style="margin-top:16px;white-space:normal" hidden></p>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:22px"><a class="btn btn-primary" data-enroll="{cid}" href="../apply.html?program={cid}">Enroll now →</a><a class="btn btn-ghost" data-counsel="{cid}" href="#counselling">Talk to counsellor</a></div></div>
  <div class="r"><h3 style="font-size:19px">Schedule</h3><ul class="checks" id="p-schedule" style="gap:10px"></ul></div></div>
</div></section>
{REVIEWS_S}
{sec("FAQs", "Got questions? We have answers.", "Everything you need to know before joining.", FAQ_BLOCK, cls="tint", center=True, sid="faqs")}
{band("Ready to start?", "Apply for the next cohort, or talk to a counsellor first. It's free.", f'<a class="btn btn-primary" data-enroll="{cid}" href="../apply.html?program={cid}">Enroll now →</a><a class="btn btn-ghost" data-counsel="{cid}" href="#counselling">Talk to counsellor</a>')}
"""
    page(path, f"{name} · SkillNavora", f"{name}: {short}. Curriculum, tools, case studies, fees, career guidance and FAQs.", body, path, attrs=f' data-course="{cid}"', sticky=True)

# ================================================================ UPSKILL PAGES
def uhero(k, h, lead):
    return f'<div class="hero"><div class="wrap"><div class="kicker">{k}</div><h1>{h}</h1><p class="lead">{lead}</p></div></div>'

UP_JS = '<script src="{r}assets/content.js"></script>'
quiz = uhero("Upskill for free · Quiz zone", 'Quiz <span class="g">zone</span>', "Quick quizzes on product management, metrics and AI. See explanations for every answer, and log in to save your scores and earn badges.") + """
<section><div class="wrap"><div id="quiz-intro"><h2 class="sec-h" style="font-size:28px">Pick a quiz</h2><p class="sub">Each quiz takes about 6 minutes.</p></div>
<div class="grid g4 qlist" id="quiz-list"></div><div id="quiz-play" hidden></div></div></section>"""
page("quiz.html", "Quiz zone · SkillNavora", "Free quizzes on product management, metrics, AI and prompting, with explanations.", quiz, "quiz.html",
     UP_JS + SB + '<script src="{r}assets/upskill.js"></script>', attrs=' data-page="quiz"')

chal = uhero("Upskill for free · Challenges", 'Real-world <span class="g">challenges</span>', "Solve problems like the ones PMs and engineers face at work. Submit your solution in the LMS to get feedback and earn the Challenger badge.") + """
<section><div class="wrap"><div class="filters" id="chal-filters"></div><div class="grid g3" id="chal-list"></div></div></section>"""
page("challenges.html", "Challenges · SkillNavora", "Free product, AI and engineering challenges with clear briefs. Submit solutions for feedback.", chal, "challenges.html",
     UP_JS + '<script src="{r}assets/upskill.js"></script>', attrs=' data-page="challenges"')

prac = uhero("AI Studio · AI mock interview", 'Practice with <span class="g">AI</span>', "Get a real interview question, answer it against the clock, then get a score, a model answer and follow-up questions from our AI coach, right here.") + aipages.CSS + f"""
<section><div class="wrap practice">
  <div class="card form">
    <label>I'm preparing for<select id="pr-role"></select></label>
    <label>Question type<select id="pr-type"></select></label>
    <label>Time limit<select id="pr-mins"><option value="3">3 minutes</option><option value="5" selected>5 minutes</option><option value="10">10 minutes</option><option value="15">15 minutes</option></select></label>
    <div style="display:flex;align-items:center;justify-content:space-between;gap:10px"><span class="timer" id="pr-timer">05:00</span><span style="display:flex;gap:8px"><button class="btn btn-primary btn-sm" id="pr-start" type="button">Start timer</button><button class="btn btn-line btn-sm" id="pr-reset" type="button">Reset</button></span></div>
    <div><b style="font-size:14px">A strong answer usually</b><ul class="rubric"><li>Clarifies the goal and the user first</li><li>Structures the answer in clear steps</li><li>Considers trade-offs and risks</li><li>Ends with metrics or next steps</li></ul></div>
  </div>
  <div class="card">
    <div class="kicker">Your question</div><p class="qbox" id="pr-q"></p>
    <label>Your answer <span class="meta">(saved on this device)</span><textarea id="pr-answer" style="min-height:220px" placeholder="Think out loud: clarify, structure, decide, measure…"></textarea></label>
    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-top:16px">
      <button class="btn btn-primary btn-sm" id="pr-ai" type="button">✨ Get AI feedback</button>
      <button class="btn btn-line btn-sm" id="pr-copy" type="button">Copy prompt</button>
      <button class="btn btn-line btn-sm" id="pr-next" type="button" style="margin-left:auto">New question ↻</button></div>
    <p class="meta" id="pr-copied" aria-live="polite" style="margin:10px 0 0"></p>
    <div class="ai-doc ai-out" id="pr-ai-out" hidden style="margin-top:16px;min-height:0"></div>
    <p class="meta" style="margin:10px 0 0">Feedback is generated right here by SkillNavora's AI coach. Don't include private or company data. More tools in <a href="ai.html">AI Studio</a>.</p>
  </div>
</div></section>"""
page("practice.html", "Practice with AI · SkillNavora", "Free AI mock interview practice for product managers, data engineers and GenAI professionals.", prac, "practice.html",
     UP_JS + '<script src="{r}assets/upskill.js"></script><script src="{r}assets/ai.js"></script>', attrs=' data-page="practice"')

FW = [("RICE", "Prioritise a backlog", "Reach × Impact × Confidence ÷ Effort. Score each idea, then sanity-check the ranking."),
      ("Kano", "Decide which features delight", "Classify features as Must-be, Performance, Attractive, Indifferent or Reverse using a short survey."),
      ("MoSCoW", "Scope a release", "Must have, Should have, Could have, Won't have (this time)."),
      ("Jobs-to-be-done", "Understand motivation", "When [situation], I want to [motivation], so I can [outcome]."),
      ("AARRR (Pirate metrics)", "Map the growth funnel", "Acquisition, Activation, Retention, Referral, Revenue."),
      ("HEART", "Measure user experience", "Happiness, Engagement, Adoption, Retention, Task success, each with goals, signals and metrics."),
      ("North Star metric", "Align the team", "One metric that captures the value users get, supported by input metrics the team can move."),
      ("Five whys", "Find the root cause", "Ask 'why?' repeatedly until you reach a cause you can act on."),
      ("CIRCLES", "Answer product design questions", "Comprehend, Identify users, Report needs, Cut through prioritisation, List solutions, Evaluate trade-offs, Summarise.")]
PRD = """PRD: [Feature name]
Owner: [Name] · Status: Draft · Last updated: [Date]

1. Problem
   Who has the problem, what it is, and the evidence (data, interviews, tickets).

2. Goal and success metrics
   Primary metric (with baseline and target), secondary metrics, guardrails.

3. Users and use cases
   Target segment, top 3 user stories: "As a [user], I want [action] so that [benefit]."

4. Solution
   What we'll build (link designs), what's out of scope, open questions.

5. AI behaviour (if applicable)
   Inputs, model, prompt/approach, what it must never do, human review,
   evaluation set and pass criteria, cost per request.

6. Launch plan
   Experiment design, rollout stages, support and comms, rollback criteria.

7. Risks and dependencies
   Technical, legal/privacy, operational; owners and mitigations."""
FREE = [("Anthropic Academy", "Free courses on Claude, Claude Code, the API and MCP", "https://www.anthropic.com/learn"),
        ("DeepLearning.AI short courses", "Free 1–2 hour courses on LLMs, RAG and agents", "https://www.deeplearning.ai/short-courses/"),
        ("Figma Learn", "Official Figma tutorials and design basics", "https://help.figma.com"),
        ("n8n courses", "Free Level 1 and 2 automation courses", "https://docs.n8n.io/courses/"),
        ("Make Academy", "Free automation courses with badges", "https://academy.make.com"),
        ("Google Analytics Academy", "Free analytics fundamentals", "https://skillshop.withgoogle.com")]

CASES = [('Klook_UX_Evaluation_Redesign.pdf', 'Klook UX Evaluation Redesign'), ('Noon_UAE_UX_Heuristic_Evaluation.pdf', 'Noon UAE UX Heuristic Evaluation'), ('Nykaa_UX_Analysis_Final_PPT.pdf', 'Nykaa UX Analysis Final PPT'), ('Nykaa_User_Journey_Detailed.pdf', 'Nykaa User Journey Detailed'), ('OYO_UX_Evaluation_v3_10_Pages.pdf', 'OYO UX Evaluation v3 10 Pages'), ('OYO_UX_Evaluation_v3_Detailed_Report.pdf', 'OYO UX Evaluation v3 Detailed Report'), ('SkillOS_Detailed_PDF.pdf', 'SkillOS Detailed PDF'), ('SkillOS_PS_Presentation_Detailed.pdf', 'SkillOS PS Presentation Detailed'), ('Slack_Channel_Creation_UX_7_Pages.pdf', 'Slack Channel Creation UX 7 Pages'), ('Slack_UX_Detailed_Report_37_Pages.pdf', 'Slack UX Detailed Report 37 Pages'), ('Uber_Find_My_Ride_Case_Study_5_Page.pdf', 'Uber Find My Ride Case Study 5 Page'), ('Zepto_AOV_Varun_10_Slides.pdf', 'Zepto AOV 10 Slides'), ('Zepto_AOV_Varun_Kumar_5_Slides.pdf', 'Zepto AOV 5 Slides'), ('Zepto_AOV_Varun_detailed_16_slide.pdf', 'Zepto AOV detailed 16 slide'), ('Zomato_UX_Deck_10_Pages.pdf', 'Zomato UX Deck 10 Pages'), ('Zomato_UX_Deck_19_Pages.pdf', 'Zomato UX Deck 19 Pages')]
def _pages(f):
    m = re.search(r"(\d+)[ _](Pages?|Slides?|Page)", f, re.I); return (m.group(1) + " " + ("slides" if "lide" in m.group(2) else "pages")) if m else "PDF"
INTERVIEW_LINKS = [("NextLeap", "PM interview question bank", "Product design, strategy, metrics, RCA and more, by topic.", "https://nextleap.app/interview-preparation/product-management/questions"),
  ("NextLeap", "Guesstimate questions", "Guesstimates asked at top tech companies.", "https://nextleap.app/interview-preparation/product-management/questions/topic/guesstimates"),
  ("HelloPM", "PM interview preparation", "A free guide to every PM interview round.", "https://hellopm.co/resources-for-product-management-interview/"),
  ("HelloPM", "Root cause analysis (RCA) guide", "Step-by-step approach with worked examples.", "https://hellopm.co/how-to-approach-rca-questions/")]
DSA_ARTIFACT = 'https://claude.ai/artifact/7278116b7jCN2ny9XnmtVM#dsa'      # paste the Claude artifact link of the DSA handbook here
DS_ARTIFACT = 'https://claude.ai/artifact/7278116b7jCN2ny9XnmtVM#data-science'       # Data Science & AI handbook artifact link
GENAI_ARTIFACT = 'https://claude.ai/artifact/7278116b7jCN2ny9XnmtVM#genai'    # GenAI handbook artifact link
RES_PANEL = f'''    <div class="panel" id="p-resources" hidden>
      <div class="hb-hero"><div><div class="kicker">Free for everyone</div><h2 class="h2s" style="margin:4px 0 6px">Resources &amp; AI tools</h2>
        <p class="meta" style="margin:0">Every AI and product tool with its official website, the complete PM Master Handbook, interview practice, the PM frameworks cheat sheet, a PRD template and hand-picked free courses.</p></div></div>
      <h3 class="h3s hb-h">AI and product tools</h3><div class="tgroups" id="res-tools"></div>
      <h3 class="h3s hb-h">PM Master Handbook</h3><p class="meta" style="margin:-4px 0 12px">23 modules and 670 pages: 12 Product Core modules, an 11-class AI Tools Lab, frameworks, case studies, projects and interview prep.</p>
      <div class="hb-acts" style="margin-bottom:14px"><a class="btn btn-primary btn-sm" href="{HB_ART}" target="_blank" rel="noopener">Open the interactive handbook ↗</a><a class="btn btn-line btn-sm" href="handbook/Complete-PM-Master-Handbook.pdf" target="_blank" rel="noopener">Complete handbook PDF (670 pages, 20 MB) ↗</a></div>
      <h3 class="h3s hb-h" style="font-size:16px">Product Core modules</h3><div class="hb-list">{_hb_mods(HB_CORE)}</div>
      <h3 class="h3s hb-h" style="font-size:16px">AI Tools Lab</h3><div class="hb-list">{_hb_mods(HB_AI)}</div><h3 class="h3s hb-h" style="font-size:16px">Business AI Stack (chapters 24 to 31)</h3><div class="hb-list">{_hb_mods(HB_BIZ)}</div><h3 class="h3s hb-h">Complete AI tool guides (15)</h3><div class="hb-list">{"".join(f'<a class="hb-row" href="handbook/Guide-{n}-{f}.pdf" target="_blank" rel="noopener"><span class="hb-n">{int(n)}</span><span>{E(t)}</span><small>PDF ↗</small></a>' for n, f, t in HB_GUIDES)}</div><p class="meta"><a href="handbook/Complete-AI-Tools-Guides.pdf" target="_blank" rel="noopener">Complete AI tool guides (one PDF, 30 pages) ↗</a></p>
      <h3 class="h3s hb-h" style="font-size:16px">Libraries</h3><div class="hb-list">{HB_LIBROWS}</div>
      <h3 class="h3s hb-h">PM interview practice (free, on the original sites)</h3><p class="meta" style="margin:-4px 0 12px">Hand-picked public question banks and guides from other PM communities. Each link opens the original page in a new tab.</p>
      <div class="grid g4">{''.join(f'<a class="card tool" href="{u}" target="_blank" rel="noopener"><span class="ftag">{E(src)}</span><h3 style="margin-top:8px">{E(t)} ↗</h3><p>{E(d)}</p></a>' for src, t, d, u in INTERVIEW_LINKS)}</div>
      <h3 class="h3s hb-h">PM frameworks cheat sheet</h3>
      <div class="card table-wrap" style="padding:8px 16px"><table class="fw"><thead><tr><th>Framework</th><th>Use it to</th><th>How it works</th></tr></thead><tbody>{''.join(f'<tr><td><b>{E(a)}</b></td><td>{E(b)}</td><td class="meta">{E(c)}</td></tr>' for a, b, c in FW)}</tbody></table></div>
      <h3 class="h3s hb-h">PRD template</h3>
      <div class="card"><div class="tpl" id="prd">{E(PRD)}</div><button class="btn btn-line btn-sm" style="margin-top:14px" type="button" onclick="navigator.clipboard.writeText(document.getElementById('prd').innerText).then(()=>this.textContent='Copied ✓')">Copy template</button></div>
      <h3 class="h3s hb-h">Free courses</h3>
      <div class="grid g3">{''.join(f'<a class="card tool" href="{u}" target="_blank" rel="noopener"><h3>{E(a)} ↗</h3><p>{E(b)}</p></a>' for a, b, u in FREE)}</div>
    </div>
'''
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import restabs
_pm = RES_PANEL
_pm = _pm[_pm.index('<h3 class="h3s hb-h">PM Master Handbook</h3>'):_pm.rindex('</div>')]
_pm = _pm.replace('<div class="tgroups" id="res-tools"></div>', '<div class="tgroups" data-res-tools="ai-pm"></div>')
_pm = _pm.replace('PM Master Handbook</h3>', 'PM Master Handbook</h3>')
_hero = ('<div class="hb-hero"><div><div class="kicker">AI-First Product Management</div><h2 class="h2s" style="margin:4px 0 6px">Resources for Product Managers</h2>'
         '<p class="meta" style="margin:0">The PM Master Handbook, AI and product tools with their official websites, interview practice, a frameworks cheat sheet, a PRD template and free courses.</p>'
         '<div class="hb-acts" style="margin-top:12px"><a class="btn btn-primary btn-sm" href="https://claude.ai/artifact/XmhTL4Yv72bgmSFFuR2hzz" target="_blank" rel="noopener" data-nogate>Open the PM handbook library: all 68 PDFs ↗</a>'
         '<a class="btn btn-line btn-sm" href="read.html?doc=handbook/pm-extras/PM-Glossary-Handbook.pdf">PM Glossary Handbook</a>'
         '<a class="btn btn-line btn-sm" href="read.html?doc=handbook/pm-extras/Tokens-Pricing-and-Tokenization-Handbook.pdf">Tokens, Pricing and Tokenization</a>'
         '<a class="btn btn-line btn-sm" href="read.html?doc=handbook/pm-extras/Vibe-Coding-Non-Coder-Addendum.pdf">Vibe Coding addendum</a></div></div></div>')
_RES_PM = _hero + _pm  # kept for the learning-platform source (_hero is reused later)
_LP_SOURCE = restabs.source_html(_RES_PM, dict(dsa_artifact=DSA_ARTIFACT, ds_artifact=DS_ARTIFACT, genai_artifact=GENAI_ARTIFACT))
_LP_URLS = set(re.findall(r'href="(https?://[^"]+)"', _LP_SOURCE))  # external links already on the Learning platform
res = uhero("Upskill for free · Free resources", 'Free <span class="g">resources</span>', "Go straight to any programme on the Learning platform, or explore tools, learning sites, context engineering, evals, and LLMs and RAG. Register once with your details to open any handbook, PDF or file.") + f"""
<section style="padding-top:36px"><div class="wrap">
{restabs.build(_hero + _pm, dict(dsa_artifact=DSA_ARTIFACT, ds_artifact=DS_ARTIFACT, genai_artifact=GENAI_ARTIFACT), exclude=_LP_URLS)}
</div></section>
"""
LMS_RES = ('    <div class="panel" id="p-resources" hidden>\n      <div class="hb-hero"><div><div class="kicker">Free for everyone</div><h2 class="h2s" style="margin:4px 0 6px">Resources &amp; AI tools</h2>'
           '<p class="meta" style="margin:0">Go straight to any programme on the Learning platform, or explore tools, context engineering, evals, and LLMs and RAG.</p></div></div>\n'
           + restabs.build(_hero + _pm, dict(dsa_artifact=DSA_ARTIFACT, ds_artifact=DS_ARTIFACT, genai_artifact=GENAI_ARTIFACT), scope="lms", exclude=_LP_URLS) + "\n    </div>\n")
import tooltuts
_tt_html, _tt_n = tooltuts.build()
tt = uhero("Upskill for free · Resources & AI tools", 'Tool <span class="g">tutorials</span>', f"All {_tt_n} tools taught in our programs: a free official tutorial, the official website and the SkillNavora lesson for each, including complete Figma and n8n tutorials.") + f"""
<section style="padding-top:28px"><div class="wrap">{_tt_html}</div></section>"""
_tt_banner = '<section style="padding:24px 0 0"><div class="wrap"><div class="card" style="border:2px solid var(--brand,#6C4CF5);display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between"><div style="max-width:720px"><div class="kicker">New · step-by-step course</div><b style="font-size:18px">AI Builder Tools: Claude, Claude Code, ChatGPT &amp; Codex, Gemini, Lovable</b><p class="meta" style="margin:4px 0 0">What each tool can do and how: create a website, add pages, connect tools and other websites, publish on your own domain.</p></div><div style="display:flex;gap:8px;flex-wrap:wrap"><a class="btn btn-primary" href="ai-builder-tools.html">Open the course</a><a class="btn btn-line" href="ai-academy-interactive.html#builder-tools">Interactive</a><a class="btn btn-line" href="handbook/AI_Builder_Tools.pdf">PDF</a></div></div></div></section>'
_tt_i = tt.find('</div></div>') + len('</div></div>') if tt.startswith('<div class="hero"') else 0
import aiguides_page as _agp
page("tools.html", "Tool tutorials · SkillNavora", "Free tutorials for every AI, product, design, automation and data tool in SkillNavora programs, including complete Claude, ChatGPT, Git and GitHub guides.", tt[:_tt_i] + _tt_banner + _agp.hub_card() + _mm.section_html() + tt[_tt_i:], "tools.html")
for _p, _t, _d, _b, _a in _agp.pages():
    page(_p, _t, _d, _b, _a)
import practice
_pt_html, _pt_n = practice.tests_page()
page("tests.html", "Practice tests · SkillNavora", "Free practice tests for product management, data science, SQL, Excel, Python, Power BI, GenAI, agents and more, with hints and solutions.",
     uhero("Upskill for free · Practice & test yourself", 'Practice <span class="g">tests</span>', f"{_pt_n} questions and exercises from every SkillNavora handbook. Get a hint when you are wrong, then try again.") + f"""<section style="padding-top:28px"><div class="wrap">{_pt_html}</div></section>""", "tests.html")
_iv_html, _iv_n = practice.questions_page()
page("questions.html", "Top 100 interview questions · SkillNavora", "The top 100 interview questions with model answers for AI product management, data science and AI, and GenAI and agents.",
     uhero("Upskill for free · Practice & test yourself", 'Top 100 <span class="g">interview questions</span>', "For AI Product Management, Data Science & AI, and GenAI & Agents, with model answers and the lesson that teaches each topic.") + f"""<section style="padding-top:28px"><div class="wrap">{_iv_html}</div></section>""", "questions.html")
GUIDE_TRACK = {"guides/sfmc.html": "sfmc", "guides/digital-marketing.html": "marketing", "guides/content-creation.html": "content", "guides/fde.html": "fde", "guides/public-speaking.html": "speaking"}
_cat = json.load(open(os.path.join(OUT, "data-science/catalog.json")))
_tr = {t["id"]: t for t in _cat["tracks"]}
for _gp, _tid in GUIDE_TRACK.items():
    _t = _tr.get(_tid)
    if not _t or not _t["lessons"]: continue
    _L = _t["lessons"][0]
    _src = "../data-science/" + _L["page"]; _pdf = "../data-science/" + _t["pdf"]
    _body = uhero("Programs · Other programs", E(_t["name"]), E(_t["desc"])) + f"""
<section style="padding-top:24px" data-gate-lock="{E(_t['name'])} complete guide"><div class="wrap">
  <div class="acts" style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:16px"><a class="btn btn-primary" href="{_pdf}">Complete guide PDF</a><a class="btn btn-line" href="../contact.html">Ask about live training</a><a class="btn btn-line" href="../tests.html#other">Practice test</a><a class="btn btn-line" href="../questions.html#other">Interview questions</a></div>
  {'<div class="card" style="margin:0 0 16px;border:2px solid var(--brand,#6C4CF5)"><b>Practise with the AI Speaking Coach:</b> <a href="../speaking-coach.html#free">Free speech (any topic)</a> · <a href="../speaking-coach.html#shadow">Shadowing</a> · <a href="../speaking-coach.html#engint">English interview practice</a> · <a href="../speaking-coach.html#drill">Pronunciation drills</a> · <a href="../speaking-coach.html#learn-english">Free videos &amp; websites to learn English</a></div>' if _tid == "speaking" else ""}
  <p class="meta" style="margin:0 0 12px">The complete guide is below. It opens right here: scroll inside it, or download the PDF.</p>
  <iframe class="guide-frame" src="{_src}" title="{E(_t['name'])} complete guide" loading="lazy" style="width:100%;height:85vh;border:1px solid var(--line,#e2dcf3);border-radius:16px;background:#fff"></iframe>
</div></section>"""
    if _gp == "guides/digital-marketing.html":
        _dm = ('<section style="padding-top:24px"><div class="wrap"><div class="kicker">New chapters</div><h2 class="sec-h">Meta, social media, Google Ads and lead generation</h2>'
               '<p class="meta" style="max-width:70ch">Chapter 30 explains Meta Business Suite, organic social media and Google Ads (PPC) step by step. Chapter 31 shows how to build a one-page website for any firm and turn its enquiries into customers. Both are in the Business AI Stack handbook.</p>'
               '<div class="acts" style="display:flex;flex-wrap:wrap;gap:10px;margin:12px 0 18px"><a class="btn btn-primary" href="../handbook/Module-30-Digital-Marketing-Meta-Social-PPC.pdf" target="_blank" rel="noopener">Chapter 30: Meta, social and Google Ads ↗</a><a class="btn btn-line" href="../handbook/Module-31-One-Page-Site-Lead-Generation.pdf" target="_blank" rel="noopener">Chapter 31: One-page site and leads ↗</a><a class="btn btn-line" href="../handbook/Business-AI-Stack-Handbook.pdf" target="_blank" rel="noopener">Full Business AI Stack handbook ↗</a></div></div></section>')
        _body = _body.replace('<section style="padding-top:24px"', _dm + '<section style="padding-top:24px"', 1)
    if _gp == "guides/fde.html":
        # Programme tagline under the heading, then the FDE handbook block (interactive artifact + 23 PDFs) above the guide.
        _body = _body.replace("</h1>", '</h1><p class="lead" style="font-weight:700;margin-bottom:6px">From Non-Coder to Enterprise AI Builder: Learn, Build, Deploy and Launch Your AI Business.</p>', 1)
        _fde = '<section style="padding-top:24px"><div class="wrap">' + restabs.fde_box().replace('href="read.html', 'href="../read.html') + '</div></section>'
        _body = _body.replace('<section style="padding-top:24px"', _fde + '<section style="padding-top:24px"', 1)
    page(_gp, f"{_t['name']} complete guide · SkillNavora", _t["desc"], _body, _gp)
import labpage
_lb_html, _lb_n = labpage.build()
page("lab.html", "Practice Lab · SkillNavora", "Free practice lab: run SQL, Excel formulas and Python in your browser, spot the trap and see the fix. AI PM and GenAI real-life scenarios with hints.",
     uhero("Upskill for Free · Interview Prep", 'Practice <span class="g">Lab</span>', f"{_lb_n} hands-on challenges from basic to advanced. Run real SQL, Excel formulas and Python in your browser, spot the trap before your interviewer does, and see the fix. Free, no sign-up.")
     + f"""<section style="padding-top:24px"><div class="wrap">{_lb_html}</div></section>""", "lab.html", '<script src="{r}assets/vendor/formula-parser.min.js"></script><script src="{r}assets/lab.js"></script>')
_AIJS = '<script src="{r}assets/ai.js"></script>'
aipages.write_index(OUT)
page("ai.html", "AI Studio: free AI Tutor, PRD Writer and Speaking Coach · SkillNavora", "Free AI tools for learners: an AI Tutor for PM, data and GenAI questions, an AI PRD Writer, an AI Speaking Coach for English and interviews, and AI mock interviews.",
     uhero("Free · Built into SkillNavora", 'AI <span class="g">Studio</span>', "Your AI tutor, PRD writer, speaking coach and interview coach, all in one place. Ask, write, speak and practise without leaving SkillNavora.") + aipages.hub(), "ai.html")
page("ai-tutor.html", "AI Tutor · SkillNavora", "Ask the SkillNavora AI Tutor any question on product management, Excel, SQL, Python, Power BI, Tableau, machine learning, GenAI, agents, careers or English.",
     uhero("AI Studio · AI Tutor", 'Ask <span class="g">Navora</span>, your AI Tutor', "Clear answers with examples, code and the right SkillNavora lesson, 24×7. English, Hindi or Hinglish.") + aipages.tutor(), "ai-tutor.html", _AIJS)
page("prd-writer.html", "AI PRD Writer · SkillNavora", "Free AI PRD writer: turn a product idea into a complete product requirements document with personas, user stories, requirements, metrics and a launch plan.",
     uhero("AI Studio · AI PRD Writer", 'Idea to <span class="g">PRD</span> in a minute', "Describe your product idea. Get a complete PRD with users, stories, requirements, success metrics and launch plan, then refine it by asking.") + aipages.prd(), "prd-writer.html", _AIJS)
page("pm-toolkit.html", "AI PM Toolkit · SkillNavora", "Free AI PM toolkit: customer problem discovery, opportunity sizing and prioritization, A/B test design, API integration planning, launch planning, metrics, user research, competitive analysis, user stories, roadmaps and stakeholder updates.",
     uhero("AI Studio · AI PM Toolkit", 'Find your next <span class="g">PM superpower</span>', "Pick a capability, add your context, review the result. 13 product-management capabilities that turn your situation into a ready-to-use deliverable.") + aipages.pm_toolkit(), "pm-toolkit.html", _AIJS)
HASH_JS = """<script>(function(){var m=location.hash.slice(1);if(!m)return;var b=document.querySelector('#sc-modes [data-mode="'+m+'"]');if(b){b.click();b.scrollIntoView({block:'nearest'})}})();</script>"""
page("speaking-coach.html", "AI Speaking Coach · SkillNavora", "Free AI speaking coach: practise English, public speaking and interview answers out loud and get scores for fluency, grammar, structure and pace.",
     uhero("AI Studio · AI Speaking Coach", 'Speak with <span class="g">confidence</span>', "Answer out loud. Get instant scores for fluency, grammar, structure and pace, the exact words to fix, a better version to listen to, and your next drill.") + aipages.speaking(), "speaking-coach.html", _AIJS + HASH_JS)

def _ps_card(href, icon_path, title, text, tag):
    return (f'<a class="ps-card" href="{href}"><span class="ps-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{icon_path}</svg></span>'
            f'<span class="ps-txt"><b>{title}</b><small>{text}</small><em>{tag}</em></span><span class="ps-go" aria-hidden="true">→</span></a>')
_PS_TOPICS = [
    ("speaking-coach.html", '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2M12 19v3"/>', "Speak with AI", "Talk out loud. Get scores for fluency, grammar, structure and pace.", "Start here"),
    ("speaking-coach.html#engint", '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>', "Interview Questions", "Common English interview questions, with model answers and feedback.", "Practice"),
    ("speaking-coach.html#present", '<path d="M3 3h18v12H3zM8 21h8M12 15v6"/>', "Prepare for a Topic", "Build a short talk on any topic in five steps, then practise it.", "Plan and speak"),
    ("speaking-coach.html#free", '<path d="M4 4h16v12H8l-4 4z"/>', "Free Speech", "Speak on any topic you choose for one minute. No script needed.", "Open practice"),
    ("speaking-coach.html#shadow", '<path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/>', "Shadowing", "Repeat a sentence right after a model speaker, to copy rhythm and sounds.", "Listen and repeat"),
    ("speaking-coach.html#english", '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>', "Everyday English", "Daily conversation: ordering food, making calls, meeting people.", "Everyday practice"),
    ("guides/public-speaking.html", '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/>', "Public speaking guide", "Confidence, structure, storytelling and how to handle nerves.", "Read"),
    ("data-science/lessons/speaking-01-public-speaking-complete-guide-confidence-structure-storytel.html", '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>', "Speaking lesson (course)", "The full lesson from the Data Science and AI course.", "Lesson"),
]
_ps_cards = "".join(_ps_card(*t) for t in _PS_TOPICS)
_ps_steps = [
    ("Pick the topic", "Choose one idea you know well, in one sentence."),
    ("Set the goal", "Say what the listener should do or feel after one minute."),
    ("Outline three points", "One opening line, three short points, one closing line."),
    ("Speak it out loud", "Talk for one minute. Record it if you can."),
    ("Check and repeat", "Notice one thing to fix. Speak again and time yourself."),
]
_ps_steps_html = "".join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in _ps_steps)
PS_CSS = """<style>
.ps-wrap{max-width:1080px;margin:0 auto;padding:0 16px}
.ps-grid{display:grid;gap:14px;grid-template-columns:1fr;margin:8px 0 6px}
@media(min-width:640px){.ps-grid{grid-template-columns:1fr 1fr}}
@media(min-width:980px){.ps-grid{grid-template-columns:1fr 1fr 1fr}}
.ps-card{display:flex;gap:14px;align-items:flex-start;padding:18px;border-radius:16px;background:var(--surface,#0d1b18);border:1px solid var(--line,#1d3a36);color:inherit;text-decoration:none;transition:transform .15s,border-color .15s;min-width:0}
.ps-card:hover,.ps-card:focus-visible{transform:translateY(-2px);border-color:var(--brand,#54e0c4);outline:none}
.ps-ico{flex:0 0 46px;height:46px;border-radius:12px;display:grid;place-items:center;background:var(--brand,#54e0c4);color:var(--on-brand,#04211c)}
.ps-ico svg{width:24px;height:24px}
.ps-txt{display:flex;flex-direction:column;gap:3px;min-width:0}
.ps-txt b{font-size:17px;line-height:1.3}
.ps-txt small{color:var(--muted,#9fb6b1);font-size:14.5px;line-height:1.5}
.ps-txt em{font-style:normal;font-size:12px;font-weight:700;letter-spacing:.04em;text-transform:uppercase;color:var(--brand,#54e0c4);margin-top:4px}
.ps-go{margin-left:auto;font-size:20px;color:var(--brand,#54e0c4)}
.ps-steps{list-style:none;padding:0;margin:0;display:grid;gap:10px;counter-reset:s}
.ps-steps li{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;padding:14px 16px;border-radius:14px;background:var(--surface,#0d1b18);border:1px solid var(--line,#1d3a36);counter-increment:s}
.ps-steps li::before{content:counter(s);grid-row:span 2;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:var(--brand,#54e0c4);color:var(--on-brand,#04211c);font-weight:800}
.ps-steps span{color:var(--muted,#9fb6b1);font-size:15px}
</style>"""
PS_BODY = uhero("Public speaking · English", 'Speak English with <span class="g">confidence</span>', "Every English and speaking topic is in this one place. Pick a topic below. Each one opens the right practice tool, with no account needed to start.") + f"""
<section><div class="ps-wrap"><div class="ps-grid">{_ps_cards}</div></div></section>
<section><div class="ps-wrap"><h2 class="sec-h" style="font-size:26px">Prepare for a topic in five steps</h2><p class="sub">Use this whenever you need to speak on something you did not expect.</p><ol class="ps-steps">{_ps_steps_html}</ol></div></section>
<section><div class="ps-wrap"><div class="card" style="padding:18px"><b>New to speaking English?</b> Start with <a href="speaking-coach.html">Speak with AI</a>, then do one short Shadowing round a day. Practise Free Speech once a week and check your score each time.</div></div></section>
"""
def _ps_guide_html():
    """The Complete Public Speaking Guide lesson, placed in the Complete guide tab with its links made to work from this page."""
    src = open(os.path.join(OUT, "data-science/lessons/speaking-01-public-speaking-complete-guide-confidence-structure-storytel.html"), encoding="utf-8").read()
    main = re.search(r"<main[^>]*>(.*?)</main>", src, re.S).group(1)
    main = main.replace('"../../read.html', '"read.html').replace('"../img/', '"data-science/img/')
    main = re.sub(r"<(/?)h1(\b[^>]*)>", r"<\1h2\2>", main)  # the page header is the one main heading
    return ('<style>.ps-guide{min-width:0;overflow-wrap:anywhere}.ps-guide pre{max-width:100%;overflow-x:auto;white-space:pre}.ps-guide table{display:block;max-width:100%;overflow-x:auto}</style>'
            '<div class="wrap ps-guide" style="padding-top:20px">' + main + '</div>')
_PS_CUT = PS_BODY.index("\n<section>")  # the page header stays above the tabs
_PS_PRACTICE, _PS_SECTIONS = PS_BODY[:_PS_CUT], PS_BODY[_PS_CUT:]
_PS_TABS = aipages.tabgroup("ps-tabs", [
    ("practice", "Practice", '<div style="padding-top:20px">' + _PS_SECTIONS + '</div>'),
    ("guide", "Complete Guide", _ps_guide_html()),
], "Public speaking sections")
page("public-speaking.html", "Public Speaking Practice and Complete Guide · SkillNavora", "Public speaking practice and the complete guide: confidence, structure, storytelling, slides, Q&A, free speech, shadowing and everyday English, in one place.", PS_CSS + _PS_PRACTICE + _PS_TABS, "public-speaking.html")
def _op_card(p, n, sm, ic):
    return _ps_card(p, ic, n, sm, "Reading and details")
_OP_TABS = [
    ("main", "Main programs", '<div class="wrap"><div class="ps-grid" style="padding-top:20px">' + "".join(_op_card(*x) for x in OTHER_MAIN) + '</div></div>'),
    ("all", "All other programs", '<div class="wrap"><div class="ps-grid" style="padding-top:20px">' + "".join(_op_card(*x) for x in OTHER_PROGRAMS) + '</div></div>'),
]
page("other-programs.html", "Other programs · SkillNavora", "SFMC training, digital marketing, forward deployed engineering, public speaking, content creation and every other SkillNavora program, with reading material.",
     PS_CSS + uhero("Programs · Other", 'Other <span class="g">programs</span>', "SFMC training, digital marketing, forward deployed engineering and public speaking first. Every other program is under All other programs.") + aipages.tabgroup("other-tabs", _OP_TABS, "Other programs sections"), "programs.html")

import reqdocs
reqdocs.write_templates(OUT)
_prdl, _prdn = reqdocs.prd_library()
page("prd-library.html", "PRD library: template, examples and 120 PRD ideas · SkillNavora", "Learn to write PRDs: a section-by-section PRD template with examples, framing tips, common mistakes, 120 PRD ideas across 15 industries and the best guides and apps.",
     uhero("Resources for PM · PRD library", f'PRD <span class="g">library</span>', f"How top product managers frame a PRD, a free template, and {_prdn} ideas across 15 industries you can turn into a full PRD with AI in one click.") + _prdl, "prd-library.html")
page("brd-frd.html", "BRD & FRD guide for business analysts · SkillNavora", "BRD vs FRD vs PRD, BRD and FRD templates, a traced sample, business analysis techniques, 25 project ideas and the best BA guides and tools.",
     uhero("Resources for Data Engineers · Business analyst", 'BRD &amp; <span class="g">FRD</span> guide', f"For business and data analysts: what goes into a Business Requirements Document and a Functional Requirements Document, free templates, and {len(reqdocs.BRD_IDEAS)} real project ideas to practise with AI.") + reqdocs.brd_frd(), "brd-frd.html")
import evals_course
page("ai-evals.html", "AI Evals for Product Managers: free PDF, basic to advanced · SkillNavora", "What AI evals are and how product managers use them: success criteria, golden datasets, LLM-as-judge, error analysis, RAG and agent evals, safety, A/B tests and monitoring. 10 classes and a free PDF.",
     uhero("AI Product Management · AI Evals", 'AI <span class="g">Evals</span> for Product Managers', f"How to measure, improve and safely launch AI features. {len(__import__('evals_course').CLASSES)} classes from basic to advanced, with templates, a metrics cheat sheet and interview questions.") + evals_course.web_page(), "ai-evals.html")
import coursekit, course_browser, course_brain, course_context, course_skills, course_orch, skillsmap
_K = 'AI Product Management · GenAI Launchpad'
for _C, _hero in [(course_browser.COURSE, (_K, 'Browser <span class="g">Automation</span> &amp; AI Agents')),
                  (course_brain.COURSE, (_K, 'Your AI <span class="g">Second Brain</span>')),
                  (course_context.COURSE, (_K + ' · Skill 1 of 7', 'Prompt &amp; <span class="g">Context</span> Engineering')),
                  (course_skills.COURSE, (_K + ' · Skill 2 of 7', 'AI <span class="g">Skills</span> &amp; Templates')),
                  (course_orch.COURSE, (_K + ' · Skill 7 of 7', 'Agent <span class="g">Orchestration</span> &amp; Monitoring'))] + [(_M, (_K + ' · Advanced AI PM', E(_M["title"]))) for _M in __import__("courses_more").ALL] + [(__import__("course_builder").COURSE, (_K + ' · AI tools', 'AI <span class="g">Builder</span> Tools')), (__import__("course_webauto").COURSE, (_K + ' · AI tools', 'Web <span class="g">Automation</span>: Webhooks, Triggers &amp; Playwright MCP')), (__import__("course_aiengineer").COURSE, ('Other programs · Career path', 'AI <span class="g">Engineer</span>: the complete path'))] + [(_N, ('AI tools · Tutorial', E(_N['title']))) for _N in __import__("course_nocode").ALL]:
    page(_C["page"], _C["title"] + ": free PDF, basic to advanced · SkillNavora", _C["intro"], uhero(_hero[0], _hero[1], _C["intro"]) + coursekit.web_page(_C), _C["page"])
page("grokbot-course.html", "Grokbot Mastery Course: from zero to commercial AI solutions · SkillNavora", "A complete beginner-to-advanced course on Grok Bot and the Grok API: tokens and costs, prompting, API code, chatbots, agents, RAG, business cases, production security, and three capstone projects.",
     __import__("grokbot_page").body(), "ai-academy.html")
page("ai-academy.html", "AI Skills Academy: every AI skills course in one place · SkillNavora", "All SkillNavora AI skills courses in one section: the 7 core AI skills and advanced AI product management topics, each with lessons, a PDF and an interactive version.",
     uhero("AI Product Management · GenAI Launchpad", 'AI Skills <span class="g">Academy</span>', "Every AI skills course in one place: lessons, free PDFs and interactive versions, from prompting and context to strategy, AI UX, pricing, governance and more.") + aipages.academy_tabs(academy.hub()), "ai-academy.html")
import academy_interactive, study_hub, study_library
page("practice-hub.html", "Interview Prep: questions, tests and quizzes · SkillNavora", "Interview questions with answers, practice tests and quizzes for PMs, data professionals and GenAI learners, in three tabs.",
     uhero("Upskill for Free · Interview Prep", 'Interview <span class="g">Prep</span>', "Top 100 interview questions with answers, practice tests with hints and a quiz zone. Pick a tab to start.") + aipages.practice_hub(), "practice-hub.html")
page("ai-academy-interactive.html", "Interactive AI Skills Academy · SkillNavora", "All AI skills courses as one interactive page: tabs for every course, illustrated classes, takeaways, practice, cheat sheets and interview questions.",
     academy_interactive.site_html(), "ai-academy.html")
page("study-library.html", "Study Library: all study material by programme · SkillNavora", "All SkillNavora study material in one page with five tabs: AI Product Management, AI for Data Engineers, AI Engineer, GenAI Launchpad and Tools, with every lesson, class, PDF and practice set listed once.",
     uhero("Upskill for free · Study library", 'Study <span class="g">Library</span>', "Pick your programme: AI Product Management, AI for Data Engineers, AI Engineer or GenAI Launchpad. Every lesson, class and PDF is listed once, under the programme it belongs to.") + study_hub.build(), "study-library.html")
# Study Hub and Study Library were two copies of the same index; the old address forwards to the one page, keeping the tab
open(os.path.join(OUT, "study-hub.html"), "w", encoding="utf-8").write(
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Study Library · SkillNavora</title><meta name="robots" content="noindex">'
    f'<link rel="canonical" href="{DOMAIN}/study-library"><meta http-equiv="refresh" content="0; url=study-library.html">'
    '<script>location.replace("study-library.html"+location.hash)</script></head><body><p>The Study Hub is now the <a href="study-library.html">Study Library</a>.</p></body></html>')
page("ai-skills-map.html", "AI Skills Map: every AI skill and where to learn it · SkillNavora", "The complete AI skills catalogue for professionals: prompting, context, skills, second brain, research, evals, automation, orchestration, media, engineering and PM skills, mapped to free SkillNavora lessons, plus what job descriptions ask for.",
     uhero("AI Studio · AI Skills Map", 'Every <span class="g">AI skill</span>, one map', "What to learn first, the full catalogue of AI skills, and exactly where to learn each one on SkillNavora, plus the skills employers ask for in AI-era job descriptions.") + skillsmap.page(), "ai-skills-map.html")
page("resources.html", "Resources & AI tools · SkillNavora", "Handbooks, PDFs, AI tools, practice sites and useful links for product managers, data engineers and GenAI learners.", res, "resources.html")
import topic_pages
import tempfile as _tf
_src = os.path.join(_tf.gettempdir(), "sn_learning_platform_source.html")
open(_src, "w", encoding="utf-8").write("<!doctype html><html><body>" + _LP_SOURCE + "</body></html>")
topic_pages.build(page, uhero, OUT, source=_src)
_sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "gap"))
import ai_pm_industry
ai_pm_industry.build(page, uhero, OUT)
import ds_extras  # replaces the course gap check; the old address forwards here
ds_extras.build(page, uhero, OUT)
_sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfmc"))
import sfmc_page
sfmc_page.build(page, uhero, OUT)

# ================================================================ CONTACT
contact = uhero("Contact us", 'We\'re here to <span class="g">help</span>', "Questions about programs, fees or schedules? WhatsApp is the fastest way to reach us, or send a message below.") + """
<section><div class="wrap cgrid">
  <ul class="clist" id="clist"></ul>
  <form id="form" class="card form">
    <h3 style="font-size:20px">Send a message</h3>
    <div class="row2"><label>Name<input name="name" required autocomplete="name"></label><label>Email<input name="email" type="email" required autocomplete="email"></label></div>
    <label><span class="req">Phone / WhatsApp</span><input name="phone" required inputmode="tel" maxlength="20" autocomplete="tel" placeholder="+91 98765 43210"></label>
    <label>I'm interested in<select name="interest"><option>AI-First Product Management</option><option>AI-First Data Engineer</option><option>GenAI Launchpad</option><option>Corporate or college training</option><option>Something else</option></select></label>
    <label>Message<textarea name="message" required placeholder="Tell us about your background and goals"></textarea></label>
    <input type="checkbox" name="botcheck" hidden>
    <button class="btn btn-primary" type="submit">Send message</button>
    <p class="meta" id="msg" aria-live="polite" style="margin:0"></p>
  </form>
</div></section>"""
WHY_US = [
    ("AI-first, not AI-added", "Every program is built around how teams work in 2026: Claude, ChatGPT, Copilot, agents, MCP and no-code automation are part of every module, not a bonus lecture at the end."),
    ("Taught by a working product leader", "You learn from people who ship products at large companies today, so the frameworks, interview questions and case studies match what hiring managers actually ask."),
    ("Free handbooks you can keep", "A 670-page PM Master Handbook, a 1,200+ page Data Science & AI handbook and a GenAI Launchpad handbook, with a PDF for every lesson, free for every registered learner."),
    ("Learn by doing", "Real outputs from runnable code, datasets, Excel workbooks, Power BI and Tableau case studies, n8n and Figma projects and a capstone in every track, so you finish with proof of work."),
    ("Practice that tells you why", "Practice tests with hints and worked solutions, 100 top interview questions for each career path, mock interviews with AI feedback and real product challenges."),
    ("Portfolio and career guidance", "Resume and LinkedIn reviews, portfolio projects on GitHub and Tableau Public, a curated job board and interview preparation until you are ready to apply."),
    ("Small live cohorts", "Live classes with doubt-clearing, recordings in the LMS, assignments with feedback and a community of peers from product, data and engineering."),
    ("Built for Indian careers", "Examples in rupees, Indian companies and datasets, salary and offer guidance for the Indian market, and classes timed for working professionals."),
]
CMP = [("Curriculum", "Updated for 2026: AI agents, MCP, Claude Code, n8n", "Often pre-GenAI syllabus"), ("Teaching", "Working product and data leaders", "Full-time trainers"),
       ("Materials", "Free handbooks and PDFs for every lesson", "Slides only, locked after the course"), ("Practice", "Tests with hints, 100 questions per path, AI mock interviews", "Few graded exercises"),
       ("Outcome", "Portfolio, GitHub, Tableau Public and job board", "Certificate only")]
about = uhero("About Us", 'About <span class="g">SkillNavora</span>', "An all-in-one place to learn AI-first product management, data science and AI, and generative AI: live programs, free handbooks, practice tests and career support.") + f"""
<section style="padding-top:32px"><div class="wrap about-hero-grid">
  <div><div class="kicker">Our mission</div><h2 class="sec-h">Make every professional AI-first</h2>
    <p class="sub">SkillNavora started with a simple observation: most courses teach yesterday's job. Product managers, analysts and engineers now work with AI assistants, agents and automation every day, and learners need practical, honest training for that world. We combine live classes with free, detailed handbooks so anyone can learn at their own pace and come back to the material for years.</p></div>
  <div class="card" style="padding:22px"><h3 style="margin:0 0 10px">What you will find here</h3><ul class="checks"><li>Three flagship programs: AI-First PM, AI-First Data Engineer, GenAI Launchpad</li><li>Other programs: SFMC, digital marketing, content creation, Forward Deployed Engineer</li><li>Free handbooks, tool tutorials, practice tests and interview questions</li><li>Job board, referrals and portfolio support</li></ul></div>
</div></section>
<section id="team" class="tint"><div class="wrap"><div class="kicker">SkillNavora team</div><h2 class="sec-h">Our team</h2>
  <div class="card founder" style="padding:24px;margin-top:20px"><div><h3 style="margin:0">Built by practitioners</h3><p class="meta" style="margin:4px 0 12px">Product, data and AI professionals</p>
    <p style="margin:0">SkillNavora is built by people who work in product, data and AI. The handbooks and curriculum come from that work, and the instructors and mentors for each cohort are introduced before it starts.</p>
    <div class="acts" style="margin-top:14px"><a class="btn btn-line btn-sm" href="contact.html">Contact the team</a></div></div></div>
</div></section>
<section id="why-us"><div class="wrap"><div class="kicker">Why us</div><h2 class="sec-h">Why learners choose SkillNavora</h2>
  <div class="why-grid" style="margin-top:22px">{''.join(f'<div class="why-card"><div class="n">{i:02d}</div><h3>{E(t)}</h3><p class="meta" style="margin:0">{E(d)}</p></div>' for i, (t, d) in enumerate(WHY_US, 1))}</div>
  <h3 class="h3s" style="margin-top:36px">SkillNavora compared with a typical course</h3>
  <div class="card table-wrap" style="padding:8px 16px;margin-top:12px"><table class="cmp"><thead><tr><th></th><th>SkillNavora</th><th>Typical course</th></tr></thead><tbody>{''.join(f'<tr><th>{E(a)}</th><td>{E(b)}</td><td class="meta">{E(c)}</td></tr>' for a, b, c in CMP)}</tbody></table></div>
</div></section>
<section class="tint"><div class="wrap"><div class="grid g3">
  <a class="card tool" href="reviews.html"><h3>Reviews →</h3><p>Read what learners say about the programs and mentors.</p></a>
  <a class="card tool" href="blogs.html"><h3>Blog →</h3><p>Guides on becoming a PM, AI tools, case studies and data careers.</p></a>
  <a class="card tool" href="contact.html"><h3>Contact us →</h3><p>WhatsApp, call or email the team about programs, fees and batches.</p></a>
</div></div></section>"""
page("about.html", "About Us · SkillNavora", "About SkillNavora: our mission, team and why learners choose our AI-first programs in product management, data science and generative AI.", about, "about.html")
page("contact.html", "Contact us · SkillNavora", "Contact SkillNavora on WhatsApp, phone or email about programs, fees and schedules.", contact, "contact.html")

# ================================================================ AUTH + LMS + ADMIN
login = f"""<div class="auth-page"><div class="auth-split">
  <div class="auth-side">
    <a class="logo" href="index.html" aria-label="SkillNavora home"><img class="lg lg-light" src="assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="assets/skillnavora-lockup-dark.png" alt="" height="36"></a>
    <div><h2>Welcome back ✨</h2><p>Live, AI-first programs to accelerate your career in product, data engineering and GenAI.</p>
    <ul class="checks"><li>Real-world case studies</li><li>Recordings, pre-reads and assignments in one place</li><li>1:1 mentoring and mock interviews</li></ul></div>
    <a class="side-link" href="programs.html">Explore programs →</a>
  </div>
  <div class="auth-card">
    <a class="logo mob" href="index.html" aria-label="SkillNavora home"><img class="lg lg-light" src="assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="assets/skillnavora-lockup-dark.png" alt="" height="36"></a>
    <h1 id="auth-title">Log in to your account</h1>
    <p class="meta" id="auth-sub" style="margin:0">Enter your email and we'll send you a sign-in link.</p>
    <p id="auth-msg" class="notice" hidden role="status" style="margin-top:16px;text-align:left"></p>
    <div id="auth-forms">
      <form id="s-email" class="form"><form id="f-email" class="form" style="display:contents">
      </form></form>
    </div>
  </div>
</div></div>"""
login = login.replace('''      <form id="s-email" class="form"><form id="f-email" class="form" style="display:contents">
      </form></form>''', f'''      <div id="s-email"><form id="f-email" class="form">
        <label id="name-row" hidden>Full name<input name="full_name" maxlength="120" autocomplete="name"></label>
        <label>Email<input name="email" type="email" required autocomplete="email" placeholder="you@gmail.com"></label>
        <button type="submit">Email me a sign-in link</button></form></div>
      <div id="s-code" hidden><form id="f-code" class="form">
        <div class="notice info" style="text-align:left">📩 We've emailed a sign-in link to <b id="code-to"></b>. Open the email and click <b>Sign in</b>. You'll be logged in automatically.</div>
        <p class="meta" style="margin:0">Didn't get it? Check your spam folder. If your email shows a code instead, enter it here:</p>
        <label>Code from the email<input name="token" required inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{{6,8}}" maxlength="8" placeholder="123456" class="otp"></label>
        <button type="submit">Verify and continue</button>
        <button type="button" class="linkbtn" data-step="s-email">← Use a different email</button></form></div>
      <div id="s-phone" hidden><form id="f-phone" class="form">
        <label>Mobile number<span class="otp-row"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option><option value="+65">🇸🇬 +65</option></select><input name="phone" required inputmode="tel" autocomplete="tel-national" placeholder="98765 43210"></span></label>
        <button type="submit" id="phone-go">Get OTP</button></form></div>
      <div id="s-pcode" hidden><form id="f-pcode" class="form">
        <p class="meta" style="margin:0">We sent an OTP to <b id="pcode-to"></b>.</p>
        <label>OTP<input name="token" required inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{{4,8}}" maxlength="8" placeholder="123456" class="otp"></label>
        <button type="submit">Verify and continue</button>
        <button type="button" class="linkbtn" data-step="s-phone">← Change number</button></form></div>
      <div id="s-pass" hidden><form id="f-pass" class="form">
        <label>Email<input name="email" type="email" required autocomplete="email"></label>
        <label>Password<input name="password" type="password" required autocomplete="current-password"></label>
        <button type="submit">Log in</button>
        <button type="button" class="linkbtn" data-step="s-forgot">Forgot your password?</button></form></div>
      <div id="s-signpw" hidden><form id="f-signpw" class="form">
        <label>Full name<input name="full_name" required maxlength="120" autocomplete="name"></label>
        <label>Email<input name="email" type="email" required autocomplete="email" placeholder="you@gmail.com"></label>
        <label>Create a password<input name="password" type="password" required minlength="8" autocomplete="new-password" placeholder="At least 8 characters"></label>
        <button type="submit">Create account</button></form></div>
      <div id="s-setpw" hidden><form id="f-setpw" class="form">
        <div class="notice ok" style="text-align:left">✅ You're signed in. Set a password so you can log in with your email and password next time.</div>
        <label>New password<input name="password" type="password" required minlength="8" autocomplete="new-password" placeholder="At least 8 characters"></label>
        <button type="submit">Save password and continue</button>
        <button type="button" class="linkbtn" id="setpw-skip">Skip for now</button></form></div>
      <div id="s-forgot" hidden><form id="f-forgot" class="form">
        <label>Email<input name="email" type="email" required autocomplete="email"></label>
        <button type="submit">Send reset link</button>
        <button type="button" class="linkbtn" data-step="s-pass">← Back</button></form></div>
      <div id="s-choose" hidden><div class="choose">
        <a href="lms.html"><span class="ci">{SVG('<rect x="3" y="3" width="18" height="7" rx="1.5"/><rect x="3" y="13" width="8" height="8" rx="1.5"/><rect x="14" y="13" width="7" height="8" rx="1.5"/>')}</span><b>My course dashboard</b><span>→</span></a>
        <a href="admin.html" id="go-admin" hidden><span class="ci">{SVG('<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>')}</span><b>Admin panel</b><span>→</span></a>
        <a href="teach.html" id="go-teach" hidden><span class="ci">{SVG('<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>')}</span><b>Teaching dashboard</b><span>→</span></a>
        <a href="programs.html"><span class="ci">{SVG('<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>')}</span><b>Explore SkillNavora programs</b><span>→</span></a>
      </div></div>
      <div id="methods">
        <div class="or">or</div>
        <button class="gbtn alt" id="m-google" type="button" hidden>{G}Continue with Google</button>
        <button class="gbtn alt" id="m-wa" type="button" hidden><span style="color:#25d366;display:inline-flex">{WA.replace('width="18" height="18"','width="20" height="20"')}</span>Continue with WhatsApp</button>
        <button class="gbtn alt" id="m-phone" type="button" hidden data-step="s-phone">{SVG('<rect x="6" y="2" width="12" height="20" rx="2"/><path d="M11 18h2"/>')}Continue with mobile number</button>
        <button class="gbtn alt" id="m-pass" type="button" data-step="s-pass">{SVG('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>')}Log in with password</button>
        <button class="gbtn alt" id="m-signpw" type="button" data-step="s-signpw">{SVG('<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M19 8v6M22 11h-6"/>')}Sign up with email and password</button>
        <button class="gbtn alt" id="m-email" type="button" data-step="s-email">{SVG('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M22 6l-10 7L2 6"/>')}Continue with email</button>
      </div>
      <p class="meta" id="switch" style="margin:18px 0 0"></p>
    </div>
    <p class="meta" style="margin:14px 0 0">Need help? <a data-wa="Hi SkillNavora, I need help logging in." href="contact.html">Contact support</a></p>
''')
page("login.html", "Log in · SkillNavora", "Log in to your SkillNavora learning dashboard.", login, "login.html", SB + '<script src="{r}assets/login.js"></script>', noindex=True, footer=False, wa=False, app=True)

reset = """<div class="auth-page"><div class="auth-card"><div class="logo"><img class="lg lg-light" src="assets/skillnavora-lockup.png" alt="SkillNavora" height="36"><img class="lg lg-dark" src="assets/skillnavora-lockup-dark.png" alt="" height="36"></div><h1>Set a new password</h1>
  <p id="auth-msg" class="notice" hidden role="status" style="margin-top:16px;text-align:left"></p>
  <form id="f-reset" class="form"><label>New password <span class="meta">(at least 8 characters)</span><input name="password" type="password" required minlength="8" autocomplete="new-password"></label>
  <label>Confirm new password<input name="confirm" type="password" required minlength="8" autocomplete="new-password"></label><button type="submit">Save new password</button></form></div></div>"""
page("reset.html", "Reset password · SkillNavora", "Set a new password.", reset, None, SB + '<script src="{r}assets/reset.js"></script>', noindex=True, footer=False, wa=False, app=True)

# Old dashboard links (e.g. in emails) go to the LMS.
page("dashboard.html", "SkillNavora LMS", "Redirecting to your LMS.", '<section><div class="wrap"><p>Taking you to your LMS… <a href="lms.html">Continue</a></p></div></section><script>location.replace("lms.html"+location.search)</script>', None, noindex=True, footer=False, wa=False, app=True)

lms = f"""<div class="lms-head"><div class="wrap">
  <div><div class="kicker" style="color:#c9bdff">My learning</div><h1 id="hello">Welcome!</h1><p>Your courses, live events, submissions and achievements in one place.</p>
    <div style="display:flex;gap:10px;margin-top:16px;flex-wrap:wrap"><a class="btn btn-ghost btn-sm" id="to-admin" href="admin.html" hidden>Admin panel</a><button class="btn btn-ghost btn-sm" data-signout type="button">Log out</button></div></div>
  <div class="milestone"><div><small>Achievements</small><span id="ring-text"></span></div><div id="ring"></div></div>
</div></div>
<section style="padding-top:26px"><div class="wrap">
  <p id="app-msg" class="notice" hidden role="status" style="margin-bottom:18px"></p>
  <div id="app" hidden>
    <div class="tabs" id="tabbar" role="tablist">
      <button role="tab" data-tab="overview">Overview</button><button role="tab" data-tab="courses">My courses</button><button role="tab" data-tab="handbook">PM Handbook</button><button role="tab" data-tab="resources">Resources &amp; AI tools</button><button role="tab" data-tab="events">My events</button>
      <button role="tab" data-tab="submissions">Submissions</button><button role="tab" data-tab="achievements">Achievements</button><button role="tab" data-tab="profile">Profile</button>
    </div>

    <div class="panel" id="p-overview">
      <div class="dgrid"><div class="col">
        <div><h2 class="h2s">Continue learning</h2><div class="list" id="ov-continue"></div></div>
        <div><h2 class="h2s">Upcoming events</h2><div class="list" id="ov-events"></div></div>
      </div><div class="col">
        <div class="card"><h3 class="h3s">Announcements</h3><div class="list" id="ov-news"></div></div>
        <div class="card hirecard"><span class="hc-ico">🤝</span><div><h3 class="h3s" style="margin:0 0 4px">Is your company hiring?</h3><p class="meta" style="margin:0 0 10px">Let us know and we'll send across the best profiles!</p><a class="btn btn-line btn-sm" href="hire.html">Get in touch →</a></div></div>
        <div class="card hirecard"><span class="hc-ico">🎁</span><div><h3 class="h3s" style="margin:0 0 4px">Refer &amp; earn</h3><p class="meta" style="margin:0 0 10px">Refer a friend or a candidate and earn a reward.</p><a class="btn btn-line btn-sm" href="refer.html">Refer now →</a></div></div>
        <div class="card"><h3 class="h3s">Need help?</h3>
          <form id="f-help" class="form"><label>Topic<select name="topic"><option>Book a 1:1 session</option><option>Resume or portfolio review</option><option>Mock interview</option><option>Help with an assignment</option><option>Something else</option></select></label>
          <label>Message<textarea name="message" required maxlength="4000" placeholder="What do you need, and when suits you?"></textarea></label><button class="btn btn-primary btn-sm" type="submit">Send request</button><p id="rq-msg" class="notice" hidden role="status"></p></form>
          <div class="list" id="rq-list" style="margin-top:14px"></div></div>
      </div></div>
      <h2 class="h2s" style="margin-top:40px">Our flagship programs</h2><div class="courses" id="ov-courses"></div>
    </div>

    <div class="panel" id="p-courses" hidden><h2 class="h2s">My courses</h2><div class="grid g2" id="mc-list"></div>
      <h2 class="h2s" style="margin-top:40px">Explore more programs</h2><div class="courses" id="mc-all"></div></div>

{HB_PANEL}{LMS_RES}    <div class="panel" id="p-events" hidden><h2 class="h2s">Upcoming</h2><div class="events" id="ev-up"></div><h2 class="h2s" style="margin-top:40px">Completed</h2><div class="events" id="ev-done"></div></div>

    <div class="panel" id="p-submissions" hidden><div class="dgrid">
      <div class="card"><h3 class="h3s">Submit your work</h3>
        <form id="f-submit" class="form"><label>For<select name="target"></select></label>
          <label>Title<input name="title" required maxlength="200" placeholder="e.g. UPI onboarding teardown"></label>
          <label>Link to your work<input name="link" type="url" required placeholder="https://… (Google Drive, Figma, GitHub, Notion)"></label>
          <label>Notes <span class="meta">(optional)</span><textarea name="notes" maxlength="4000" placeholder="What would you like feedback on?"></textarea></label>
          <button class="btn btn-primary" type="submit">Submit for review</button><p id="s-msg" class="notice" hidden role="status"></p></form>
        <p class="meta" style="margin:14px 0 0">Looking for something to work on? Try the <a href="challenges.html">free challenges</a>.</p></div>
      <div><h3 class="h3s">My submissions</h3><div class="list" id="s-list"></div></div>
    </div></div>

    <div class="panel" id="p-achievements" hidden><h2 class="h2s">Achievements</h2><p class="meta" style="margin:-8px 0 22px">Stand out by earning badges as you reach milestones.</p><div class="badges" id="ach"></div>
      <h2 class="h2s" style="margin-top:40px">Quiz scores</h2><div class="list" id="ach-quiz" style="max-width:640px"></div></div>

    <div class="panel" id="p-profile" hidden><div class="card" style="max-width:640px"><h3 class="h3s">My profile</h3>
      <form id="f-profile" class="form"><label>Full name<input name="full_name" maxlength="120" autocomplete="name"></label><label>Email<input name="email" disabled></label>
        <label>Phone or WhatsApp<input name="phone" maxlength="30" autocomplete="tel"></label><label>LinkedIn<input name="linkedin" maxlength="300" placeholder="https://www.linkedin.com/in/…"></label>
        <label>My goal<textarea name="goal" maxlength="1000" placeholder="e.g. Move into an AI PM role in 6 months"></textarea></label><button class="btn btn-primary" type="submit">Save profile</button><p id="pf-msg" class="notice" hidden role="status"></p></form></div></div>
  </div>

  <div id="course-view" hidden>
    <button class="btn btn-line btn-sm" id="cv-back" type="button">← My courses</button>
    <h1 id="cv-name" style="font-size:clamp(26px,3.6vw,36px);margin:20px 0 14px"></h1><div id="cv-prog" style="max-width:520px;margin-bottom:26px"></div>
    <div class="mods cmods" id="cv-mods"></div>
  </div>
</div></section>"""
page("lms.html", "My learning · SkillNavora", "Your SkillNavora LMS.", lms, "lms.html", '<script src="{r}assets/content.js"></script>' + SB + '<script src="{r}assets/lms.js"></script>', noindex=True, app=True)

admin = f"""<div class="lms-head"><div class="wrap"><div><div class="kicker" style="color:#c9bdff">Admin</div><h1>Admin panel</h1><p>Manage students, courses, events and reviews. <a href="admin-files.html" style="color:#fff;text-decoration:underline">Every PDF (open and share) →</a></p></div>
  <div style="display:flex;gap:10px;flex-wrap:wrap"><button class="btn btn-ghost btn-sm" id="refresh" type="button">Refresh</button><a class="btn btn-ghost btn-sm" href="lms.html">My LMS</a><button class="btn btn-ghost btn-sm" data-signout type="button">Log out</button></div></div></div>
<section style="padding-top:26px"><div class="wrap">
  <p id="app-msg" class="notice" hidden role="status" style="margin-bottom:18px"></p>
  <div id="denied" class="card" hidden><h3 class="h3s">You don't have admin access yet</h3><p>You're signed in as <b id="denied-email"></b>, which is a student account.</p>
    <p class="meta" style="margin:0 0 8px">To make this account an admin, open your Supabase project → <b>SQL Editor</b> → <b>New query</b>, paste this, click <b>Run</b>, then click <b>Refresh</b> above:</p>
    <pre class="tpl" id="denied-sql" style="white-space:pre-wrap"></pre>
    <button class="btn btn-line btn-sm" type="button" onclick="navigator.clipboard.writeText(document.getElementById('denied-sql').innerText).then(()=>this.textContent='Copied ✓')">Copy SQL</button>
    <p class="meta" style="margin:14px 0 0">Signed in with the wrong account? Use <b>Log out</b> above and log in with your admin email. Or go to <a href="lms.html">your LMS</a>.</p></div>
  <div id="app" hidden>
    <div class="tabs" role="tablist">
      <button role="tab" data-tab="overview">Overview</button><button role="tab" data-tab="students">Students</button><button role="tab" data-tab="enrol">Enrolments</button><button role="tab" data-tab="materials">Course materials</button>
      <button role="tab" data-tab="subs">Submissions<span class="n" id="n-subs" hidden></span></button><button role="tab" data-tab="events">Events</button>
      <button role="tab" data-tab="apps">Applications<span class="n" id="n-apps" hidden></span></button><button role="tab" data-tab="reqs">Requests<span class="n" id="n-reqs" hidden></span></button><button role="tab" data-tab="jobs">Job board</button><button role="tab" data-tab="news">Announcements</button><button role="tab" data-tab="pays">Payments</button><button role="tab" data-tab="teachers">Teachers</button><button role="tab" data-tab="admins">Admins</button><button role="tab" data-tab="health">Site check</button>
    </div>
    <div class="panel" id="p-overview">
      <div class="statrow"><div class="card stat"><small>Students</small><b id="o-students">0</b></div><div class="card stat"><small>Enrolments</small><b id="o-enr">0</b></div><div class="card stat"><small>Awaiting review</small><b id="o-waiting">0</b></div><div class="card stat"><small>Open requests</small><b id="o-open">0</b></div><div class="card stat"><small>New applications</small><b id="o-apps">0</b></div></div>
      <div class="dgrid"><div class="card table-wrap"><h3 class="h3s">Programs</h3><table class="tbl" style="min-width:480px"><thead><tr><th>Program</th><th>Students</th><th>Materials</th><th>Submissions</th></tr></thead><tbody id="o-courses"></tbody></table></div>
        <div class="card"><h3 class="h3s">Upcoming events: <span id="o-events">0</span></h3><ul class="checks"><li>Enrol paid students in <b>Enrolments</b>.</li><li>Add recordings and slides in <b>Course materials</b> after each class.</li><li>Review new work in <b>Submissions</b>.</li><li>Schedule live sessions in <b>Events</b>.</li></ul></div></div>
    </div>
    <div class="panel" id="p-students" hidden><div class="card"><label style="max-width:360px;margin-bottom:14px">Search<input id="st-q" type="search" placeholder="Name, email, phone or goal"></label>
      <div class="table-wrap"><table class="tbl"><thead><tr><th>Name</th><th>Contact</th><th>Goal</th><th>Progress</th><th>Submissions</th><th>Joined</th></tr></thead><tbody id="st-rows"></tbody></table></div></div></div>
    <div class="panel" id="p-enrol" hidden><div class="card" style="margin-bottom:20px"><h3 class="h3s">Enrol a student</h3><p class="meta" style="margin:-6px 0 14px">They need to create an account first. Enrolled students get the course, its materials and assignments in their LMS.</p>
      <form id="f-enrol" class="form"><div class="row2"><label>Student's account email<input name="email" type="email" required></label><label>Program<select name="course" data-courses></select></label></div><button class="btn btn-primary" type="submit" style="align-self:flex-start">Enrol student</button><p id="en-msg" class="notice" hidden role="status"></p></form></div>
      <div class="card table-wrap"><table class="tbl"><thead><tr><th>Student</th><th>Program</th><th>Status</th><th>Since</th><th></th></tr></thead><tbody id="en-rows"></tbody></table></div></div>
    <div class="panel" id="p-materials" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Add a recording, slides or link</h3>
      <form id="f-mat" class="form"><label>Program<select name="course" data-courses></select></label><label>Module<select name="module"></select></label>
        <div class="row2"><label>Type<select name="kind"><option value="recording">Recording</option><option value="slides">Slides</option><option value="reading">Reading</option><option value="assignment">Assignment brief</option><option value="link">Other link</option><option value="preread">Pre-course material</option></select></label><label>Title<input name="title" required maxlength="200" placeholder="e.g. Class 3 recording"></label></div>
        <label>Link<input name="url" type="url" required placeholder="https://… (YouTube unlisted, Google Drive, Notion)"></label><button class="btn btn-primary" type="submit">Add to course</button><p id="mat-msg" class="notice" hidden role="status"></p></form>
      <p class="meta" style="margin:14px 0 0">Only students enrolled in the program can see these links. For private videos, use links that require sign-in (e.g. Google Drive shared with the student) or unlisted videos.</p></div>
      <div><h3 class="h3s">Materials in this program</h3><div class="list" id="mat-list"></div></div></div></div>
    <div class="panel" id="p-subs" hidden><div class="card"><label style="max-width:300px;margin-bottom:14px">Show<select id="sub-filter"><option value="submitted">Awaiting review</option><option value="needs_changes">Needs changes</option><option value="reviewed">Reviewed</option><option value="all">All</option></select></label><div class="list" id="sub-list"></div></div></div>
    <div class="panel" id="p-events" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Create an event</h3>
      <form id="f-event" class="form"><label>Title<input name="title" required maxlength="200" placeholder="e.g. Build agentic workflows with n8n"></label><label>Description<textarea name="description" maxlength="4000"></textarea></label>
        <div class="row2"><label>Starts<input name="starts" type="datetime-local" required></label><label>Ends<input name="ends" type="datetime-local"></label></div>
        <label>Join link <span class="meta">(Google Meet, Zoom)</span><input name="join_url" type="url" placeholder="https://meet.google.com/…"></label><button class="btn btn-primary" type="submit">Create event</button><p id="ev-msg" class="notice" hidden role="status"></p></form></div>
      <div><h3 class="h3s">All events</h3><div class="list" id="ev-list"></div></div></div></div>
    <div class="panel" id="p-apps" hidden><div class="card"><div class="row2" style="max-width:520px;margin-bottom:14px"><label>Type<select id="app-kind"><option value="all">All</option><option value="application">Applications</option><option value="counselling">Counselling calls</option><option value="mentor">Mentor applications</option><option value="career">Careers applications</option><option value="contact">Contact form</option><option value="referral">Referrals</option><option value="hire">Hiring enquiries</option><option value="resource">Resource access (handbook / PDF visitors)</option></select></label><label>Status<select id="app-status"><option value="new">New</option><option value="contacted">Contacted</option><option value="enrolled">Enrolled</option><option value="closed">Closed</option><option value="all">All</option></select></label></div><div class="list" id="app-list"></div></div></div>
    <div class="panel" id="p-jobs" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Add a job</h3><p class="meta" style="margin:-6px 0 14px">Paste openings from LinkedIn or company career pages. They appear on the public Job board.</p>
      <form id="f-job" class="form"><div class="row2"><label>Job title<input name="title" required maxlength="160" placeholder="e.g. Associate Product Manager"></label><label>Company<input name="company" required maxlength="120"></label></div>
        <div class="row2"><label>Location<input name="location" maxlength="120" placeholder="Bengaluru, India"></label><label>Category<select name="category"><option value="product">Product</option><option value="ai">AI</option><option value="data">Data Engineering</option></select></label></div>
        <div class="row2"><label>Experience<input name="experience" maxlength="40" placeholder="e.g. 0-2 years"></label><label>Type<select name="job_type"><option>Full time</option><option>Internship</option><option>Contract</option><option>Remote</option></select></label></div>
        <label>Job link<input name="url" type="url" required placeholder="https://www.linkedin.com/jobs/view/…"></label><label>Company logo link <span class="meta">(optional)</span><input name="logo" type="url" placeholder="https://…/logo.png"></label>
        <button class="btn btn-primary" type="submit">Add job</button><p id="job-msg" class="notice" hidden role="status"></p></form></div>
      <div><h3 class="h3s">All jobs</h3><div class="list" id="job-rows"></div></div></div></div>
    <div class="panel" id="p-reqs" hidden><div class="card"><label style="max-width:300px;margin-bottom:14px">Show<select id="req-filter"><option value="open">Open</option><option value="done">Done</option><option value="all">All</option></select></label><div class="list" id="req-list"></div></div></div>
    <div class="panel" id="p-news" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Post an announcement</h3><form id="f-news" class="form"><label>Title<input name="title" required maxlength="200"></label><label>Message<textarea name="body" required maxlength="8000"></textarea></label><button class="btn btn-primary" type="submit">Post to all students</button><p id="news-msg" class="notice" hidden role="status"></p></form></div><div><h3 class="h3s">Posted</h3><div class="list" id="news-list"></div></div></div></div>
    <div class="panel" id="p-admins" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Give or remove admin access</h3><p class="meta" style="margin:-6px 0 14px">Admins can see every student's details and work.</p>
      <form id="f-role" class="form"><label>Their account email<input name="email" type="email" required></label><label>Make them<select name="role"><option value="mentor">Mentor (teaches courses)</option><option value="admin">Admin</option><option value="student">Student</option></select></label><button class="btn btn-primary" type="submit">Save</button><p id="role-msg" class="notice" hidden role="status"></p></form></div>
      <div><h3 class="h3s">Current admins</h3><div class="list" id="adm-list"></div></div></div></div>
    <div class="panel" id="p-pays" hidden><div class="card"><h3 class="h3s">Payments</h3>
      <p class="meta" style="margin:-6px 0 14px">Every paid handbook and PDF. Refunds are made in the Razorpay dashboard; they show here automatically once the webhook is set up, or mark one by hand.</p>
      <div class="dgrid" id="pay-sum"></div><div class="list" id="pay-list" style="margin-top:14px"></div><p id="pay-msg" class="notice" hidden role="status"></p></div></div>
    <div class="panel" id="p-teachers" hidden><div class="dgrid"><div class="card"><h3 class="h3s">Assign a mentor to a course</h3>
      <p class="meta" style="margin:-6px 0 14px">First make the person a mentor (Admins tab). Then assign them here. A mentor sees and manages only the courses assigned to them, at <a href="teach.html">teach.html</a>.</p>
      <form id="f-assign" class="form"><label>Mentor's account email<input name="email" type="email" required></label><label>Course<select name="course" data-courses required></select></label>
      <button class="btn btn-primary btn-sm" type="submit">Assign mentor</button><p id="assign-msg" class="notice" hidden role="status"></p></form></div>
      <div class="card"><h3 class="h3s">Current assignments</h3><div class="list" id="tch-list"></div>
      <h3 class="h3s" style="margin-top:18px">Mentors</h3><div class="list" id="tch-mentors"></div></div></div></div>
    <div class="panel" id="p-health" hidden><div class="card"><h3 class="h3s">Site check</h3>
      <p class="meta" style="margin:-6px 0 14px">Tests every page, handbook PDF, class file and form on skillnavora.in from your browser, and counts handbook visitors. While you are signed in as an admin, the visitor details form is skipped for you on every page, so your own visits are not counted. Visitors still fill it once.</p>
      <div class="acts" style="margin-bottom:14px"><button class="btn btn-primary btn-sm" type="button" id="hc-run">Run site check</button></div>
      <div id="hc-sum" class="dgrid"></div><div class="list" id="hc-list" style="margin-top:14px"></div>
      <script type="application/json" id="hc-urls">{{HEALTH_URLS}}</script></div></div>
  </div>
</div></section>"""
def _health_urls():
    import glob as _g, json as _js
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pages = ["index.html", "programs.html", "resources.html", "handbooks/index.html", "handbooks/pm/index.html", "data-science/index.html", "lms.html", "jobs.html", "blogs.html", "contact.html", "program/ai-data-engineering.html", "program/genai-launchpad.html", "program/ai-product-management.html"]
    pages += sorted(os.path.relpath(f, root) for f in _g.glob(root + "/data-science/lessons/*.html"))
    files = sorted(os.path.relpath(f, root) for pat in ("handbook/*.pdf", "handbooks/genai/*.pdf", "brochures/*.pdf", "classes/*.pdf", "data-science/pdf/**/*.pdf", "data-science/files/**/*.xlsx", "data-science/datasets/**/*.csv") for f in _g.glob(root + "/" + pat, recursive=True))
    return _js.dumps({"pages": pages, "files": files}).replace("</", "<\\/")
admin = admin.replace("{HEALTH_URLS}", _health_urls())
page("admin.html", "Admin · SkillNavora", "SkillNavora admin panel.", admin, "admin.html", '<script src="{r}assets/content.js"></script>' + SB + '<script src="{r}assets/admin.js"></script>', noindex=True, wa=False, app=True)

# ================================================================ ADMIN: EVERY PDF (review and share by hand)
def _admin_files():
    """admin-files.html: every PDF on the site, grouped by folder, with Open and Download. Visitors cannot open the
    PDFs (functions/_middleware.js); signed-in admins can. The list shows only to admins (sn_admin flag from auth.js)."""
    import glob as _g, os as _os
    skip = ("tools/", "node_modules/", "whatsapp-agent/", "research/", "supabase/", "functions/")
    files = sorted(_os.path.relpath(f, OUT) for f in _g.glob(OUT + "/**/*.pdf", recursive=True))
    files = [f for f in files if not f.startswith(skip) and not f.startswith(".")]
    groups = {}
    for f in files:
        groups.setdefault(_os.path.dirname(f) or "(site root)", []).append(f)
    def size(f):
        n = _os.path.getsize(_os.path.join(OUT, f))
        return f"{n/1048576:.1f} MB" if n >= 1048576 else f"{max(1, n//1024)} KB"
    nice = lambda f: _os.path.splitext(_os.path.basename(f))[0].replace("_", " ").replace("-", " ")
    rows = "".join(
        f'<details class="af-g" open><summary><b>{E(d)}</b> <span class="meta">{len(fs)} PDF{"s" if len(fs) != 1 else ""}</span></summary><ol class="af-l">'
        + "".join(f'<li data-s="{E((f + " " + nice(f)).lower())}"><span class="af-t">{E(nice(f))}<small>{E(f)} · {size(f)}</small></span>'
                  f'<a class="btn btn-line btn-sm" href="/{E(f)}" target="_blank" rel="noopener" data-nogate>Open</a>'
                  f'<a class="btn btn-line btn-sm" href="/{E(f)}" download data-nogate data-pdf-direct>Download</a></li>' for f in fs)
        + "</ol></details>" for d, fs in groups.items())
    body = f"""<style>.af-l{{list-style:none;margin:8px 0 0;padding:0}}.af-l li{{display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 0;border-top:1px solid var(--line)}}
.af-t{{flex:1;min-width:220px}}.af-t small{{display:block;color:var(--mu);word-break:break-all}}.af-g{{border:1px solid var(--line);border-radius:14px;padding:12px 14px;margin:10px 0;background:var(--surface)}}.af-g summary{{cursor:pointer}}</style>
<section style="padding:28px 0 60px"><div class="wrap">
<div class="kicker">Admin</div><h1 style="margin:4px 0 6px">Every PDF on the site</h1>
<div id="af-no" class="notice info">This page is for SkillNavora admins. <a href="login.html?role=admin&amp;next=admin-files.html">Sign in as admin</a> to see the list and open the PDFs.</div>
<div id="af-yes" hidden>
<p class="meta" style="max-width:75ch">Visitors cannot open these PDFs; they send a request instead (Admin panel &rsaquo; Applications, messages starting "[PDF request]"). Signed in as admin, you can open or download any of them here and share the file with the person by email or WhatsApp. {len(files)} PDFs in {len(groups)} folders.</p>
<p style="display:flex;gap:8px;flex-wrap:wrap"><input id="af-q" type="search" placeholder="Search PDFs by name or folder" style="flex:1;min-width:220px;padding:10px 12px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:inherit;font:inherit"><a class="btn btn-primary btn-sm" href="admin.html">Back to the admin panel</a></p>
{rows}</div></div></section>
<script>
(function(){{var tries=0;function isA(){{var a=null;try{{a=JSON.parse(localStorage.getItem("sn_admin")||"null")}}catch(e){{}}return !!a&&Date.now()-a.t<30*864e5}}
function show(){{if(!isA()){{if(++tries<20)setTimeout(show,500);return}}document.getElementById("af-no").hidden=true;document.getElementById("af-yes").hidden=false}}show();
var q=document.getElementById("af-q");q.addEventListener("input",function(){{var v=q.value.trim().toLowerCase();document.querySelectorAll(".af-l li").forEach(function(li){{li.hidden=!!v&&li.dataset.s.indexOf(v)<0}});
document.querySelectorAll(".af-g").forEach(function(g){{g.hidden=!g.querySelector("li:not([hidden])")}})}});}})();
</script>"""
    page("admin-files.html", "Admin: every PDF · SkillNavora", "Admin list of every PDF on the site.", body, "admin.html", SB, noindex=True, wa=False)
_admin_files()

# ================================================================ APPLY + JOB BOARD
EXP = [("0 – 1 year", "Student / Fresher"), ("1 – 3 years", "Early career"), ("3 – 5 years", "Mid level"), ("5 – 8 years", "Senior"), ("8 – 12 years", "Lead / Manager"), ("12+ years", "Leadership")]
ROLES = ["Student / Fresher", "Software engineer", "QA / Testing", "Data / Analytics", "Designer (UX/UI)", "Business analyst", "Product / Project manager", "Sales / Marketing", "Operations / Customer success", "Consulting", "Founder / Entrepreneur", "Other"]
apply = f"""<div class="apply-wrap"><div class="wrap">
  <div class="apply-head"><span class="tag">Application</span><h1>Apply for the next cohort</h1><p id="apply-sub"></p><div class="ticks" id="apply-ticks"></div></div>
  <div class="apply-card">
    <form id="f-apply" class="form" novalidate>
      <label>Program<select name="course"></select></label>
      <div class="row2"><label><span class="req">First name</span><input name="first" required maxlength="80" autocomplete="given-name" placeholder="e.g. Ankit"></label><label><span class="req">Last name</span><input name="last" required maxlength="80" autocomplete="family-name" placeholder="e.g. Sharma"></label></div>
      <div class="row2"><label><span class="req">Email address</span><input name="email" type="email" required maxlength="200" autocomplete="email" placeholder="you@gmail.com"></label>
        <label><span class="req">Contact number</span><span class="phone"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option><option value="+65">🇸🇬 +65</option></select><input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel-national" placeholder="98765 43210"></span></label></div>
      <label>LinkedIn profile URL<input name="linkedin" type="url" maxlength="300" placeholder="https://linkedin.com/in/yourprofile"></label>
      <fieldset><legend><span class="req">Your experience</span></legend><div class="exp">{''.join(f'<label><input type="radio" name="exp" value="{E(a)}"><span>{E(a)}<small>{E(b)}</small></span></label>' for a, b in EXP)}</div></fieldset>
      <label><span class="req">What best describes your most recent role?</span><select name="role" required><option value="">Select a role</option>{''.join(f'<option>{E(x)}</option>' for x in ROLES)}</select></label>
      <label>Why do you want to join this program?<textarea name="why" maxlength="2000" placeholder="Tell us about your goals and what you hope to achieve…"></textarea></label>
      <p id="apply-msg" class="notice" hidden role="status"></p>
      <button class="btn submit" type="submit">Submit application</button>
      <p class="meta center" style="margin:0">By applying you agree to our <a href="terms.html">terms</a> and <a href="privacy.html">privacy policy</a>. We'll never share your details.</p>
    </form>
    <div id="apply-done" class="done-box" hidden><div class="big">🎉</div><h2 class="sec-h" style="font-size:26px">Application received!</h2>
      <p class="meta">Thank you. A counsellor will call you soon to understand your goals and share the next steps, the schedule and how to claim a free seat.</p>
      <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin-top:18px"><a class="btn btn-primary" data-pay href="#" target="_blank" rel="noopener" hidden>Reserve your seat (pay now) →</a><a class="btn btn-line" data-wa2 href="#" target="_blank" rel="noopener">Message us on WhatsApp</a><a class="btn btn-line" href="quiz.html">Try a free quiz</a></div></div>
  </div>
</div></div>"""
page("apply.html", "Apply for the next cohort · SkillNavora", "Apply for SkillNavora's AI-First Product Management, AI-First Data Engineer or GenAI Launchpad cohort.", apply, "apply.html")

jobs = f"""<div class="hero"><div class="wrap jobs-head"><div class="kicker">Job board</div><h1>Open <span class="g">roles</span></h1>
  <p class="lead" style="margin-bottom:0">A curated feed of product, AI and data engineering openings from employer career pages and public job boards.</p>
  <div class="jobs-search">{SVG('<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>')}<input id="job-q" type="search" placeholder="Search by role, company or location…" aria-label="Search jobs"></div>
  <a class="alert-pill" id="job-alerts" href="#" target="_blank" rel="noopener">🔔 Get regular updates about new openings →</a>
</div></div>
<section style="padding-top:36px"><div class="wrap">
  <div class="center"><div class="seg2" id="job-tabs" role="group" aria-label="Category"></div></div>
  <div class="jobs-bar"><div><h2 id="job-count">Openings</h2><p class="meta" style="margin:4px 0 0">An open list of roles at companies hiring now. Clicking a job opens the original post.</p></div>
    <div class="filters2"><select id="job-exp" aria-label="Experience"></select><select id="job-loc" aria-label="Location"></select></div></div>
  <div class="jobs-grid" id="job-list"></div>
  <p class="empty" id="job-empty" hidden style="margin-top:18px">No matching openings here yet. Try another filter, or use the LinkedIn searches below.</p>
  <h2 class="sec-h" style="font-size:24px;margin-top:48px">More on LinkedIn</h2><p class="meta" style="margin:0 0 14px">Fresh openings from the last 7 days in India. Opens LinkedIn in a new tab.</p>
  <div class="li-links" id="li-searches"></div>
  <div class="portals card" id="portals-box">
    <div class="portals-h"><div><h2 class="sec-h" style="font-size:24px;margin:0">Search every job portal</h2><p class="meta" style="margin:6px 0 0">Type a role once and open live results on LinkedIn and other top job sites. Anyone can view these jobs; each site opens in a new tab.</p></div>
      <form id="portal-f" class="portal-f"><input id="portal-q" aria-label="Role to search" placeholder="e.g. Product Manager"><select id="portal-loc" aria-label="Location"><option>India</option><option>Bengaluru</option><option>Mumbai</option><option>Delhi NCR</option><option>Hyderabad</option><option>Pune</option><option>Chennai</option><option>Remote</option></select></form></div>
    <div class="portal-grid" id="portal-list"></div>
  </div>
  <div style="margin-top:28px">{restabs.portals_html()}</div>
</div></section>
{band("Want to prepare for these roles?", "Our career guidance helps with your resume, portfolio and interview preparation.", '<a class="btn btn-primary" href="programs.html">Explore programs →</a><a class="btn btn-ghost" data-counsel href="#counselling">Talk to a counsellor</a>')}"""
FREELANCE_JOBS_SEC = """<section id="freelance" style="padding-top:8px"><div class="wrap"><div class="kicker">Freelancing and part-time work</div><h2 class="sec-h">Earn while you learn: freelance and part-time options</h2>
<p class="meta" style="max-width:72ch">These are ways to earn alongside your studies or work. Income is never guaranteed. Every option depends on your skills, effort and the terms you agree in writing. Read the terms before you start.</p>
<div class="grid g3" style="margin-top:18px">
<div class="card"><h3 class="h3s">Channel partner (real estate)</h3><p class="meta">Introduce buyers or tenants to a developer or brokerage and earn a commission under a written agreement. Check the project's registration with the state RERA authority and any licence rules. Never pay a fee to become a partner.</p></div>
<div class="card"><h3 class="h3s">SaaS partner and referral programmes</h3><p class="meta">Many software companies in India and abroad pay referral or partner commissions, and some hire freelance implementation or support specialists. Ask for the programme terms in writing, including how commissions are calculated and paid.</p></div>
<div class="card"><h3 class="h3s">Freelance marketplaces</h3><p class="meta">Offer a skill as a service or bid on projects. Build a portfolio first. Platform fees apply; check each platform's current fee page before you price a project.</p>
<p class="acts" style="display:flex;flex-wrap:wrap;gap:8px"><a class="btn btn-line btn-sm" href="https://www.upwork.com" target="_blank" rel="noopener">Upwork</a><a class="btn btn-line btn-sm" href="https://www.fiverr.com" target="_blank" rel="noopener">Fiverr</a><a class="btn btn-line btn-sm" href="https://www.freelancer.com" target="_blank" rel="noopener">Freelancer.com</a></p></div>
<div class="card"><h3 class="h3s">Remote part-time and contract roles</h3><p class="meta">Remote boards list part-time and contract openings. Check whether the job is genuinely remote, the pay basis and the employer's details.</p>
<p class="acts" style="display:flex;flex-wrap:wrap;gap:8px"><a class="btn btn-line btn-sm" href="https://weworkremotely.com" target="_blank" rel="noopener">We Work Remotely</a><a class="btn btn-line btn-sm" href="https://www.linkedin.com/jobs/" target="_blank" rel="noopener">LinkedIn Jobs</a></p></div>
<div class="card"><h3 class="h3s">Before you accept any work</h3><ul class="meta" style="padding-left:18px"><li>Never pay to apply, to be trained for a job, or to be "verified".</li><li>Never share bank details, card numbers or one-time passwords.</li><li>Get the scope, price and payment terms in writing.</li><li>Keep invoices and records; ask a qualified tax adviser about GST and income tax for your situation.</li></ul></div>
</div></div></section>"""
page("jobs.html", "Job board · PM and AI jobs · SkillNavora", "Curated product manager, AI and data engineering jobs in India, with quick LinkedIn searches for the latest openings.", jobs + FREELANCE_JOBS_SEC, "jobs.html", '<script src="{r}assets/jobs.js"></script>')

# ================================================================ EVENTS, REVIEWS, BUSINESS
ev = uhero("Events", 'Live <span class="g">events</span> and workshops', "Free masterclasses, build-along workshops and demo days. Register to get the joining link.") + """
<section><div class="wrap"><h2 class="sec-h" style="font-size:28px">Upcoming</h2><div class="events" id="pub-events" style="margin-top:22px"></div>
<h2 class="sec-h" style="font-size:28px;margin-top:56px">Past events</h2><div class="events" id="pub-past" style="margin-top:22px"></div></div></section>""" + band("Never miss a session", "Learners get every live class, workshop and demo day in their LMS, with recordings.", '<a class="btn btn-primary" href="programs.html">Explore programs →</a><a class="btn btn-ghost" data-wa="Hi SkillNavora, please tell me about upcoming events." href="#">Get event updates</a>')
page("events.html", "Events · SkillNavora", "Free live events, workshops and masterclasses on AI, product management and data engineering.", ev, "events.html")

# ================================================================ MENTOR + CAREERS
CC_OPTS = '<option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option><option value="+65">🇸🇬 +65</option>'
def lead_form(kind, title, role_label, roles, exp_opts, msg_label, msg_ph, extra_label, extra_ph, button, done_h, done_p):
    return f"""<div class="apply-card" id="{kind}-form">
    <form class="form" data-lead="{kind}" novalidate>
      <h2 class="sec-h" style="font-size:24px;margin:0 0 4px">{title}</h2>
      <div class="row2"><label><span class="req">Full name</span><input name="name" required maxlength="80" autocomplete="name" placeholder="e.g. Priya Sharma"></label>
        <label><span class="req">Email address</span><input name="email" type="email" required maxlength="200" autocomplete="email" placeholder="you@gmail.com"></label></div>
      <div class="row2"><label><span class="req">Contact number</span><span class="phone"><select name="cc" aria-label="Country code">{CC_OPTS}</select><input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel-national" placeholder="98765 43210"></span></label>
        <label><span class="req">LinkedIn profile URL</span><input name="linkedin" type="url" required maxlength="300" placeholder="https://linkedin.com/in/yourprofile"></label></div>
      <div class="row2"><label><span class="req">{role_label}</span><select name="role" required><option value="">Select</option>{''.join(f'<option>{E(x)}</option>' for x in roles)}</select></label>
        <label><span class="req">Years of experience</span><select name="experience" required><option value="">Select</option>{''.join(f'<option>{E(x)}</option>' for x in exp_opts)}</select></label></div>
      <label>{extra_label}<input name="extra" maxlength="200" placeholder="{extra_ph}"></label>
      <label>{msg_label}<textarea name="message" maxlength="1500" placeholder="{msg_ph}"></textarea></label>
      <p class="notice" data-lead-msg hidden role="status"></p>
      <button class="btn submit" type="submit">{button}</button>
      <p class="meta center" style="margin:0">By submitting you agree to our <a href="privacy.html">privacy policy</a>. We'll never share your details.</p>
    </form>
    <div class="done-box" data-lead-done hidden><div class="big">🎉</div><h2 class="sec-h" style="font-size:26px">{done_h}</h2><p class="meta">{done_p}</p></div>
  </div>"""

EXP_YRS = ["0–1 years", "1–3 years", "3–5 years", "5–8 years", "8–12 years", "12+ years"]
M_WHY = '''<div class="grid g4">
  <div class="card"><h3>Shape careers</h3><p>Help career switchers, freshers and working professionals land their next role.</p></div>
  <div class="card"><h3>Flexible time</h3><p>Choose how you help and how many hours a month you can give, around your job.</p></div>
  <div class="card"><h3>Build your brand</h3><p>A mentor profile on SkillNavora and features across our sessions and social channels.</p></div>
  <div class="card"><h3>A network of leaders</h3><p>Meet product, engineering and AI leaders who mentor alongside you.</p></div></div>'''
M_WAYS = '''<div class="grid g3">
  <div class="card"><h3>1:1 mentorship</h3><p>Monthly calls with a small group of learners to review progress, portfolios and career plans.</p></div>
  <div class="card"><h3>Mock interviews</h3><p>Run product sense, metrics, strategy or system design mock interviews with feedback.</p></div>
  <div class="card"><h3>Guest sessions</h3><p>Lead a live masterclass or a free workshop on a topic you know well.</p></div>
  <div class="card"><h3>Assignment and case reviews</h3><p>Give written feedback on case studies, PRDs and assignments.</p></div>
  <div class="card"><h3>Capstone judging</h3><p>Join demo days and help judge the AI products learners build.</p></div>
  <div class="card"><h3>Curriculum input</h3><p>Help keep modules current with how teams really work today.</p></div></div>'''
M_FORM = lead_form("mentor", "Apply to be a mentor", "Your area of expertise", ["Product management", "AI product management", "Data engineering", "AI / machine learning", "Design / UX", "Data and analytics", "Growth and marketing", "Leadership and careers", "Other"], EXP_YRS[2:], "What would you like to mentor on?", "Topics, companies you've worked at, and how you'd like to help…", "Current role and company", "e.g. Senior PM at a fintech company", "Submit mentor application", "Thanks for applying!", "We'll review your profile and reach out within a few days to set up an intro call.")
mentor = uhero("Become a mentor", 'Mentor the next generation of <span class="g">AI-first builders</span>', "Share what you've learnt building products, and help learners grow into confident product managers, engineers and AI builders.") + f"""
{sec("Why mentor with us", "Give back, and grow while you do it", "", M_WHY)}
{sec("Ways to mentor", "Pick what suits you", "", M_WAYS, cls="tint")}
<section id="apply-mentor"><div class="wrap mgrid">
  <div><div class="kicker">Who we're looking for</div><h2 class="sec-h">You'd be a great fit if you</h2>
    <ul class="checks" style="margin:18px 0 28px"><li>Have 4+ years in product management, engineering, design, data or AI</li><li>Have shipped products people use, at a startup or a large company</li><li>Enjoy explaining ideas simply and giving honest, kind feedback</li><li>Can give at least a few hours a month</li></ul>
    <div class="kicker">How it works</div>
    <ol class="mflow"><li><b>Apply</b><span>Fill in the form. It takes about 3 minutes.</span></li><li><b>Intro call</b><span>A 20-minute chat with our founder about your experience and how you'd like to help.</span></li><li><b>Trial session</b><span>Run one session or review with learners.</span></li><li><b>Start mentoring</b><span>Get your profile, schedule and learner group.</span></li></ol>
  </div>
  {M_FORM}
</div></section>"""
page("mentor.html", "Become a mentor · SkillNavora", "Mentor learners at SkillNavora: 1:1 mentorship, mock interviews, guest sessions and capstone reviews.", mentor, "mentor.html")

C_LIFE = '''<div class="grid g4">
  <div class="card"><h3>Learners first</h3><p>Every decision starts with what helps a learner get better at their work.</p></div>
  <div class="card"><h3>Learn by doing</h3><p>We use the AI tools we teach, every day, and share what works.</p></div>
  <div class="card"><h3>Ownership</h3><p>Small team, real responsibility from week one.</p></div>
  <div class="card"><h3>Remote friendly</h3><p>Work with us online, with flexible hours for most roles.</p></div></div>'''
C_FORM = lead_form("career", "Apply to join SkillNavora", "Team you'd like to join", ["Teaching assistant", "Curriculum and content", "Admissions and counselling", "Marketing and growth", "Engineering", "Operations", "Internship", "Other"], EXP_YRS, "Why do you want to join us?", "Tell us about yourself and what you'd love to work on…", "Resume or portfolio link", "Google Drive, Notion or website link", "Submit application", "Application received!", "Thank you for your interest. We'll get back to you if there's a good fit.")
careers = uhero("Careers", 'Build the future of <span class="g">learning with us</span>', "We're a small team helping people learn AI-first skills by doing. If you love teaching, building or helping people grow, we'd like to hear from you.") + f"""
{sec("Life at SkillNavora", "How we work", "", C_LIFE)}
<section class="tint" id="apply-career"><div class="wrap mgrid">
  <div><div class="kicker">Open roles</div><h2 class="sec-h">Teams we hire for</h2>
    <div id="open-roles" class="roles"></div>
    <p class="meta" id="roles-empty">We don't have specific openings listed right now, but we're always happy to meet great people. Send a general application and tell us where you'd like to help.</p>
    <div class="chips" style="margin-top:14px"><span>Teaching assistants</span><span>Curriculum and content</span><span>Admissions and counselling</span><span>Marketing and growth</span><span>Engineering</span><span>Operations</span><span>Internships</span></div>
  </div>
  {C_FORM}
</div></section>"""
MF_DEPTS = [("1","Development and IT","10 professions: full-stack, WordPress, web, Shopify, mobile app, Webflow, front-end, e-commerce, React.js, Bubble.io","Available now: textbook (PDF)","handbook/Master-Freelancing-Development-and-IT.pdf"),
("2","AI and Automation","10 core professions: AI video, AI integration, chatbots, machine learning, AI developer, automation, n8n, vibe coding, cloud and AI consulting, plus emerging AI roles","Available now: textbook (PDF)","handbook/Master-Freelancing-AI-and-Automation.pdf"),
("3","Design and Creative","15 professions: logo, graphic, web, video, photo, Photoshop, UX, presentation, branding, 3D, UI, product, motion, animation and AI creative","Available now: textbook (PDF)","handbook/Master-Freelancing-Design-and-Creative.pdf"),
("4","Marketing","15 professions: social media, Google Ads and SEM, SEO, Meta Ads, email, automation and CRM, strategy, lead generation, performance, CRO, affiliate, influencer, growth, local SEO and analytics","Available now: textbook (PDF)","handbook/Master-Freelancing-Marketing.pdf"),
("5","Data Analytics and Data Science","15 professions: data analyst, data scientist, data engineer, Power BI, SQL developer, BI developer, analytics engineer, financial analyst, Python analyst, data quality and more","Available now: textbook (PDF)","handbook/Master-Freelancing-Data-Analytics.pdf"),
("6","Admin and Business Support","10 professions: virtual assistant, data entry, bookkeeper and QuickBooks, Excel expert, PowerPoint expert, cold caller and appointment setter, customer service, CRM administrator, e-commerce VA, project coordinator","Available now: textbook (PDF)","handbook/Master-Freelancing-Admin-Business-Support.pdf"),
("7","Writing and Content","15 professions: resume, copy, creative, ghostwriting, technical, scripts, grants, editing, proofreading, SEO, UX, newsletter, LinkedIn, case study and AI content editing","Available now: textbook (PDF)","handbook/Master-Freelancing-Writing-and-Content.pdf")]
# Master Freelancing: cards link to one page per department. Each department page lists every chapter
# (opening the PDF at that chapter's page in the in-site reader), the professions, and the numbered lessons
# with official "read more" links. Page numbers come from tools/mf_toc.json (python3 tools/mf_toc.py)
# and the lessons from tools/mf_lessons.json (written by the lesson guide build).
_TD = os.path.dirname(os.path.abspath(__file__))
MF_TOC = _json_mf = json.load(open(os.path.join(_TD, "mf_toc.json"), encoding="utf-8"))
MF_LES = json.load(open(os.path.join(_TD, "mf_lessons.json"), encoding="utf-8"))
MF_CH = json.load(open(os.path.join(_TD, "mf_chapters.json"), encoding="utf-8"))
MF_LG = "handbook/Master-Freelancing-Lesson-Guide.pdf"
MF_BIZ = "handbook/Master-Freelancing-Business-and-Agency.pdf"
_LGP = {x["id"]: x["page"] for x in MF_TOC.get(MF_LG, [])}
mf_slug = lambda t: re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")
mf_pdf = lambda h, pg, root="": f'{root}{h}#page={pg}'
_STOP = {"and", "the", "for", "including", "expert", "specialist", "developer", "developers", "designer", "designers", "of", "with", "focus"}
def _words(t): return {w for w in re.findall(r"[a-z0-9.]+", t.lower()) if w not in _STOP and len(w) > 1}
def mf_role_for(n, prof_title):
    best, score = None, 0
    for r in MF_LES.get(str(n), []):
        sc = len(_words(prof_title) & _words(r["name"]))
        if sc > score: best, score = r, sc
    return best
def mf_dept_page(n, t, d, h):
    toc = MF_TOC.get(h, []); R = "{R}"
    mods = [x for x in toc if not x["profession"]]; profs = [x for x in toc if x["profession"]]
    roles = MF_LES.get(str(n), [])
    lg = _LGP.get(f"dept{n}")
    acts = (f'<div class="acts" style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px"><a class="btn btn-primary" href="{mf_pdf(h, 1, R)}">Open the full textbook (PDF)</a>'
            + (f'<a class="btn btn-line" href="{mf_pdf(MF_LG, lg, R)}">Lessons for this department (PDF)</a>' if lg else "")
            + f'<a class="btn btn-ghost" href="{R}master-freelancing.html">All departments</a></div>')
    jump = ('<nav class="mf-jump" aria-label="On this page"><a href="#chapters">Chapters</a><a href="#professions">Professions</a>'
            + ('<a href="#lessons">Lessons</a>' if roles else "") + '</nav>')
    chp = lambda x: (R + MF_CH["chapters"].get(h, {}).get(x["id"], "")) if MF_CH["chapters"].get(h, {}).get(x["id"]) else mf_pdf(h, x["page"], R)
    ch = "".join(f'<li id="{E(x["id"])}"><a class="mf-ct" href="{chp(x)}">{E(x["title"])}</a> <span class="mf-pg"><a href="{mf_pdf(h, x["page"], R)}">in the full textbook, page {x["page"]}</a></span>'
                 + (f'<p class="meta">{E(x["lead"])}</p>' if x["lead"] else "") + '</li>' for x in toc)
    pc = ""
    for i, x in enumerate(profs, 1):
        r = mf_role_for(n, x["title"])
        rl = "".join(f'<li><a href="#{E(l["id"])}">Lesson {E(l["lid"])}: {E(l["title"])}</a></li>' for l in (r["lessons"] if r else []))
        pc += (f'<div class="card mf-prof" id="p-{E(x["id"])}"><div class="kicker">Profession {i}</div><h3 class="h3s"><a href="{chp(x)}">{E(x["title"])}</a></h3>'
               + (f'<p class="meta">{E(x["lead"])}</p>' if x["lead"] else "")
               + f'<p class="mf-links"><a href="{chp(x)}">Read this chapter (PDF)</a> · <a href="{mf_pdf(h, x["page"], R)}">in the full textbook, page {x["page"]}</a></p>'
               + (f'<p class="meta" style="margin:8px 0 4px"><b>Lessons on this role</b></p><ul class="mf-ll">{rl}</ul>' if rl else "") + '</div>')
    ls = ""
    for r in roles:
        items = ""
        for l in r["lessons"]:
            pg = _LGP.get(l["id"]); lpdf = MF_CH["lessons"].get(l["id"]); lhref = (R + lpdf) if lpdf else (mf_pdf(MF_LG, pg, R) if pg else "")
            learn = "".join(f'<li><b>{E(a)}.</b> {E(b)}</li>' for a, b in l["learn"])
            more = " · ".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(nm)} ↗</a>' for nm, u in l["tools"])
            items += (f'<div class="card mf-lesson" id="{E(l["id"])}"><div class="kicker">Lesson {E(l["lid"])}</div><h4 class="h3s">'
                      + (f'<a href="{lhref}">{E(l["title"])}</a>' if lhref else E(l["title"])) + '</h4>'
                      + f'<ul class="mf-learn">{learn}</ul>'
                      + (f'<p class="mf-links"><a href="{lhref}">Read this lesson with its practice task (PDF)</a>' + (f' · <a href="{mf_pdf(MF_LG, pg, R)}">in the full lesson guide, page {pg}</a>' if pg else "") + '</p>' if lhref else "")
                      + (f'<p class="meta mf-more"><b>Read more (official sites):</b> {more}</p>' if more else "") + '</div>')
        ls += f'<h3 class="mf-role">{r["num"]}. {E(r["name"])}</h3><div class="grid g2">{items}</div>'
    body = (uhero(f"Master Freelancing · Department {n}", E(t), E(f"{len(toc)} chapters in the textbook, {len(profs)} professions and {sum(len(r['lessons']) for r in roles)} numbered lessons. Click any chapter, profession or lesson to open it at the right page."))
            + f'<section style="padding-top:20px"><div class="wrap">{acts}{jump}'
            + f'<h2 class="sec-h" id="chapters" style="margin-top:28px">Chapters in the textbook</h2><ol class="mf-ch">{ch}</ol>'
            + f'<h2 class="sec-h" id="professions">Professions</h2><div class="grid g3">{pc}</div>'
            + (f'<h2 class="sec-h" id="lessons">Lessons, topic by topic</h2><p class="meta" style="max-width:74ch">Each lesson opens in the lesson guide at its page. Official links open in a new tab; check prices and plans there, as they change.</p>{ls}' if ls else "")
            + '<p class="meta" style="margin-top:28px;max-width:74ch">Textbooks are learning material, not legal, tax or financial advice, and they do not promise jobs or income.</p></div></section>')
    path = f"freelancing/{mf_slug(t)}.html"
    page(path, f"{t} · Master Freelancing · SkillNavora", f"Department {n} of Master Freelancing: {t}. Chapters, professions and lessons, each linked to the textbook page.", body, "master-freelancing.html")
    return path
def mf_card(kicker, t, desc, st, h, chips, primary, primary_label, extra=""):
    chip_html = f'<p class="mf-chips">{chips}</p>' if chips else ""
    return (f'<div class="card mf-card"><div class="kicker">{E(kicker)}</div><h3 class="h3s"><a href="{primary}">{E(t)}</a></h3><p class="meta">{E(desc)}</p>{chip_html}<p><b>{E(st)}</b></p>'
            f'<p class="acts" style="display:flex;flex-wrap:wrap;gap:8px;margin:0"><a class="btn btn-primary btn-sm" href="{primary}">{primary_label}</a>{extra}</p></div>')
MF_CARDS = ""
for n, t, d, st, h in MF_DEPTS:
    dp = mf_dept_page(n, t, d, h)
    profs = [x for x in MF_TOC.get(h, []) if x["profession"]]
    chips = "".join(f'<a href="{dp}#p-{E(x["id"])}">{E(re.sub(r" [(].*", "", x["title"]))}</a>' for x in profs)
    MF_CARDS += mf_card(f"Department {n}", t, f"{len(profs)} professions. Click a profession to see its chapter and lessons.", st, h, chips, dp, "Chapters and lessons",
                        f'<a class="btn btn-line btn-sm" href="{mf_pdf(h, 1)}">Open the textbook (PDF)</a>')
MF_CARDS += mf_card("Digital marketing", "Digital Marketing Guide", "Twelve modules from the marketing funnel to A/B testing: customers, the website, SEO, content, social, paid search and social ads, email, analytics, conversion and budgets. Each module has a practice task, check questions and official resources.", "Available now: guide (PDF)", "handbook/Master-Freelancing-Digital-Marketing-Guide.pdf", "", mf_pdf("handbook/Master-Freelancing-Digital-Marketing-Guide.pdf", 1), "Open the guide (PDF)")
_lgc = "".join(f'<a href="{mf_pdf(MF_LG, x["page"])}">{E(x["title"])}</a>' for x in MF_TOC.get(MF_LG, []) if re.match(r"(dept\d|ph-)", x["id"]))
MF_CARDS += mf_card("Lesson guide", "Master Freelancing Lesson Guide", "80 numbered lessons across all seven departments, each with tools, a practice task with an answer and check questions, plus the prompt and tool handbook.", "Available now: lesson guide (PDF)", MF_LG, _lgc, mf_pdf(MF_LG, 1), "Open the lesson guide (PDF)")
_bzc = "".join(f'<a href="{mf_pdf(MF_BIZ, x["page"])}">{E(x["title"])}</a>' for x in MF_TOC.get(MF_BIZ, []) if not x["id"].endswith("-start"))
MF_CARDS += mf_card("Companion book", "Freelance Business and Agency Development", "Marketplaces, proposals, pricing (with a tested calculator), contracts, payments, clients, agency growth, roadmaps, 100+ prompt starters, rubrics and glossary.", "Available now: textbook (PDF)", MF_BIZ, _bzc, mf_pdf(MF_BIZ, 1), "Open the textbook (PDF)")
MF_BODY = uhero("Upskill for free", "Master <span class=\"g\">Freelancing</span>", "Learn a skill, build a portfolio, find clients and earn. Department by department, from absolute zero to freelance-ready.") + f"""
<section style="padding-top:24px"><div class="wrap"><p class="meta" style="max-width:74ch">Master Freelancing is SkillNavora's freelance and digital skills academy. Each department teaches its professions from the basics, with worked examples, assignments and answer keys, portfolio projects and the freelancing side: packages, proposals, pricing and delivery.</p>
<p class="meta" style="max-width:74ch"><b>Status:</b> all seven departments are published as textbooks, plus a lesson-by-lesson guide with a prompt and tool handbook and a companion book on the freelance business: marketplaces, proposals, pricing, contracts, payments, agency growth, a prompt library of more than 100 starters, rubrics and a glossary. Official links, fees and prices in the textbooks were not checked live in the draft; confirm them on the official sites before relying on them. The textbooks are learning material, not legal, tax or financial advice, and do not promise jobs or income.</p>
<div class="grid g3" style="margin-top:18px">{MF_CARDS}</div></div></section>
<section style="padding-top:8px"><div class="wrap"><div class="kicker">How to start</div><h2 class="sec-h">Six steps from zero to your first client</h2>
<ol class="meta" style="max-width:74ch;line-height:1.7"><li>Pick one profession and learn its foundations.</li><li>Build three small samples, each with a short description of the problem it solves.</li><li>Create a simple portfolio page that shows the samples.</li><li>Set a clear starting price and a written scope for each service.</li><li>Pitch on marketplaces and LinkedIn with a specific offer, not a general profile.</li><li>Ask every client for a review or testimonial with their permission.</li></ol>
<p class="meta" style="max-width:74ch">Freelancing and part-time options are listed on the <a href="jobs.html#freelance">Job board</a>. Learning roadmaps are learning plans, not guaranteed jobs or incomes.</p></div></section>"""
page("master-freelancing.html", "Master Freelancing · SkillNavora", "Learn a skill, build a portfolio, find clients and earn: the SkillNavora Master Freelancing academy, department by department.", MF_BODY + _mm.section_html() + _cf.section_html() + _tp.section_html(), "master-freelancing.html")
page("claude-free-setups.html", "Free Claude and AI coding setups: Ollama, OpenRouter, OpenCode and more · SkillNavora", "Run coding agents with free or open-source models: Ollama on your laptop, OpenRouter in the cloud, OpenCode, Omni Route, Kilo Code and Anti-Gravity, with the limits and safety rules.", _cf.BODY, "master-freelancing.html")
page("trading-terminal-handbook.html", "Personal Trading & Analytics Terminal: handbook · SkillNavora", "Master Freelancing chapter on algorithmic trading systems: architecture, security, option Greeks, a 9/21 EMA strategy with a friction-adjusted backtest, guarded execution and regulatory checks. Not a proof that any strategy works.", _tp.body(), "master-freelancing.html")
import apis_lesson as _apis
page("apis-for-pms.html", "APIs for Product Managers: requests, methods, status codes and JSON · SkillNavora",
     "A plain-language lesson on APIs for product managers: what an API is, HTTP methods, status codes, endpoints, query parameters and JSON, with a worked order example and practice.",
     uhero("Foundations · Technical", 'APIs for <span class="g">Product Managers</span>', "How requests, methods, status codes, endpoints and JSON fit together, using an order as the running example. No coding needed.") + _apis.body(), "programme-pm.html")
import aihandbook_page as _amc
import ai_lessons_page as _alp
import ai_practice_page as _app
page("ai-master-course.html", "AI Master Course: beginner to AI builder and AI PM · SkillNavora",
     "A six-week AI master course: Python and APIs, RAG, agents and MCP, evaluation and LLMOps, a deployed capstone, then AI product management and interviews. Free handbook PDF.",
     _amc.body() + _agp.tech101_card() + _alp.hub_section(), "ai-master-course.html")
for _l in _alp.L.LESSONS:
    _t = _l["title"]
    page(_alp.path(_l), f"{_t} · AI Master Course · SkillNavora", _l["lead"][:155], _alp.lesson_body(_l), "ai-master-course.html")
_pt, _pd = _app.page_meta()
page("ai-master-course-practice.html", _pt, _pd, _app.body(), "ai-master-course.html")
import ml_guide_page as _mlg
for _p, _t, _d, _b in _mlg.pages():
    page(_p, _t, _d, _b, "learning-platform.html")
import ai_jobs_2027 as _aj
page("ai-jobs-2027.html", "AI Jobs 2027: your roadmap · SkillNavora",
     "A free roadmap to AI jobs in 2027: choose one of seven AI roles, follow a 7-week sprint to the end of 2026 with a saved checklist, then a quarter-by-quarter plan for 2027, all linked to free SkillNavora lessons.",
     _aj.body(), "ai-jobs-2027.html")
import vaitis_page as _vx
page("vaitis.html", "Vaitis: B100x with AI, the free AI library · SkillNavora",
     "Vaitis by SkillNavora: a free AI library with 25 step-by-step guides (prompts, commands and links) and 763 AI tools in 26 categories with pricing. Sign up free to open it.",
     '<link rel="stylesheet" href="{r}assets/vaitis.css">'.replace("{r}", "") + _vx.body(), "vaitis.html", scripts='<script src="{r}assets/vaitis.js"></script>')
page("ai-models-guide.html", "AI Models and Platforms: the complete guide · SkillNavora", "The complete guide to AI models and platforms: LLM basics, tokens and context, the Grok family (including Grok Bot, image generation and coding), ChatGPT, Claude, Gemini, Lovable and app builders, and how to choose.", _gs.body("AI-Models-and-Agents-Guide/ai-models-guide.md", "Model names, features, limits and prices change often. Check each one on the official page before you rely on it.", title="AI Models and Platforms"), "ai-academy.html")
page("ai-agents-guide.html", "How AI Agents Work: single agents, multi-agent systems, context and evals · SkillNavora", "How AI agents work step by step, how people build them at three levels, how multi-agent systems are organised, and how context engineering and evals keep them reliable.", _gs.body("AI-Models-and-Agents-Guide/ai-agents-guide.md", "Agent products change quickly. The patterns in this guide are stable; check product features on their official pages.", title="How AI Agents Work"), "ai-academy.html")
page("make-money-course.html", "Make Money with AI: from zero to your first paying client · SkillNavora", "A part-time guide to finding, pitching and closing a first AI service client: offer selection, a credibility stack, signal-based outreach, discovery calls, a capstone and a glossary.", _mm.body(), "learning-platform.html")
page("careers.html", "Careers · SkillNavora", "Join SkillNavora: roles in teaching, curriculum, admissions, marketing, engineering and operations.", careers, "careers.html")


# ================================================================ BLOGS
import json as _json
POSTS = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "blogposts.json")))
os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)
def _post_card(p):
    return f"""<a class="card post" href="blog/{p['slug']}.html"><span class="ftag">{E(p.get('tag', 'Product management'))}</span><h3>{E(p['title'])}</h3><p>{E(p['desc'])}</p><div class="fmeta"><span>SkillNavora team</span><span>{p['mins']} min read</span></div><span class="go">Read article →</span></a>"""
_sections = {}
for _p in POSTS:
    _sections.setdefault(_p.get('section', 'Product management guides'), []).append(_p)
_pcards = "".join(f'<div style="margin-top:{0 if _i == 0 else 40}px"><div class="kicker">{E(name)}</div><div class="grid g3" style="margin-top:14px">{"".join(_post_card(p) for p in items)}</div></div>' for _i, (name, items) in enumerate(_sections.items()))
blogs = uhero("Blogs", 'Insights for <span class="g">AI-first careers</span>', "Practical guides on product management, AI tools and getting hired, by the SkillNavora team.") + f"""
<section style="padding-top:36px"><div class="wrap">{_pcards}</div></section>""" + band("Want to go deeper?", "Get the free 670-page PM Master Handbook, or join a live program.", '<a class="btn btn-primary" href="resources.html">Free resources →</a><a class="btn btn-ghost" href="programs.html">Explore programs</a>')
page("blogs.html", "Blogs · SkillNavora", "Guides on product management, AI tools and PM interviews from SkillNavora.", blogs, "blogs.html")
for i, p in enumerate(POSTS):
    nxt = POSTS[(i + 1) % len(POSTS)]
    body = f"""<div class="hero"><div class="wrap" style="max-width:820px">
  <a class="pill" href="../blogs.html"><i></i><b>Blogs</b></a><h1 style="font-size:clamp(32px,4.6vw,48px);max-width:22ch">{E(p['title'])}</h1>
  <p class="lead">By the SkillNavora team · {p['mins']} min read</p></div></div>
<section style="padding-top:44px"><div class="wrap"><article class="article prose" style="max-width:760px;margin:0 auto">{p['body']}
<div class="card" style="margin-top:40px;padding:24px"><div class="kicker">Next article</div><h3 style="margin:6px 0 10px"><a href="{nxt['slug']}.html" style="color:inherit">{E(nxt['title'])} →</a></h3><a class="btn btn-primary btn-sm" href="../programs.html">Explore programs</a></div>
</article></div></section>"""
    page(f"blog/{p['slug']}.html", f"{p['title']} · SkillNavora", p['desc'], body, f"blog/{p['slug']}.html")


# ================================================================ REFER & EARN / HIRE FROM US
def simple_form(kind, title, fields, button, done_h, done_p, label=""):
    return f"""<div class="apply-card" id="{kind}-form">
    <form class="form" data-lead="{kind}"{f' data-kind-label="{label}"' if label else ''} novalidate>
      <h2 class="sec-h" style="font-size:24px;margin:0 0 4px">{title}</h2>
      {fields}
      <p class="notice" data-lead-msg hidden role="status"></p>
      <button class="btn submit" type="submit">{button}</button>
      <p class="meta center" style="margin:0">By submitting you agree to our <a href="privacy.html">privacy policy</a>.</p>
    </form>
    <div class="done-box" data-lead-done hidden><div class="big">🎉</div><h2 class="sec-h" style="font-size:26px">{done_h}</h2><p class="meta">{done_p}</p></div>
  </div>"""
_you = f"""<div class="row2"><label><span class="req">Your name</span><input name="name" required maxlength="80" autocomplete="name"></label>
        <label><span class="req">Your email</span><input name="email" type="email" required maxlength="200" autocomplete="email"></label></div>
      <label><span class="req">Your phone / WhatsApp</span><span class="phone"><select name="cc" aria-label="Country code">{CC_OPTS}</select><input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel-national"></span></label>"""
REF_FORM = simple_form("referral", "Refer someone", _you + """
      <label><span class="req">What are you referring?</span><select name="role" required><option value="">Select</option><option>A learner for a SkillNavora program</option><option>A candidate for a job opening</option><option>A company that's hiring</option></select></label>
      <label><span class="req">Their name, phone and email</span><input name="extra" required maxlength="200" placeholder="e.g. Rahul Mehta, +91 98765 43210, rahul@gmail.com"></label>
      <label>Their LinkedIn (optional)<input name="linkedin" type="url" maxlength="300" placeholder="https://linkedin.com/in/..."></label>
      <label>Anything we should know?<textarea name="message" maxlength="1500" placeholder="Which program or role, and why they'd be a great fit"></textarea></label>
      <label class="chk"><input type="checkbox" name="consent" required> The person I'm referring knows and is happy for SkillNavora to contact them</label>""",
  "Submit referral", "Thank you for the referral!", "We'll reach out to them and keep you posted on your reward.")
HIRE_FORM = simple_form("hire", "Is your company hiring? Get in touch", """<div class="row2"><label><span class="req">Name</span><input name="name" required maxlength="80" autocomplete="name"></label>
        <label><span class="req">Work email</span><input name="email" type="email" required maxlength="200" autocomplete="email"></label></div>
      <div class="row2"><label><span class="req">Phone number</span><span class="phone"><select name="cc" aria-label="Country code">""" + CC_OPTS + """</select><input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel-national"></span></label>
        <label><span class="req">Name of your organisation</span><input name="extra" required maxlength="200" autocomplete="organization"></label></div>
      <div class="row2"><label><span class="req">Roles you're hiring for</span><select name="role" required><option value="">Select</option><option>Product manager / APM</option><option>Data engineer / analyst</option><option>AI / GenAI roles</option><option>Interns</option><option>Other</option></select></label>
        <label><span class="req">Number of openings</span><select name="experience" required><option value="">Select</option><option>1</option><option>2–5</option><option>6–10</option><option>10+</option></select></label></div>
      <label>Job description link (optional)<input name="linkedin" type="url" maxlength="300" placeholder="https://..."></label>
      <label>Anything else?<textarea name="message" maxlength="1500" placeholder="Location, experience level, timeline"></textarea></label>""",
  "Get in touch", "Thanks! We'll be in touch.", "Our team will share matching profiles within a few working days.")
REF_STEPS = [("Share a referral", "Tell us about a friend who wants to upskill, a candidate for a role, or a company that's hiring."),
             ("We take it from there", "Our team reaches out, counsels them and keeps you updated."),
             ("Get rewarded", "When your referral enrols or gets hired, you receive your reward by UPI or bank transfer.")]
refer = uhero("Refer & earn", 'Refer and <span class="g">earn rewards</span>', "Know someone who wants to grow their career, or a company that's hiring? Refer them to SkillNavora and earn a reward when it works out.") + f"""
<section><div class="wrap"><div class="grid g3">{''.join(f'<div class="card step2"><span class="num2">{i+1}</span><h3>{E(t)}</h3><p>{E(d)}</p></div>' for i, (t, d) in enumerate(REF_STEPS))}</div></div></section>
<section class="tint"><div class="wrap">
  <div class="kicker">Ways to earn</div><h2 class="sec-h">Two ways to refer</h2>
  <div class="grid g2" style="margin-top:22px">
    <div class="card earn"><span class="ftag">Refer a learner</span><h3>Friends who want to upskill</h3><p>Refer someone to AI-First Product Management, AI-First Data Engineer or GenAI Launchpad.</p><b class="amt" data-reward="learner"></b></div>
    <div class="card earn"><span class="ftag">Refer a candidate</span><h3>People for open roles</h3><p>Refer a candidate for a role at one of our hiring partners. If they're hired, you earn a reward.</p><b class="amt" data-reward="hire"></b></div>
  </div></div></section>
<section id="refer-now"><div class="wrap mgrid">
  <div><div class="kicker">Refer now</div><h2 class="sec-h">It takes a minute</h2><ul class="checks" style="margin-top:16px"><li>No limit on how many people you refer</li><li>We only contact people who agree to it</li><li>Track your referral on WhatsApp or email</li></ul>
    <p class="meta" id="ref-terms" style="margin-top:18px"></p></div>
  {REF_FORM}
</div></section>"""
page("refer.html", "Refer & earn · SkillNavora", "Refer learners or candidates to SkillNavora and earn a reward.", refer, "refer.html")

hire = uhero("Hire from SkillNavora", 'Hire <span class="g">skilled</span> talent', "Product managers, data engineers and AI professionals trained on real projects. Tell us what you need and we'll share matching profiles.") + f"""
<section><div class="wrap"><div class="grid g3">
  <div class="card"><h3>Pre-screened profiles</h3><p>Learners with portfolios, capstone projects and mock-interview feedback.</p></div>
  <div class="card"><h3>No hiring fee</h3><p>We help our learners find great roles. There's no fee for companies to hire them.</p></div>
  <div class="card"><h3>Fast shortlists</h3><p>Share a role and get a shortlist of matching profiles within a few working days.</p></div></div></div></section>
<section class="tint" id="hire-now"><div class="wrap mgrid">
  <div><div class="kicker">For companies</div><h2 class="sec-h">Is your company hiring?</h2><p class="sub">Let us know and we'll send across the best profiles for your roles: product, data engineering and AI.</p>
    <ul class="checks"><li>Product managers and APMs</li><li>Data engineers and analysts</li><li>GenAI and automation roles</li><li>Interns and freshers</li></ul></div>
  {HIRE_FORM}
</div></section>"""
page("hire.html", "Hire from SkillNavora", "Hire skilled product, data engineering and AI talent from SkillNavora. No hiring fee.", hire, "hire.html")

rv = uhero("Testimonials and reviews", 'Careers that changed, <span class="g">in their own words.</span>', "Real stories from SkillNavora learners.") + """
<section><div class="wrap"><div class="reviews" id="reviews-wall"></div></div></section>
<section class="tint" id="share"><div class="wrap mgrid">
  <div><div class="kicker">Are you a SkillNavora learner?</div><h2 class="sec-h">Share your story</h2>
    <p class="sub">Tell us how the program helped you. With your permission, we'll feature your review here with your name, photo and role change.</p>
    <ul class="checks"><li>Your review is checked by our team before it appears</li><li>We only publish what you agree to</li><li>Add your LinkedIn so others can see your journey</li></ul></div>
  <div class="apply-card" id="review-form">
    <form class="form" data-lead="contact" data-kind-label="Learner review" novalidate>
      <h2 class="sec-h" style="font-size:24px;margin:0 0 4px">Write a review</h2>
      <div class="row2"><label><span class="req">Full name</span><input name="name" required maxlength="80" autocomplete="name"></label>
        <label><span class="req">Email address</span><input name="email" type="email" required maxlength="200" autocomplete="email"></label></div>
      <div class="row2"><label><span class="req">Contact number</span><span class="phone"><select name="cc" aria-label="Country code">""" + CC_OPTS + """</select><input name="phone" required inputmode="tel" maxlength="15" autocomplete="tel-national"></span></label>
        <label><span class="req">LinkedIn profile URL</span><input name="linkedin" type="url" required maxlength="300" placeholder="https://linkedin.com/in/yourprofile"></label></div>
      <div class="row2"><label><span class="req">Program</span><select name="role" required><option value="">Select</option><option>AI-First Product Management</option><option>AI-First Data Engineer</option><option>GenAI Launchpad</option></select></label>
        <label><span class="req">Role change</span><select name="experience" required><option value="">Select</option><option>Got a new role</option><option>Got promoted</option><option>Switched career</option><option>Still learning</option></select></label></div>
      <label>Before → after (role and company)<input name="extra" maxlength="200" placeholder="e.g. Business Analyst, Infosys → APM, Razorpay"></label>
      <label><span class="req">Your review</span><textarea name="message" required maxlength="1500" placeholder="What did you learn? What changed for you?"></textarea></label>
      <label class="chk"><input type="checkbox" name="consent" required> I agree to SkillNavora publishing this review with my name, photo and LinkedIn</label>
      <p class="notice" data-lead-msg hidden role="status"></p>
      <button class="btn submit" type="submit">Submit review</button>
    </form>
    <div class="done-box" data-lead-done hidden><div class="big">🙏</div><h2 class="sec-h" style="font-size:26px">Thank you!</h2><p class="meta">We'll review it and let you know before it goes live.</p></div>
  </div>
</div></section>""" + band("Start your own story", "Join a program, build a portfolio and get career support.", '<a class="btn btn-primary" href="programs.html">Explore programs →</a>')
page("reviews.html", "Reviews · SkillNavora", "Reviews and stories from SkillNavora learners.", rv, "reviews.html")

biz = uhero("For business", 'AI upskilling for <span class="g">your team</span>', "Practical, hands-on training that helps product, engineering and business teams use AI tools safely and productively.") + f"""
{sec("Training tracks", "Built around your team's work", "Every engagement is tailored to your tools, data policies and goals.", '''<div class="grid g3">
  <div class="card"><h3>GenAI for every team</h3><p>Prompting, AI assistants for daily work, automation and responsible AI use.</p></div>
  <div class="card"><h3>AI for product teams</h3><p>Discovery, PRDs, prototyping and shipping AI features with the right metrics and guardrails.</p></div>
  <div class="card"><h3>AI for engineering teams</h3><p>Coding agents, building with LLM APIs, RAG, agents and evaluation.</p></div>
</div>''')}
{sec("Formats", "Choose what fits", "", '''<div class="grid g3">
  <div class="card"><h3>Workshops</h3><p>Half-day or full-day hands-on sessions, online or on site.</p></div>
  <div class="card"><h3>Team cohorts</h3><p>Multi-week programs with assignments and a capstone on your own use case.</p></div>
  <div class="card"><h3>College programs</h3><p>Career-focused sessions for students in product, engineering and AI.</p></div>
</div>''', cls="tint")}
<section><div class="wrap cgrid">
  <div><div class="kicker">Talk to us</div><h2 class="sec-h">Plan training for your team</h2><p class="sub">Tell us about your team and goals, and we'll suggest a plan and pricing.</p><ul class="clist" id="clist"></ul></div>
  <form id="form" class="card form">
    <h3 style="font-size:20px">Enquire about team training</h3>
    <div class="row2"><label>Name<input name="name" required autocomplete="name"></label><label>Work email<input name="email" type="email" required autocomplete="email"></label></div>
    <div class="row2"><label>Company or college<input name="company" required autocomplete="organization"></label><label><span class="req">Phone / WhatsApp</span><input name="phone" required inputmode="tel" maxlength="20" autocomplete="tel" placeholder="+91 98765 43210"></label></div>
    <label>Interested in<select name="interest"><option>GenAI for every team</option><option>AI for product teams</option><option>AI for engineering teams</option><option>College program</option><option>Not sure yet</option></select></label>
    <label>Team size and goals<textarea name="message" required placeholder="e.g. 25 product managers, want to prototype with AI and write better PRDs"></textarea></label>
    <input type="checkbox" name="botcheck" hidden>
    <button class="btn btn-primary" type="submit">Send enquiry</button>
    <p class="meta" id="msg" aria-live="polite" style="margin:0"></p>
  </form>
</div></section>"""
page("business.html", "For business · SkillNavora", "AI upskilling workshops and team cohorts for product, engineering and business teams, and college programs.", biz, "business.html")

# ================================================================ POLICIES + 404
def policy(path, title, h, body):
    page(path, f"{title} · SkillNavora", f"SkillNavora {title.lower()}.", uhero("Policies", h, "Last updated: 23 October 2026") + f'<section><div class="wrap prose">{body}</div></section>', path)

policy("privacy.html", "Privacy policy", "Privacy policy", """
<h2>What we collect</h2><p>Information you give us: your name, email, phone and messages when you contact us, and your profile, course progress, submissions, quiz scores and event registrations when you use the LMS.</p>
<h2>How we use it</h2><p>To run your programs and LMS account, reply to you, review your work, send updates about your courses, and improve our programs. We don't sell or rent your information.</p>
<h2>Services we use</h2><ul><li>Cloudflare Pages hosts the website and may log basic technical data such as IP addresses for security.</li><li>Supabase stores LMS accounts and data. Passwords are handled by Supabase and never visible to us.</li><li>Google sign-in (if you use it), Web3Forms for contact-form messages, a scheduling tool for counselling calls, Google Fonts, and WhatsApp (Meta) when you message us. Each follows its own privacy policy.</li></ul>
<p>This site doesn't use advertising or tracking cookies. Your browser stores your login session and preferences such as light or dark mode.</p>
<h2>How long we keep it</h2><p>We keep your information while your account is active and for as long as we need it for the purposes above, or longer only where the law requires it (for example, payment records). After that we delete it or remove anything that identifies you.</p>
<h2>Your rights</h2><p>You can ask us for a summary of the personal data we hold about you and how we use it, ask us to correct, update or delete it, withdraw your consent to course updates and marketing messages at any time, and nominate someone to exercise these rights for you if you are unable to. You can update your profile in the LMS, and ask us to export or delete your account and data.</p>
<h2>Questions or complaints</h2><p>Email <a data-email href="contact.html">us</a> with the subject "Privacy request" and tell us what you would like us to do. We reply to every request and tell you what we have done.</p>""")
policy("terms.html", "Terms and conditions", "Terms and conditions", """
<h2>Using this website</h2><p>By using skillnavora.in and the SkillNavora LMS you agree to these terms. Please use the site lawfully and don't try to access accounts or data that aren't yours.</p>
<h2>Accounts</h2><p>Keep your login details private. You're responsible for activity on your account. We may suspend accounts that misuse the platform.</p>
<h2>Programs</h2><p>Program content, schedules and fees are described on each program page and confirmed in writing before you pay. We may update curricula to keep them current.</p>
<h2>Course material</h2><p>Recordings, slides and other materials are for your personal learning. Please don't share, sell or republish them.</p>
<h2>Your work</h2><p>You keep ownership of the projects you submit. You give us permission to review them and, only with your consent, to showcase them.</p>
<h2>Career support</h2><p>We help you prepare for jobs, but we can't guarantee interviews, offers or salaries.</p>
<h2>Contact</h2><p>Questions about these terms? <a href="contact.html">Contact us</a>.</p>""")
policy("refund.html", "Cancellation and refund policy", "Cancellation and refund policy", """
<p>Cancellation and refund terms for each program, including any deadlines and how refunds are paid, are shared in writing before you pay and apply to your enrolment.</p>
<h2>How to request a cancellation or refund</h2><p>Email us from the address you registered with, including your name, program and cohort, and the reason for your request. We reply within 3 working days.</p>
<h2>Free resources</h2><p>Quizzes, challenges, practice and resources are free and need no payment.</p>
<h2>Questions</h2><p><a href="contact.html">Contact us</a> before you enrol if you'd like to understand the terms for your program.</p>""")
# email links on policy pages
for p in ("privacy.html",):
    s = open(f"{OUT}/{p}").read().replace("</body>", '<script>document.querySelectorAll("[data-email]").forEach(a=>{if(SITE.email){a.href="mailto:"+SITE.email;a.textContent=SITE.email}})</script></body>')
    open(f"{OUT}/{p}", "w").write(s)

nf = uhero("Page not found", "This page took a wrong turn", "It may have moved. Try one of these instead.") + '<section><div class="wrap" style="display:flex;gap:12px;flex-wrap:wrap"><a class="btn btn-primary" href="/">Home</a><a class="btn btn-line" href="/programs.html">Programs</a><a class="btn btn-line" href="/quiz.html">Quiz zone</a><a class="btn btn-line" href="/lms.html">LMS</a></div></section>'
page("404.html", "Page not found · SkillNavora", "Page not found.", nf)
s = open(f"{OUT}/404.html").read()
s = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)([^"]+)"', r'\1="/\2"', s)
open(f"{OUT}/404.html", "w").write(s)

# ================================================================ site search
SEARCH_BODY = f"""<section class="sn-search"><div class="wrap">
  <div class="kicker">Search</div><h1 class="sec-h" style="margin:6px 0 16px">Find a program, tool or page</h1>
  <div class="search">{SVG('<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/>')}<input id="sn-q" type="search" placeholder="Try: RAG, Claude Code, Make, interview, PRD" aria-label="Search SkillNavora"></div>
  <p class="meta" id="sn-count" aria-live="polite" style="margin:12px 0 6px"></p>
  <div class="sn-results" id="sn-results"></div>
</div></section>"""
page("search.html", "Search · SkillNavora", "Search programs, free courses, tools, interview questions and pages on SkillNavora.", SEARCH_BODY, None, '<script src="{r}assets/search.js"></script>', noindex=True)
with open(f"{OUT}/assets/search-index.json", "w") as f:
    json.dump(SEARCH_IDX, f, ensure_ascii=False, separators=(",", ":"))

# ================================================================ handbook and PDF access
ACCESS_BODY = """<section class="sn-search"><div class="wrap" style="max-width:640px">
  <div class="kicker">Handbooks and PDFs</div><h1 class="sec-h" style="margin:6px 0 14px">Get access to the handbooks and PDFs</h1>
  <p>The course content is open to everyone: the lessons, what each course teaches, and the topics you will learn. The handbook PDFs, workbooks, practice files and the Members library (interactive handbooks) need the owner's approval.</p>
  <ol style="margin:12px 0 18px 20px;line-height:1.7"><li>Sign in with your email.</li><li>Request access with your name, phone and reason.</li><li>You get the files by email, or access within 24 hours once approved.</li></ol>
  <p class="meta" id="acc-who" style="margin:0 0 12px"></p>
  <p><a class="btn btn-primary" id="acc-signin" href="login.html" hidden>Sign in to request access</a></p>
  <button class="btn btn-line" id="acc-check" type="button" hidden style="margin-bottom:14px">Check my access</button>
  <form id="acc-req" hidden style="display:grid;gap:10px;max-width:420px">
    <label>Full name<input name="name" maxlength="80" required></label>
    <label>Mobile number<span class="phone"><select name="cc" aria-label="Country code"><option value="+91">🇮🇳 +91</option><option value="+971">🇦🇪 +971</option><option value="+1">🇺🇸 +1</option><option value="+44">🇬🇧 +44</option><option value="+65">🇸🇬 +65</option><option value="+61">🇦🇺 +61</option></select><input name="phone" maxlength="15" inputmode="tel" autocomplete="tel-national" placeholder="98765 43210" required></span></label>
    <label>Why do you need the files?<input name="reason" maxlength="300" required></label>
    <button class="btn btn-primary" type="submit">Request access</button>
  </form>
  <p class="notice" id="acc-msg" aria-live="polite" style="margin-top:14px"></p>
</div></section>"""
# ================================================================ buy handbooks and PDFs (paywall)
BUY_BODY = """<style>
.buy-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:14px;margin-top:18px}
.buy-card{position:relative;display:flex;flex-direction:column;gap:8px;border:1px solid var(--line);border-radius:16px;padding:18px;background:var(--surface);box-shadow:var(--shadow);min-width:0}
.buy-card h3{margin:0;font-size:18px}
.buy-card p{margin:0;color:var(--mu);font-size:14.5px;line-height:1.55;flex:1}
.buy-card.is-for{border-color:var(--brand);box-shadow:0 0 0 2px color-mix(in srgb,var(--brand) 35%,transparent)}
.buy-tag{align-self:flex-start;font:700 11px var(--body);letter-spacing:.06em;text-transform:uppercase;color:var(--brand-ink);background:var(--brand-soft);padding:3px 9px;border-radius:99px}
.buy-price{display:flex;gap:8px;align-items:baseline;flex-wrap:wrap;font-variant-numeric:tabular-nums}
.buy-price b{font-size:24px}
.buy-price s{color:var(--mu)}
.buy-off{font:700 12px var(--body);color:#166534;background:#dcfce7;padding:2px 8px;border-radius:99px}
.buy-usd{font-size:13px;color:var(--mu)}
.buy-for{border:1px solid var(--line);border-radius:16px;padding:18px 20px;background:var(--brand-soft);margin:16px 0}
.buy-for h2{margin:0 0 6px;font-size:21px}
.buy-acts{display:flex;gap:10px;flex-wrap:wrap;margin-top:12px}
.buy-foot{margin-top:22px;display:flex;flex-direction:column;gap:10px;align-items:flex-start}
</style>
<section class="sn-search"><div class="wrap" style="max-width:1100px">
  <div class="kicker">Handbooks and PDFs</div><h1 class="sec-h" style="margin:6px 0 10px">Unlock the handbooks</h1>
  <p style="max-width:68ch">Pay once and keep access to the handbook, its PDFs and its interactive version. Buy a complete handbook, a single PDF part for ₹4,999, or the all-access pass for everything on SkillNavora.</p>
  <p class="meta" id="buy-who"></p>
  <div class="buy-for" id="buy-for" hidden></div>
  <p class="notice" id="buy-msg" hidden role="status" aria-live="polite"></p>
  <div class="buy-grid" id="buy-grid"></div>
  <div class="buy-foot"><button class="btn btn-line" id="buy-refresh" type="button">Already paid? Refresh my access</button>
  <p class="meta" style="margin:0">Secure payment by Razorpay: UPI, cards, net banking and wallets. Prices are in Indian rupees; dollar amounts are for reference. See the <a href="refund.html">cancellation and refund policy</a>. Questions? <a href="contact.html">Contact us</a>.</p></div>
</div></section>"""
page("buy.html", "Buy handbooks and PDFs · SkillNavora", "Buy SkillNavora handbooks, single PDF parts or the all-access pass. Secure payment by Razorpay.", BUY_BODY, None,
     SB + '<script type="module" src="{r}assets/buy.js"></script>', noindex=True)

import members_page as _mb
page("members.html", "Members library · SkillNavora", "Interactive handbooks and workshops for SkillNavora members.", _mb.body(), "members.html", noindex=True)
page("access.html", "Handbook and PDF access · SkillNavora", "Request access to the handbook PDFs, workbooks and practice files. Course content is open to everyone.", ACCESS_BODY, None, SB + '<script src="{r}assets/access.js"></script>', noindex=True)

# ================================================================ cleanup + SEO
for old in ["blog.html", "case-studies.html", "mentoring.html", "assets/dashboard.js"]:
    if os.path.exists(f"{OUT}/{old}"): os.remove(f"{OUT}/{old}")
pass  # blog/ is generated by the BLOGS section
open(f"{OUT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{u}</loc><lastmod>2026-10-23</lastmod></url>\n" for u in urls) + "</urlset>\n")
open(f"{OUT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n")
print("\n".join(urls))

import gate_inject
print("PM handbook pages with gate:", gate_inject.inject())
import studio_inject
print("Lesson and handbook pages with AI Studio:", studio_inject.inject())
# In-site reader page, and the post-processing that opens documents in the site and external links in a new tab
READER_BODY = """<section class="rd-top"><div class="wrap rd-bar">
  <a class="btn btn-line btn-sm" id="rd-back" href="resources.html">← Back</a>
  <div class="rd-title" id="rd-title">Loading…</div>
  <div class="rd-nav"><a class="btn btn-line btn-sm" id="rd-prev" href="#" hidden>← Previous</a><span class="meta" id="rd-pos"></span><a class="btn btn-line btn-sm" id="rd-next" href="#" hidden>Next →</a></div>
  <a class="btn btn-line btn-sm" id="rd-open" href="#" target="_blank" rel="noopener">Open in new tab ↗</a>
</div></section>
<section class="rd-body"><div class="wrap"><div id="rd-wrap" data-gate-lock="this document">
  <iframe id="rd-frame" title="Document" style="width:100%;height:80vh;min-height:480px;border:1px solid var(--line,#e2dcf3);border-radius:14px;background:#fff"></iframe>
</div><p class="meta" style="margin-top:10px">Use ← and → on the keyboard, or the buttons above, to move between documents in the same group.</p></div></section>"""
page("read.html", "Read · SkillNavora", "Read the handbook, guide or class document inside SkillNavora.", READER_BODY, None, '<script src="{r}assets/reader.js"></script>', noindex=True)
import newtab, reader
print("external links set to new tab in", newtab.run(), "static pages")
print("reader:", reader.run())
import cardlinks
print("card titles linked (pages, cards):", cardlinks.run())

import legacy_links
print("legacy links rewritten:", legacy_links.run(OUT))
print("artifact links moved into the members library:", _mb.run(OUT))

# Founder profile removed from every page for now (owner request), before the SEO pass reads the pages
import aiguides_page as _agp2
print("tech 101 links in PM module 9:", _agp2.link_module9(OUT))
import no_founder
print("founder profile removed:", no_founder.run(OUT))

# Final SEO pass over every page from every generator: sitemap, descriptions, share images, course data
import seo_post
print("SEO:", seo_post.run(OUT))
import search_index_post as _sip
print("search index:", _sip.run(OUT))
