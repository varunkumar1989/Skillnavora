"""Tech 101 for Product Managers: requirements, system design and AI agents, in plain words.
Covers every topic in the Tech 101 class notes (requirements, scale, APIs, networking, architecture, scaling,
load balancing, state, data modelling, caching, indexing, replicas, a ticketing design and the AI agent harness)."""
from md import P, UL, OL, CODE, TABLE, NOTE, STEPS, K

CHECKED = "November 2026"
MDN = "https://developer.mozilla.org/en-US/docs/Web/HTTP"

T1 = {
    "slug": "requirements",
    "title": "Product requirements: what the product does and how well it does it",
    "lead": "Functional and non-functional requirements, acceptance criteria in Given-When-Then form, user stories, edge cases, and where the PM's job ends and engineering's begins.",
    "minutes": 25,
    "plain": "A functional requirement is a promise about what the product lets people do: cancel a trip, issue a refund. A non-functional requirement is a promise about how well it does it: fast, reliable, secure, able to handle a crowd. A feature can do the right thing and still fail people if it is slow, flaky or falls over on a busy day.",
    "ideas": [
        ("Functional requirement", "A capability or behaviour the product must provide, visible (a button) or behind the scenes (sending a receipt)."),
        ("Non-functional requirement (NFR)", "A quality, constraint or operating condition: speed, capacity, reliability, durability, security, compatibility."),
        ("Acceptance criteria", "The test that proves a requirement is met, often written as Given-When-Then."),
        ("User story", "As a [persona], I want [capability] so that [benefit]."),
        ("Edge case", "An unusual but possible situation the requirement must handle, such as a sold-out item."),
        ("Constraint", "A limit on behaviour, such as a maximum upload size of 20 MB."),
    ],
    "flow": ["User need", "Functional requirement (what)", "Non-functional requirement (how well)", "Acceptance criteria (test)", "Edge cases", "Engineering designs the how"],
    "body": [
        ("Functional or non-functional?", TABLE(["Requirement", "Type", "Why"], [
            ["A rider can cancel a booked trip.", "Functional", "It describes an action the product must allow."],
            ["Search results appear within 200 milliseconds.", "Non-functional", "It sets a performance target."],
            ["A message remains saved after a service failure.", "Non-functional", "It specifies durability under failure."],
            ["A seller can issue a refund.", "Functional", "It describes a product capability."],
            ["Checkout supports 50,000 shoppers at once.", "Non-functional", "It specifies capacity."],
            ["Passwords are stored encrypted.", "Non-functional", "It sets a security standard."],
            ["The app works on Android 10 and later.", "Non-functional", "It sets compatibility."],
        ]) + P("For a photo app, functional requirements include signing up, uploading a photo, following another user, scrolling a feed and liking a post. A good requirement makes the workflow clear: what exactly happens after the user taps Upload?")),
        ("One feature, both kinds of requirement", P("Uploading a photo is a <b>functional</b> capability. How long the upload may take is a <b>performance</b> requirement. A 20 MB size limit is a <b>constraint</b> on the upload behaviour. Write all three; engineering needs all three to design it.") + CODE("""Feature: Photo upload
Functional:      A signed-in user can upload a JPG, PNG or HEIC photo with an optional caption.
Constraint:      Maximum file size 20 MB; larger files show "This photo is too large (max 20 MB)".
Performance:     95% of uploads under 5 MB finish within 3 seconds on a 4G connection.
Durability:      Once the user sees "Posted", the photo is never lost.
Edge cases:      Upload interrupted -> resume or retry without creating a duplicate post.""", "A complete requirement set for one feature")),
        ("Acceptance criteria: make behaviour testable", P("Given-When-Then turns a requirement into a test anyone can run:") + CODE("""Requirement: The system must display active menu items on the home screen,
             including each item's name, price and image.

Given a customer opens the app
When the home screen loads
Then the system shows every active menu item with its name, price and image
And items marked inactive are not shown

Edge case: sold-out items
Given an item is active but sold out
When the home screen loads
Then the item is shown greyed out with the label "Sold out" and cannot be added to the cart""", "Given-When-Then, including an edge case") + NOTE("Decide edge cases explicitly. \"Do sold-out items appear, and how?\" is a product decision. If you do not decide, an engineer will, and it may not be what customers need.", "tip")),
        ("User stories", P("A user story frames the need from the user's side. Pair it with acceptance criteria for each step.") + CODE("""As a coffee customer, I want to choose size, milk type and sugar level
so that my drink is made the way I like it.

Acceptance criteria
1. Given I am viewing a coffee, when I tap Customize, then I see size (S, M, L),
   milk (dairy, oat, almond, none) and sugar (0, 1, 2 spoons) with defaults selected.
2. Given I changed options, when the price changes (for example oat milk +Rs 30),
   then the new total shows before I add it.
3. Given I chose my options, when I tap Add to cart, then the cart shows this coffee
   with exactly those options and the correct price.""", "User story with step-by-step criteria")),
        ("Strong versus weak requirements", TABLE(["Weak", "Strong"], [
            ["The app should be fast.", "The feed's first screen loads within 1.5 seconds for 95% of users on 4G."],
            ["The system must be reliable.", "Checkout is available 99.9% of each month; a failed payment never creates an order."],
            ["Handle lots of users.", "Support 20,000 concurrent users at launch and 100,000 within six months."],
            ["Make it secure.", "Only admins can change pricing; other roles receive 403 Forbidden."],
        ])),
        ("Whose job is what", UL([
            "<b>PM:</b> user-facing behaviour, measurable expectations (speed, scale, durability, availability), edge cases and why they matter. PMs may write or review functional and non-functional requirements, user stories, API requirements or a functional requirements document.",
            "<b>Engineering:</b> the solution: architecture, databases, caching, infrastructure.",
            "Users never see \"durability\" on screen, but they feel it when a message disappears. Write NFRs for what users experience.",
        ]) + NOTE("Key insight: separate the capability from the quality it must have. Specify what the product must do, how well it must do it, and how the behaviour will be tested.", "info")),
    ],
    "mistakes": [
        ("Writing only functional requirements", "Add performance, capacity, durability, security and compatibility targets for each important feature."),
        ("Vague NFRs like \"fast\" or \"scalable\"", "Give a number, a percentile and a condition (95% under 2 s on 4G)."),
        ("Prescribing the solution (\"use Redis\")", "State the outcome; let engineering choose the technology."),
        ("Forgetting edge cases", "List empty, error, sold-out, offline, duplicate and permission cases."),
    ],
    "practice": [
        "Write three functional and three non-functional requirements for a food-ordering app's checkout.",
        "Turn \"users can reset their password\" into Given-When-Then criteria, including two edge cases.",
        "Rewrite four weak requirements from a real PRD into measurable ones.",
    ],
    "quiz": [
        ("Is \"search results appear within 200 ms\" functional or non-functional?", "Non-functional: it sets a performance target, not a capability."),
        ("What three parts make up Given-When-Then?", "The starting situation (Given), the action or event (When), and the expected result (Then)."),
        ("Who decides whether sold-out items appear on the menu?", "The PM, as a product decision, written as an edge case in the requirements."),
        ("Why should a PM not write \"use Redis\" in a PRD?", "That is an implementation choice. The PM states the outcome (for example, a profile loads in under 1 s); engineering chooses how."),
    ],
    "links": [
        ("SkillNavora PM Handbook, Module 9: Tech for PMs", "https://www.skillnavora.in/handbooks/pm/m09.html"),
        ("SkillNavora: APIs for Product Managers", "https://www.skillnavora.in/apis-for-pms.html"),
    ],
}

T2 = {
    "slug": "scale-workload-durability",
    "title": "Scale, workload, durability and trade-offs: what engineering needs from your PRD",
    "lead": "Forecast scale for the next six months, tell read-heavy from write-heavy work, decide what data must never be lost, and balance speed, durability and cost feature by feature.",
    "minutes": 20,
    "plain": "Engineers build very differently for 10 people and for 10 million. Your PRD should say how many people, doing what, how often, which data must survive anything, and which features must feel instant. Those answers drive cost.",
    "ideas": [
        ("Scale", "The expected size of the user base and usage, ideally forecast over the next six months."),
        ("Read", "Retrieving or viewing existing information (scrolling a feed)."),
        ("Write", "Creating or updating information (uploading a post, liking)."),
        ("Read-heavy / write-heavy", "Which operation dominates real usage, for the whole app or one feature."),
        ("Durability", "The guarantee that saved data survives failures."),
        ("Latency", "How long a user waits for a response."),
    ],
    "flow": ["Forecast users (6 months)", "Usage per feature", "Read vs write mix", "Must-not-lose data", "Latency targets", "Cost trade-off"],
    "body": [
        ("Estimate scale (the PM owns this)", UL([
            "Give engineering a number: daily active users, peak concurrent users, and actions per user per day, for launch and six months out.",
            "Use market research, competitor data, brand reach and past usage to estimate. State your assumptions.",
            "A family photo app for 5 to 10 people needs very different engineering from one used by millions.",
            "<b>B2B:</b> estimate how many employees a customer company may enrol, and usage per feature, not only for the whole product.",
        ]) + CODE("""Launch:     20,000 daily users, peak 2,000 at the same time
6 months:   150,000 daily users, peak 15,000 at the same time
Feed:       each user opens it 8 times a day  -> about 1.2 million feed loads a day at 6 months
Upload:     1 in 10 users posts once a day    -> about 15,000 uploads a day
Assumption: growth from two campus partnerships; revisit after month 2.""", "A scale section in a PRD")),
        ("Read-heavy and write-heavy", TABLE(["Action (Instagram-style app)", "Type"], [
            ["Uploading a post", "Write"],
            ["Liking or commenting", "Write"],
            ["Scrolling the feed, opening a post", "Read"],
            ["Viewing a profile", "Read"],
        ]) + UL([
            "One post is viewed many times, and fewer people create than consume, so the app overall is <b>read-heavy</b>.",
            "The upload feature itself is <b>write-heavy</b>. Assess both the app and each feature.",
            "Workloads change: if creators grow, writes grow faster than before. Revisit the mix.",
        ])),
        ("Decide what data must not be lost", TABLE(["Data", "Loss tolerance", "Why"], [
            ["Uploaded photo", "Never lose", "Losing a memory breaks trust."],
            ["Comment", "Never lose", "Treated as content the user created."],
            ["Like count", "Small inaccuracy acceptable", "Showing 99K instead of 100K for a moment does little harm."],
            ["View history", "Loss more acceptable", "Nice to have; not the user's creation."],
            ["Payment record", "Never lose, must be exact", "Money and legal records."],
        ]) + P("These are product decisions. They let engineering choose the right storage and guarantees per data type instead of paying for the strongest guarantee everywhere.")),
        ("Balance speed, durability and cost", TABLE(["Question", "Example answer"], [
            ["Scale and traffic: how much use should it support?", "Feed: 15,000 concurrent users at peak"],
            ["Durability: what must be preserved?", "Photos and comments: never lost; likes: approximate OK"],
            ["Latency: how quickly must it respond?", "Feed: under 1 s; upload: under 5 s is acceptable"],
            ["Cost: what follows from these choices?", "Engineering estimates; PM weighs against value"],
        ]) + NOTE("You can't give every feature the best CPU and RAM at all times. Opening a feed should feel instant because people do it constantly; uploading can take a little longer. Spend where users feel it most.", "tip")),
    ],
    "mistakes": [
        ("No scale estimate in the PRD", "Give launch and six-month numbers with assumptions, even if rough."),
        ("Treating all data the same", "Classify data by how harmful its loss or inaccuracy would be."),
        ("Asking for the fastest everything", "Set latency targets by feature and accept cost trade-offs."),
    ],
    "practice": [
        "For a ride-hailing app, list five actions and mark each read or write; decide whether the app is read- or write-heavy.",
        "Write a six-month scale estimate for a B2B expense app sold to 40 companies of 500 employees each.",
        "Classify ten data types in a messaging app by loss tolerance.",
    ],
    "quiz": [
        ("Is scrolling a feed a read or a write?", "A read: it retrieves existing posts."),
        ("Can an app be read-heavy while one feature is write-heavy?", "Yes. Instagram overall is read-heavy; its upload feature is write-heavy."),
        ("Why might a slightly wrong like count be acceptable?", "Briefly showing 99K instead of 100K does little harm, so engineering can use cheaper, faster methods for it."),
        ("Over what period should a PRD estimate scale?", "Ideally the next six months, with stated assumptions."),
    ],
    "links": [("SkillNavora: System Design and Databases for PMs", "https://www.skillnavora.in/system-design-for-pms.html")],
}

T3 = {
    "slug": "front-end-back-end-apis",
    "title": "Front end, back end and APIs: methods, endpoints, status codes and rate limits",
    "lead": "The restaurant model of an app, a login request step by step, why an API is a contract and not a JSON file, HTTP methods, endpoints, status codes (including when 403 is good news), and rate and token limits.",
    "minutes": 25,
    "plain": "In a restaurant, the menu is the front end, the kitchen is the back end, and the waiter is the API: carrying your order to the kitchen and the food back to you, following agreed rules about what you can order and how.",
    "ideas": [
        ("Front end", "What the user sees and touches: screens, menus, buttons."),
        ("Back end", "Behind-the-scenes processing and data, such as checking a password against stored accounts."),
        ("API", "An interface or contract that lets one part of the software request information or actions from another."),
        ("Endpoint", "The URL or route for one API operation, such as /api/menu."),
        ("HTTP method", "The kind of operation: GET, POST, PUT, PATCH, DELETE."),
        ("Status code", "The response's result: 2xx success, 4xx request or access problem, 5xx server failure."),
    ],
    "flow": ["User taps Log in", "Front end sends request", "API (endpoint + method)", "Back end checks data", "Response + status code", "Front end shows result"],
    "body": [
        ("A login request, step by step", OL([
            "The user types a username and password in the front end and taps <b>Log in</b>.",
            "The app sends a request through an API: <code>POST /api/login</code> with the credentials.",
            "The back end checks the credentials against stored account data.",
            "It returns a response: <code>200 OK</code> with a session, or <code>401 Unauthorized</code> if the password is wrong.",
            "The front end shows success or an error. Meanwhile the user may see a loading spinner but never the processing itself.",
        ]) + NOTE("An API is the contract (what you may ask for, how, and what you get back). JSON is just a common data format used to send the request and response. Do not confuse them.", "info")),
        ("HTTP methods", TABLE(["Method", "Typical use", "Coffee app example"], [
            ["GET", "Retrieve data", "<code>GET /api/menu</code> loads the menu"],
            ["POST", "Submit data or ask the server to create or process something", "<code>POST /api/cart/items</code> adds a coffee to the cart"],
            ["PUT", "Replace a resource", "<code>PUT /api/profile</code> saves the whole profile"],
            ["PATCH", "Update part of a resource", "<code>PATCH /api/cart/items/42</code> changes quantity to 2"],
            ["DELETE", "Remove a resource", "<code>DELETE /api/cart/items/42</code> removes the item"],
        ]) + P("The method depends on the API's design; not every change is a POST. An API definition says what happens when a request with a given method reaches an endpoint.")),
        ("See API calls yourself", STEPS([
            "Open any website in Chrome or Edge, press F12 (or right-click, Inspect) and open the <b>Network</b> panel.",
            "Filter by <b>Fetch/XHR</b> and use the site (open a menu, search).",
            "Click a request: see its URL (endpoint), method, status code and the response data.",
        ])),
        ("Status codes", TABLE(["Code", "Meaning", "Example"], [
            ["200 OK", "The request succeeded", "Menu loaded"],
            ["201 Created", "A resource was created", "Order placed"],
            ["400 Bad Request", "The request was invalid", "Missing phone number"],
            ["401 Unauthorized", "Authentication needed or failed", "Not logged in or wrong password"],
            ["403 Forbidden", "Logged in but not permitted", "A salesperson opens admin settings"],
            ["404 Not Found", "Nothing at that endpoint", "Deleted product"],
            ["429 Too Many Requests", "Rate limit exceeded", "Too many calls per minute"],
            ["500 Internal Server Error", "The server failed", "A bug or crash"],
            ["503 Service Unavailable", "Server overloaded or down", "Traffic spike"],
        ]) + NOTE("In a role-based app, a salesperson calling an admin endpoint should get 403. In a test, that 403 is a pass: it proves access control works.", "tip")),
        ("Rate limits and token limits", UL([
            "A <b>rate limit</b> caps how many requests an API accepts in a period, such as 100 requests per minute per user. Extra requests get 429.",
            "It protects capacity and controls cost. Set limits from expected peak usage, not average.",
            "It limits <i>requests</i>, not users. \"Support 5,000 users\" must be translated: 5,000 users x 10 requests a minute = 50,000 requests a minute.",
            "AI APIs often add <b>token limits</b>: calls are rejected after a token allowance is used up.",
        ])),
    ],
    "mistakes": [
        ("Calling the JSON file \"the API\"", "The API is the contract; JSON is the data format."),
        ("Treating every 4xx as a bug", "403 for an unauthorised role is correct behaviour."),
        ("Writing rate limits in users", "Convert to requests per time period."),
    ],
    "practice": [
        "Open the Network panel on a shopping site, add an item to the cart and note the endpoint, method and status code.",
        "Write the endpoints and methods for a to-do app: list, add, edit, complete, delete.",
        "Write two test cases where a 403 is the expected result.",
    ],
    "quiz": [
        ("In the restaurant analogy, what is the API?", "The waiter, carrying requests to the kitchen (back end) and results back to the table (front end)."),
        ("Which method loads a menu?", "GET."),
        ("What is the difference between 401 and 403?", "401: not authenticated (not logged in or wrong credentials). 403: authenticated but not allowed."),
        ("Why translate \"5,000 users\" for a rate limit?", "Rate limits count requests per period, so you must estimate requests per user per minute."),
    ],
    "links": [
        ("HTTP response status codes (MDN)", f"{MDN}/Status"),
        ("HTTP request methods (MDN)", f"{MDN}/Methods"),
        ("SkillNavora: APIs for Product Managers", "https://www.skillnavora.in/apis-for-pms.html"),
    ],
}

T4 = {
    "slug": "dns-http-latency-bandwidth",
    "title": "How a request travels: DNS, HTTP and HTTPS, latency and bandwidth",
    "lead": "How a domain name becomes an IP address, what HTTPS does and does not guarantee, why latency and bandwidth are different bottlenecks, and how to convert Mbps to MB per second.",
    "minutes": 15,
    "plain": "Bandwidth is the width of a pipe; latency is the length of the pipe. A wider pipe moves more water at once, but it does not make a far-away tap any closer.",
    "ideas": [
        ("Domain name", "The human-friendly name, such as google.com."),
        ("IP address", "The numeric address computers use to find a server."),
        ("DNS", "The Domain Name System: a distributed system that translates names into IP addresses, like a phone directory."),
        ("HTTP / HTTPS", "The rules for requests and responses; HTTPS adds TLS encryption in transit."),
        ("Latency", "Delay for a request to go and a response to come back (round-trip time)."),
        ("Bandwidth", "How much data a connection can transfer per second."),
    ],
    "flow": ["Type skillnavora.in", "DNS lookup", "IP address returned", "HTTPS request to server", "Response travels back"],
    "body": [
        ("From name to page", OL([
            "The user enters a domain name.",
            "The device looks it up through DNS (distributed servers, not one central book).",
            "DNS returns an IP address.",
            "The browser contacts that address and requests the page over HTTPS.",
            "The server responds; the browser renders the page and fetches images, scripts and data.",
        ]) + NOTE("HTTPS protects data while it travels between the browser and the server. It does not prove the site itself is honest or secure in every way; a scam site can have HTTPS too.", "warn")),
        ("Latency versus bandwidth", TABLE(["", "Latency", "Bandwidth"], [
            ["Measures", "Delay (milliseconds)", "Data per second (Mbps)"],
            ["Analogy", "Length of the pipe", "Width of the pipe"],
            ["Grows with", "Distance and hops (India user, US server)", "Connection plan and congestion"],
            ["Typical fix", "Servers or CDN closer to users, fewer round trips", "Smaller files, compression, better connection"],
        ]) + P("Diagnose before fixing: is the user waiting to download a lot of data (bandwidth), or waiting for many slow round trips to a distant server (latency)? More bandwidth does not fix high latency.")),
        ("Units: Mbps versus MB", CODE("""1 byte = 8 bits
100 Mbps (megabits per second) / 8 = 12.5 MB/s (megabytes per second) in ideal conditions
A 50 MB video at 12.5 MB/s takes about 4 seconds, plus latency; real throughput is usually lower.""", "Convert before you promise a download time")),
    ],
    "mistakes": [
        ("Saying \"buy more bandwidth\" for a slow distant server", "Check latency first; move content closer or cut round trips."),
        ("Mixing Mbps and MB", "Divide megabits by 8 to get megabytes."),
        ("Equating HTTPS with \"safe\"", "HTTPS secures the connection only."),
    ],
    "practice": [
        "Estimate how long a 200 MB course video takes to download on a 40 Mbps connection.",
        "A user in Chennai reports a slow dashboard hosted in the US with tiny responses. Latency or bandwidth?",
        "Explain DNS to a non-technical friend using the phone-directory analogy.",
    ],
    "quiz": [
        ("What does DNS return?", "The IP address for a domain name."),
        ("How many MB per second is 100 Mbps, ideally?", "12.5 MB/s."),
        ("Does more bandwidth fix high latency?", "No; they are different bottlenecks."),
    ],
    "links": [
        ("What is DNS? (Cloudflare Learning)", "https://www.cloudflare.com/learning/dns/what-is-dns/"),
        ("An overview of HTTP (MDN)", f"{MDN}/Overview"),
    ],
}

T5 = {
    "slug": "monolith-microservices",
    "title": "Monoliths and microservices: choosing architecture for the business you have",
    "lead": "What a monolith and microservices are, when each fits, hybrid architectures, the real costs of splitting too early, and how PMs influence architecture without deciding it.",
    "minutes": 15,
    "plain": "A monolith is one big shop where every department shares the same building. Microservices are separate shops on one street: each can renovate or expand alone, but deliveries between them must cross the road, and you now pay for many buildings.",
    "ideas": [
        ("Monolith", "An application built and deployed as one main codebase or system."),
        ("Microservices", "Separately managed services, each usually owning one business capability."),
        ("Hybrid", "A core monolith with some capabilities (search, feeds) split out."),
        ("Network call", "How services talk; it can fail or slow down."),
    ],
    "flow": ["Small team, few features: monolith", "Growth in one capability", "Split that service out", "Hybrid", "More services only when justified"],
    "body": [
        ("Side by side", TABLE(["", "Monolith", "Microservices"], [
            ["Best for", "Early products, small teams, few features", "Large teams, capabilities scaling differently"],
            ["Change and deploy", "One shared system", "Each service independently"],
            ["Scaling", "Scale the whole app (bigger or more servers)", "Scale only the busy service"],
            ["Costs", "Simpler to run and test", "More infrastructure, networking, monitoring and coordination"],
            ["Failure", "A bug can affect everything", "Network problems between services; partial failures"],
        ]) + P("A photo app's sign-up, uploads, feed, likes and notifications can all live in one monolith at first. Later the company might split notifications, feed or search into their own services so a team can change and scale them independently.")),
        ("Common misunderstandings", UL([
            "A microservice is not just a folder or module; it is a separately managed service, often with its own deployment. It does not need its own physical server.",
            "A monolith is not bad, and scaling is separate from code structure: a monolith can run on a bigger machine or many servers.",
            "For a startup with one developer and modest traffic, microservices often cost more than they save.",
        ])),
        ("The PM's role", P("Engineering owns the architecture decision. PMs influence it with business context: \"search usage is growing 30% a month and drives revenue\", \"notifications must change weekly for campaigns\". Start with the simplest architecture that fits the business.")),
    ],
    "mistakes": [
        ("Pushing microservices because big companies use them", "Ask what problem the split solves now."),
        ("Thinking a monolith cannot scale", "It can scale up or run on many servers."),
    ],
    "practice": [
        "For a food-delivery startup, list which capability you would split out first as it grows, and why.",
        "Write three business facts a PM could share to inform an architecture discussion.",
    ],
    "quiz": [
        ("Can a monolith run on multiple servers?", "Yes; code structure and scaling are separate questions."),
        ("Name two costs of microservices.", "More infrastructure and operations, plus network-related failures and coordination and testing effort."),
        ("Who makes the architecture decision?", "Engineering, informed by the PM's business priorities."),
    ],
    "links": [("SkillNavora PM Handbook 9.7: Monolith vs microservices", "https://www.skillnavora.in/handbooks/pm/m09.html")],
}

T6 = {
    "slug": "servers-scaling",
    "title": "Servers and scaling: CPU, RAM, utilisation, scaling up and out, autoscaling",
    "lead": "What a server is, CPU versus RAM, what 80% utilisation really means, vertical and horizontal scaling, preparing for spikes such as a big sale or cricket final, and cloud autoscaling.",
    "minutes": 15,
    "plain": "Scaling up is buying a bigger kitchen; scaling out is opening more kitchens and splitting the orders between them.",
    "ideas": [
        ("Server", "A computer or system that hosts software or provides a service to other systems."),
        ("CPU", "Processes instructions and calculations."),
        ("RAM", "Holds data and programs that are actively in use."),
        ("Utilisation", "How much of a measured capacity is in use, such as 80% CPU."),
        ("Vertical scaling (scale up)", "Give one server more CPU or RAM (4 GB to 16 GB)."),
        ("Horizontal scaling (scale out)", "Add more servers and share the work."),
        ("Autoscaling", "Cloud rules that add servers as demand rises and remove them when it falls."),
    ],
    "flow": ["Watch utilisation", "Near 80-85%? plan", "Scale up while one server suffices", "Scale out beyond that", "Autoscale for spikes"],
    "body": [
        ("What 80% utilisation means", P("At 80% utilisation a server is using about 80% of that measured capacity. It does not mean it serves only 80% of requests. It means little headroom: a sudden rise can saturate it, slowing responses or failing requests. Teams often start scaling plans around 80 to 85%; treat that as a heuristic, not a law.")),
        ("Scale up or scale out", TABLE(["", "Vertical (up)", "Horizontal (out)"], [
            ["Change", "Bigger server: more CPU, RAM", "More servers sharing work"],
            ["Good for", "Simple growth while one machine is enough", "Large demand, resilience if one server fails"],
            ["Limit", "There is a biggest machine; one server is one point of failure", "Needs load balancing and shared state"],
        ]) + P("A common rule of thumb: scale up while a bigger server is enough, then scale out. It depends on the system.")),
        ("Plan for spikes", UL([
            "Plan for growth and for peaks: a festive sale, a cricket final, a ticket launch, exam results day.",
            "Options: upgrade servers, add servers, or both, ahead of the event.",
            "Cloud platforms (AWS, Google Cloud, Azure) offer autoscaling that must be configured and tested: rules, minimum and maximum servers, warm-up time.",
            "Companies with their own hardware can scale too, but must buy and run that capacity themselves.",
        ])),
    ],
    "mistakes": [
        ("Reading 80% utilisation as \"20% of requests fail\"", "It means low headroom, not failed requests."),
        ("Assuming autoscaling is automatic", "It needs configuration, limits and load testing."),
    ],
    "practice": [
        "A server sits at 85% CPU every evening. Write the questions you would ask engineering.",
        "List three events in your industry that could cause a traffic spike and how far in advance to prepare.",
    ],
    "quiz": [
        ("Is going from 4 GB to 16 GB RAM vertical or horizontal scaling?", "Vertical (scaling up)."),
        ("What does 80% utilisation signal?", "Limited headroom; a spike may saturate the server."),
        ("What must you set up for autoscaling to work?", "Rules and limits in the cloud platform, plus testing."),
    ],
    "links": [("SkillNavora PM Handbook 9.9: Scalability, reliability, availability", "https://www.skillnavora.in/handbooks/pm/m09.html")],
}

T7 = {
    "slug": "load-balancing-state",
    "title": "Load balancing, stateless servers, shared sessions and sticky sessions",
    "lead": "How a load balancer picks a server (round robin, least connections, weighted), why sessions must not live on one server, stateful versus stateless, sticky sessions and their trade-offs, health checks and single points of failure.",
    "minutes": 20,
    "plain": "A load balancer is the host at a busy restaurant who seats each new group at a table. If your order is written only in one waiter's notebook and you are moved to another table, nobody knows what you ordered. Keep the orders on a shared board instead.",
    "ideas": [
        ("Load balancer", "Sits between incoming requests and a group of servers and chooses which server handles each request."),
        ("Round robin", "Servers in turn: 1, 2, 3, 1, 2, 3."),
        ("Least connections", "Send the new request to the server with the fewest active connections."),
        ("Weighted distribution", "Bigger servers get a bigger share (weights 2:1 means about two-thirds and one-third)."),
        ("Stateful / stateless server", "Stateful relies on its own local memory of the user between requests; stateless fetches what it needs from shared storage."),
        ("Sticky session (session affinity)", "Send a returning user back to the same server."),
    ],
    "flow": ["User", "DNS", "Load balancer", "Any app server", "Shared session store / database"],
    "body": [
        ("Choosing a server", TABLE(["Algorithm", "How it works", "Example"], [
            ["Round robin", "Cycle through servers in order", "1 → 2 → 3 → 1 → 2 → 3"],
            ["Least connections", "Pick the server with the fewest active connections", "Server 1 has 4, Server 2 has 7 → Server 1"],
            ["Weighted distribution", "Share traffic by capacity", "Weights 2:1 → about 67% and 33%"],
            ["Weighted round robin", "Cycle, but give higher-weight servers more turns", "A, A, B, A, A, B…"],
        ]) + P("With similar servers, round robin or least connections often fits; with different capacities, weighting helps.")),
        ("Why local session state breaks", OL([
            "The user logs in; Server 1 stores the session in its own memory.",
            "The next request goes to Server 4.",
            "Server 4 cannot find the session and treats the user as logged out.",
        ]) + P("Fix: keep sessions in a <b>shared session store</b> (a database or cache) that every server can read. If a user logged in through Server 3 later reaches Server 5, Server 5 fetches the session. A server can use memory while handling one request and still be stateless; what matters is not depending on it across requests.")),
        ("Sticky sessions: trade-offs", TABLE(["Pros", "Cons"], [
            ["Continuity when the session lives on that server", "Less flexible routing: a returning user may hit a busy server even if another is idle"],
            ["Simple to switch on", "Uneven load as traffic changes"],
            ["", "If that server fails, the user may lose their session and need to log in again (depends on design)"],
        ]) + NOTE("Sticky sessions route around the problem; they do not remove the dependency on one server's local state. A shared session store does.", "warn")),
        ("Reliability around the load balancer", UL([
            "Load balancers run <b>health checks</b> and stop sending traffic to failed servers.",
            "A single load balancer can itself be a single point of failure; production systems often run more than one.",
            "Keep important persistent data in a database, not only on an app server. App servers should be replaceable.",
            "Stored user data, including in cloud storage, needs protection such as encryption; authentication is a related but separate design topic.",
        ])),
    ],
    "mistakes": [
        ("Storing logins only in server memory behind a load balancer", "Use a shared session store."),
        ("Thinking sticky sessions make a system resilient", "They add affinity, not resilience."),
        ("One load balancer for a critical system", "Plan redundancy for it too."),
    ],
    "practice": [
        "Three servers have 5, 2 and 9 active connections. Where does least-connections send the next request? Where does round robin send it if the last went to server 2?",
        "Explain to a stakeholder why users were randomly logged out after the team added a second server.",
    ],
    "quiz": [
        ("What does round robin do?", "Sends requests to servers in turn, cycling through them."),
        ("With weights 2:1, what share does each server get?", "Roughly two-thirds and one-third."),
        ("What problem does a shared session store solve?", "Any server can recognise a logged-in user, so requests can go to any server."),
        ("Name one risk of sticky sessions.", "Uneven load, or losing the session if that server fails."),
    ],
    "links": [("What is load balancing? (Cloudflare Learning)", "https://www.cloudflare.com/learning/performance/what-is-load-balancing/")],
}

T8 = {
    "slug": "data-modelling-caching-indexing",
    "title": "Data modelling, caching and indexing: designing around how users read and write",
    "lead": "Start from user actions and access patterns, model a photo app's tables with primary and foreign keys, then speed up popular reads with a cache (hits, misses, TTL, active invalidation) and frequent slow queries with indexes.",
    "minutes": 30,
    "plain": "A data model is a well-labelled filing cabinet. A cache is the small tray on your desk holding the files you open most. An index is the index at the back of a book that tells you which page to open.",
    "ideas": [
        ("Access pattern", "What users do and what data the product must store or retrieve, and how often."),
        ("Entity / table", "A kind of thing the product stores: Users, Photos, Likes."),
        ("Primary key (PK)", "A unique ID for each row, such as user_id."),
        ("Foreign key (FK)", "A field that points to a row in another table, such as photos.user_id."),
        ("Cache hit / miss", "Hit: data found in the cache. Miss: fetched from the database."),
        ("TTL", "Time to live: how long a cached item may stay before it expires."),
        ("Active invalidation", "Remove or refresh a cached copy as soon as the source data changes."),
        ("Index", "An extra data structure that helps the database find rows without scanning all of them."),
    ],
    "flow": ["User actions", "Access patterns", "Entities, fields, keys", "Cache popular reads", "Index frequent slow queries"],
    "body": [
        ("Model from user actions", P("For a photo app, access patterns include viewing a feed, uploading photos, liking and commenting, viewing profiles, following users and finding one user's photos.") + TABLE(["Table", "Fields", "Keys"], [
            ["Users", "user_id, name, email, created_at", "PK user_id"],
            ["Photos", "photo_id, user_id, caption, uploaded_at, storage_url", "PK photo_id; FK user_id → Users"],
            ["Likes", "user_id, photo_id, liked_at", "PK (user_id, photo_id); FKs to Users and Photos"],
            ["Comments", "comment_id, user_id, photo_id, text, created_at", "PK comment_id; FKs to Users and Photos"],
            ["Follows", "follower_id, followee_id, followed_at", "PK (follower_id, followee_id); both FK → Users"],
        ]) + P("These tables answer who uploaded a photo, who liked it and what comments were made. Structured comments can be analysed later. Names are not unique, so use system-generated IDs.") + STEPS([
            "Start with the product use case and the data it needs.",
            "List the entities as tables.",
            "List the fields each table needs.",
            "Choose a primary key for each table.",
            "Connect related tables through IDs (foreign keys).",
        ]) + NOTE("Relational or non-relational, SQL or NoSQL, is a separate engineering choice made after the model fits user behaviour.", "info")),
        ("Caching frequent data", CODE("""User request -> Cache -> (on a miss) Database
1. Check the cache.          2. Hit: return it.
3. Miss: fetch from the DB.  4. Optionally store it in the cache for the next request.""", "The cache flow") + UL([
            "Cache data that many people request repeatedly: a popular profile, a trending product page.",
            "A cache is usually a small, fast subset (often in memory) of the durable database.",
            "Databases with indexes are not necessarily slow; a cache still spares them repeated work.",
            "The first request after an item expires is usually a miss; a first-ever request may be a hit if someone else already cached it.",
            "PMs bring access-pattern evidence (which pages get most traffic); engineering designs the cache.",
        ])),
        ("TTL or active invalidation?", TABLE(["Data", "Staleness OK?", "Approach"], [
            ["Trending feed", "A short delay is fine", "TTL (for example 60 s)"],
            ["Profile bio", "Rarely changes; brief delay OK", "Longer TTL"],
            ["Privacy setting", "No: an old value could expose data", "Active invalidation, immediately"],
            ["Deleted photo or story", "No: must disappear", "Active invalidation"],
        ]) + P("Example: a bio cached with a 60-second TTL is changed after 30 seconds; some visitors see the old bio for up to 30 more seconds. Active invalidation avoids that but adds work to keep cache and database in sync. Many systems combine both.") + NOTE("Deletion and retention are different: a product may keep deleted items restorable for 30 days in storage, but a stale cached copy must not stay visible after deletion.", "warn")),
        ("Indexing frequent, slow queries", UL([
            "Finding Alan's posts in millions of rows without an index means checking row by row; an index on <code>posted_by</code> jumps to them.",
            "A user-facing filter (\"Pizza\") is not an index, but the back end may use one to answer it quickly.",
            "Indexes cost storage and slow writes slightly, because they must be updated.",
            "Target the overlap of <b>high usage and high latency</b>. A rare slow report may wait; a frequent slow search should not. Lack of complaints is not the only signal.",
        ])),
    ],
    "mistakes": [
        ("Designing tables before listing user actions", "Start from access patterns."),
        ("Using names as identifiers", "Use system-generated IDs."),
        ("Caching everything", "Cache what is frequently requested; choose TTL or invalidation by harm of staleness."),
        ("Indexing every column", "Index real frequent and slow queries."),
    ],
    "practice": [
        "Design tables with keys for a course platform: learners, courses, lessons, enrolments, quiz attempts.",
        "Pick TTL or active invalidation for: course price, leaderboard, account deletion, lesson text.",
        "From five product queries with usage and latency numbers, choose which to index first.",
    ],
    "quiz": [
        ("What is a foreign key?", "A field in one table that points to a row in another, such as photos.user_id → users.user_id."),
        ("What happens on a cache miss?", "The data is fetched from the database and may then be stored in the cache."),
        ("Why must a changed privacy setting use active invalidation?", "Serving an old setting could expose private data."),
        ("Which queries deserve an index first?", "Ones that are both frequent and slow."),
    ],
    "links": [("SkillNavora PM Handbook 9.20: Data, memory and speed", "https://www.skillnavora.in/handbooks/pm/m09.html")],
}

T9 = {
    "slug": "replicas-backups-failover",
    "title": "Replicas, backups and failover: availability without losing data",
    "lead": "Primary and replica databases, replication lag and stale reads, read-your-writes, why a replica is not a backup, and how failover restores writes when the primary fails.",
    "minutes": 15,
    "plain": "A replica is a live photocopy that updates as the original changes, including when you erase something. A backup is a dated copy in a safe, so you can go back to yesterday.",
    "ideas": [
        ("Primary", "The database that accepts writes."),
        ("Replica", "A copy that receives the primary's changes; can serve reads."),
        ("Replication lag", "The delay before a replica has the latest change."),
        ("Stale read", "Reading old data from a lagging replica."),
        ("Read-your-writes", "The person who made a change sees it immediately."),
        ("Backup", "A separate recovery point, such as a snapshot."),
        ("Failover", "Promoting a replica to primary when the primary fails."),
    ],
    "flow": ["Write → primary", "Replicate → replicas", "Reads spread over replicas", "Backups on schedule", "Primary fails → failover"],
    "body": [
        ("How replication works", CODE("""Write:  Application -> Primary -> (replication) -> Replicas
Read:   Cache miss -> routing -> Primary or a Replica""", "Writes and reads") + OL([
            "Alan uploads a photo; it is written to the primary.",
            "Mohit opens Alan's profile; his read goes to a replica.",
            "If the replica has not caught up, Mohit does not see the new photo yet (replication lag).",
        ]) + P("<b>Read-your-writes:</b> send the person who made the change to the primary (or wait for catch-up) for relevant reads, so Alan always sees his own post. Others may see it a moment later.")),
        ("Replica is not a backup", TABLE(["", "Replica", "Backup"], [
            ["Purpose", "Availability and read capacity", "Recovery to an earlier point"],
            ["Updates", "Continuously copies changes, including deletions", "Snapshot at a time; unchanged afterwards"],
            ["Protects against", "A server failing", "Accidental deletion, corruption, bad releases"],
        ]) + NOTE("If someone deletes a table on the primary, the deletion replicates. Only a backup brings it back.", "warn")),
        ("Failover", P("If the primary fails, a replica can be promoted to become the new primary so the system accepts writes again. PMs should ask: how long does failover take, can recent writes be lost, and how often are restores tested?")),
    ],
    "mistakes": [
        ("Calling replicas \"our backup\"", "Keep real backups and test restores."),
        ("Ignoring replication lag in UX", "Use read-your-writes for the author of a change."),
    ],
    "practice": [
        "Write the requirement for when a learner submits an assignment and immediately opens their submissions list.",
        "List three questions to ask engineering about backups and failover for payments data.",
    ],
    "quiz": [
        ("Why might a friend not see a new photo immediately?", "Their read went to a replica that has not caught up (replication lag)."),
        ("Does a replica protect against accidental deletion?", "No; the deletion is copied. A backup does."),
        ("What is failover?", "Promoting a replica to primary when the primary fails."),
    ],
    "links": [("SkillNavora: System Design and Databases for PMs", "https://www.skillnavora.in/system-design-for-pms.html")],
}

T10 = {
    "slug": "ticketing-system-design",
    "title": "Worked example: designing requirements for a high-demand ticket sale",
    "lead": "A concert with 50,000 tickets and up to 2 million fans on an app with 20,000 users: functional rules, correctness, peak-traffic maths, latency and availability targets, a waiting room, retention upside, and what to leave to engineering.",
    "minutes": 25,
    "plain": "Two things must both be true: the site must survive the stampede, and it must never sell the same seat twice. The first is about capacity; the second is about correctness, and correctness is not negotiable.",
    "ideas": [
        ("Peak load", "The busiest moment, often the first 30 to 60 seconds after sales open."),
        ("Seat hold", "A temporary reservation while the user pays."),
        ("Correctness", "Never two people with the same seat; never charged twice."),
        ("Waiting room", "Letting users into the booking flow in batches."),
        ("Load test", "Simulated traffic to prove the target before the event."),
        ("Availability", "The share of time the system works (for example 99.99% during the sale)."),
    ],
    "flow": ["Functional rules", "Correctness", "Peak estimate", "Latency + availability", "Load test", "Engineering designs"],
    "body": [
        ("Functional requirements (decide them explicitly)", TABLE(["Question", "Example decision"], [
            ["Can users browse events and see a seat map?", "Yes; seat map shows available, held and sold seats"],
            ["How many tickets per user?", "Up to 4 per booking"],
            ["Can a user book again?", "Yes, but max 4 per account per event"],
            ["Can users hold seats? For how long?", "Up to 4 seats for 10 minutes; then released"],
            ["Account required?", "Yes, verified phone or email, to limit bots and resale"],
        ])),
        ("Non-functional requirements", TABLE(["Quality", "Example requirement"], [
            ["Correctness", "Never allow two people to hold or buy the same seat; never charge twice; a successful payment always creates its booking; refunds always credit correctly"],
            ["Scale", "Handle a sharp spike from 20,000 to 2 million visitors"],
            ["Availability", "99.99% availability during the sale window"],
            ["Performance", "Seat map under 1 s; payment 3 to 5 s, up to 10 s at worst"],
            ["Rate limiting", "Limit requests per user and per IP to block bots"],
            ["Protect existing users", "Other events' bookings keep working during the spike"],
        ]) + NOTE("\"Can two people ever get the same seat?\" is a correctness requirement. The answer must be never.", "warn")),
        ("Estimate the peak", CODE("""2,000,000 people / 600 seconds (10 minutes) = about 3,333 arrivals per second (if evenly spread)
Real openings are spikier: plan for several times this, about 30,000 requests per second as a load-test target.
Retention upside: if 1% of 2,000,000 stay = 20,000 new users; if 10% stay = 200,000.""", "Back-of-the-envelope numbers") + P("Validate targets with realistic load tests and clear traffic assumptions. After the sale, traffic drops: capacity can scale back down to save cost.")),
        ("Managing the rush", UL([
            "A <b>waiting room</b> admits users to the booking flow in batches instead of all at once (design to be agreed with engineering).",
            "Seat holds with a timer reduce double-booking pressure and abandoned checkouts.",
            "Clear status messages (\"You are number 18,240 in the queue\") reduce panic refreshing, which itself creates load.",
        ])),
        ("Requirements before architecture", OL([
            "How many users may arrive, and how fast?",
            "How quickly must key actions respond?",
            "Is the workload read-heavy (browsing seats) or write-heavy (holds, payments)? Both, at different moments.",
            "What must never be lost or be wrong?",
            "What availability and correctness levels apply?",
        ]) + P("Only then discuss technology. \"99.99% availability\" is a requirement; how many servers is an engineering decision. When numbers are unknown, estimate and state assumptions.")),
    ],
    "mistakes": [
        ("Jumping to \"use Redis\" first", "Define load, latency, availability and correctness first."),
        ("Planning for average traffic", "Plan for the first 30 to 60 seconds."),
        ("Treating double-selling as a performance issue", "It is a correctness requirement: never."),
    ],
    "practice": [
        "Write the full requirement set for a flash sale of 10,000 phones with 1 million interested buyers.",
        "Estimate arrivals per second if 500,000 people arrive in 5 minutes, then a 5x load-test target.",
    ],
    "quiz": [
        ("Roughly how many arrivals per second is 2 million in 10 minutes?", "About 3,333 per second if evenly spread."),
        ("Is \"never sell the same seat twice\" functional or non-functional?", "Non-functional: a correctness requirement."),
        ("Who decides how many servers are needed for 99.99% availability?", "Engineering; the PM sets the availability requirement."),
    ],
    "links": [("SkillNavora PM Handbook 9.17: System design examples", "https://www.skillnavora.in/handbooks/pm/m09.html")],
}

SAMP_DEMO = '<div class="snsamp" style="border:1px solid var(--g-line,#ddd);border-radius:14px;padding:14px;margin:14px 0">\n<b>Try it: generation controls</b> <span style="opacity:.75">(next word after "The weather today is")</span>\n<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:10px 0">\n<label>Temperature <b data-o="t">1.0</b><input type="range" data-i="t" min="0" max="2" step="0.1" value="1" style="width:100%"></label>\n<label>Top-k <b data-o="k">5</b><input type="range" data-i="k" min="1" max="5" step="1" value="5" style="width:100%"></label>\n<label>Top-p <b data-o="p">100%</b><input type="range" data-i="p" min="0.1" max="1" step="0.05" value="1" style="width:100%"></label>\n<label>Max tokens <b data-o="m">100</b><input type="range" data-i="m" min="10" max="500" step="10" value="100" style="width:100%"></label>\n</div>\n<div data-bars></div><p data-note style="margin:8px 0 0;font-size:14px;opacity:.85"></p>\n</div>\n<script>\n(function(){\n  var W=["sunny","cloudy","rainy","cold","purple"],P=[0.50,0.20,0.15,0.10,0.05];\n  document.querySelectorAll(".snsamp").forEach(function(box){\n    if(box.dataset.ready)return;box.dataset.ready="1";\n    var v=function(n){return parseFloat(box.querySelector(\'[data-i="\'+n+\'"]\').value)};\n    function draw(){\n      var T=v("t"),K=v("k"),TP=v("p"),M=v("m"),q;\n      if(T===0){q=P.map(function(x,i){return i===0?1:0})}else{q=P.map(function(x){return Math.pow(x,1/T)})}\n      var s=q.reduce(function(a,b){return a+b},0);q=q.map(function(x){return x/s});\n      q=q.map(function(x,i){return i<K?x:0});\n      var c=0,keep=q.map(function(x){if(x===0)return false;var k=c<TP-1e-9;c+=x;return k});\n      q=q.map(function(x,i){return keep[i]?x:0});s=q.reduce(function(a,b){return a+b},0);q=q.map(function(x){return s?x/s:0});\n      box.querySelector(\'[data-o="t"]\').textContent=T.toFixed(1);box.querySelector(\'[data-o="k"]\').textContent=K;\n      box.querySelector(\'[data-o="p"]\').textContent=Math.round(TP*100)+"%";box.querySelector(\'[data-o="m"]\').textContent=M;\n      box.querySelector("[data-bars]").innerHTML=W.map(function(w,i){var pc=Math.round(q[i]*1000)/10;\n        return \'<div style="display:flex;align-items:center;gap:8px;margin:4px 0"><span style="width:64px">\'+w+\'</span><span style="flex:1;background:rgba(127,127,127,.15);border-radius:6px;height:14px;overflow:hidden"><span style="display:block;height:100%;width:\'+pc+\'%;background:\'+(pc?\'#6C4CF5\':\'transparent\')+\'"></span></span><span style="width:68px;text-align:right;white-space:nowrap">\'+(pc?pc+\'%\':\'removed\')+\'</span></div>\'}).join("");\n      var n=q.filter(function(x){return x>0}).length;\n      box.querySelector("[data-note]").textContent=(T===0?"Temperature 0: always the single most likely word. ":T<0.7?"Low temperature: focused and predictable. ":T>1.2?"High temperature: more varied, more risk of odd words. ":"Moderate temperature. ")+n+" candidate word"+(n===1?"":"s")+" left after top-k and top-p. Max tokens: the answer stops after "+M+" tokens even mid-sentence.";\n    }\n    box.querySelectorAll("input").forEach(function(i){i.addEventListener("input",draw)});draw();\n  });\n})();\n</script>'

TTE = {
    "slug": "tokens-embeddings",
    "title": "Tokens, embeddings, vectors, dimensions, attention and sampling: how AI reads text, picks words, what it costs, and how it finds meaning",
    "lead": "What a token is, why token counts drive cost, speed and context limits, how to estimate an AI feature's monthly bill, what embeddings, vectors and dimensions are, how the attention mechanism lets a model use context, how temperature, top-k, top-p and max tokens control the answer, how similarity search and vector databases work, and the product decisions behind a retrieval (RAG) feature.",
    "minutes": 55,
    "plain": "A model never sees words. It sees tokens: small pieces of text, each with an ID number, and you pay for every token you send and receive. An embedding is different: it turns a whole sentence or document into a list of numbers that captures its meaning, so texts that mean the same thing end up close together, even when they share no words.",
    "ideas": [
        ("Token", "A chunk of text the model reads or writes: a word, part of a word, a space or a punctuation mark."),
        ("Tokenizer", "The rule set that splits text into tokens. Each model family has its own, so the same text can be a different number of tokens."),
        ("Context window", "The most tokens a model can handle in one request: instructions, history, documents and its answer together."),
        ("Input and output tokens", "Tokens you send (prompt) and tokens the model writes (answer). They are priced separately; output usually costs more."),
        ("Embedding", "A list of numbers (a vector, often hundreds to a few thousand long) that represents the meaning of a piece of text."),
        ("Vector", "An ordered list of numbers, such as [0.12, -0.48, 0.91]. Embeddings are vectors."),
        ("Dimensions", "How many numbers a vector has, such as 384, 768, 1,536 or 3,072. More dimensions can hold finer meaning but cost more storage and search time."),
        ("Attention", "The mechanism inside a transformer model that lets each token weigh every other relevant token in the context, so \"bank\" means a river bank or a money bank depending on the sentence."),
        ("Cosine similarity", "A score of how closely two embeddings point the same way: near 1 means similar meaning, near 0 means unrelated."),
        ("Vector database", "Storage built to find the embeddings nearest to a query embedding quickly, across millions of items."),
        ("RAG", "Retrieval-augmented generation: find the most relevant documents with embeddings, then give them to the model to answer from."),
    ],
    "flow": ["Text", "Tokens and token IDs", "Token embeddings + position", "Attention layers mix in context", "Sampling picks the next token (temperature, top-k, top-p)", "Embedding models and vector search find similar meaning"],
    "body": [
        ("What a token is", P("Tokenizers split text into frequent pieces. Common words are often one token; rare or long words split into several. A rough rule of thumb for English is that one token is about four characters, or about three-quarters of a word, so 1,000 tokens is roughly 750 words. Treat it as an estimate: use the provider's token counter for real numbers.") + CODE("""Text:    "Unbelievably fast delivery!"
Tokens:  "Un" | "believ" | "ably" | " fast" | " delivery" | "!"     (6 tokens)
Each token has an ID number, for example 2513, 41106, 2915 ...
(Illustrative split: each model's tokenizer differs.)""", "How a sentence becomes tokens") + UL([
            "Spaces and punctuation count. Code, tables, URLs and JSON often use more tokens than plain prose.",
            "Many non-English languages, including Hindi and other Indian languages, often need more tokens for the same meaning, so the same feature can cost more and fill the context window faster. Test with real user text in each language you support.",
            "Numbers split unpredictably (\"2026\" may be one or two tokens), which is one reason models can slip on arithmetic and exact counting.",
        ])),
        ("Why tokens matter to a PM", TABLE(["Area", "How tokens affect it", "Product decision"], [
            ["Cost", "You pay per million input tokens and per million output tokens", "Prompt length, answer length, which model"],
            ["Speed", "Answers are generated token by token; long answers take longer", "Stream the answer; cap answer length"],
            ["Context window", "Instructions + history + documents + answer must fit", "Summarise old chat turns; send only relevant documents"],
            ["Quality", "Too much context can bury the key facts (lost in the middle)", "Retrieve the top few passages, most relevant first"],
            ["Limits", "Providers cap tokens per minute and per request", "Rate limits, queues, graceful errors"],
        ]) + P("Latency has two parts users feel: <b>time to first token</b> (how long before anything appears) and <b>tokens per second</b> (how fast the rest streams). Streaming makes a 6-second answer feel quick because words start appearing in under a second.")),
        ("Estimate the monthly bill", CODE("""Feature: support assistant
Usage:   10,000 conversations a day
Each:    1,500 input tokens (instructions + history + retrieved help articles)
         300 output tokens (the answer)
Example prices (check your provider's current price list):
         $3 per million input tokens, $15 per million output tokens

Input:   10,000 x 1,500 = 15,000,000 tokens a day -> 15 x $3  = $45 a day
Output:  10,000 x 300   =  3,000,000 tokens a day ->  3 x $15 = $45 a day
Total:   $90 a day, about $2,700 a month (30 days)""", "Back-of-the-envelope token cost") + P("Then test the levers: halving the instructions, sending three help articles instead of ten, capping answers at 200 tokens, caching a fixed prompt prefix (many providers discount repeated input), or routing simple questions to a smaller, cheaper model. Re-run the numbers at launch scale and at six-month scale.") + NOTE("Put a cost-per-task target in the PRD (for example, under Rs 1 per resolved chat) next to quality targets. A feature that delights users but costs more than it earns is not done.", "tip")),
        ("What an embedding is", P("An embedding model reads a piece of text and returns a fixed-length list of numbers. Texts with similar meaning get similar numbers. Real embeddings have hundreds or thousands of dimensions; here is a tiny two-number illustration.") + CODE("""         dimension 1   dimension 2
cat          0.90          0.10
kitten       0.85          0.20
invoice      0.10          0.95

cosine(cat, kitten)  = 0.99   -> very similar meaning
cosine(cat, invoice) = 0.21   -> unrelated""", "Toy embeddings and cosine similarity") + UL([
            "This is why semantic search finds \"How do I stop a purchase?\" for the query \"cancel my order\", although they share no keywords.",
            "Tokens and embeddings are different things: tokens are how text is split and billed; an embedding is a meaning vector for a whole chunk of text.",
            "The query and the documents must be embedded with the <b>same</b> embedding model. Change the model and you must re-embed everything.",
            "Embedding calls are usually far cheaper per token than generating answers, but re-embedding a large library still costs time and money.",
        ])),
        ("Vectors and dimensions", P("A vector is just an ordered list of numbers. Its <b>dimensions</b> are how many numbers it has. A point on a map has two dimensions (latitude, longitude); an embedding has hundreds or thousands. Each dimension is a learned feature the model found useful. Individual dimensions usually do not mean anything a person can name, such as \"is about animals\"; meaning is spread across all of them together.") + TABLE(["Dimensions", "Example model (as published by its maker)", "What it suggests"], [
            ["384", "all-MiniLM-L6-v2 (open source)", "Small, fast, cheap to store; good for many search tasks"],
            ["768", "BERT-base family", "Classic middle size"],
            ["1,536", "OpenAI text-embedding-3-small (default size)", "Common default for production search"],
            ["3,072", "OpenAI text-embedding-3-large (default size)", "Finer distinctions, more storage and slower search"],
        ]) + CODE("""Storage per vector = dimensions x 4 bytes (32-bit numbers)
1,536 dimensions  x 4 bytes = 6,144 bytes, about 6 KB
1,000,000 chunks  x 6 KB    = about 6.1 GB of vectors, before indexes and the text itself
At 384 dimensions the same library needs about a quarter of that.""", "Why dimensions matter to cost") + UL([
            "Similarity between vectors is measured with <b>cosine similarity</b> (angle), <b>dot product</b> or <b>Euclidean distance</b> (straight-line distance). Use the measure the embedding model recommends.",
            "Some newer models let you shorten vectors to fewer dimensions to save storage, with a small loss in quality. Test it on your own search queries before choosing.",
            "PM question: does the bigger model find the right answer noticeably more often on our real queries? If not, the smaller one is cheaper and faster.",
        ])),
        ("The attention mechanism: how a model uses context", P("Inside a large language model, every token starts as a <b>token embedding</b> (a vector looked up from its token ID) plus information about its <b>position</b>, because attention on its own ignores word order. The model then passes these vectors through many layers. In each layer, <b>attention</b> lets every token look at the other tokens and pull in information from the ones that matter for it.") + CODE("""Sentence: "The cat sat on the mat because it was tired"
When the model processes "it", attention weights might look like:
  cat 0.62 | mat 0.18 | sat 0.08 | tired 0.07 | other tokens 0.05   (sum = 1.00)
So "it" takes most of its meaning from "cat".
(Illustrative numbers: real models have many layers and heads, each with its own weights.)""", "Attention in one sentence") + TABLE(["Part", "Plain meaning"], [
            ["Query", "What this token is looking for (\"it\" looks for the thing it refers to)"],
            ["Key", "What each token offers, used to match against queries"],
            ["Value", "The information a token passes on when it is attended to"],
            ["Attention weights", "Query-key match scores turned into shares that add up to 1"],
            ["Multi-head attention", "Several attention \"heads\" run side by side, each free to track different relationships, such as grammar or what a word refers to"],
            ["Causal (masked) attention", "When writing, a token can only look at earlier tokens, never future ones"],
        ]) + OL([
            "Text is split into tokens, and each token ID becomes a token embedding plus its position.",
            "Attention layers (with feed-forward layers between them) repeatedly update every token's vector using context.",
            "The final vector of the last token is turned into a probability for every possible next token.",
            "One token is chosen, added to the text, and the process repeats until the answer is complete.",
        ]) + NOTE("Why PMs should care: in standard attention every token is compared with every other token, so work grows roughly with the square of the context length. Twice the context can mean far more than twice the compute. That is one reason long prompts are slower and more expensive, and why sending only relevant context pays off.", "info") + P("<b>Token embeddings vs embedding models.</b> Token embeddings live inside the language model, one per token. An <b>embedding model</b> used for search produces one vector for a whole sentence or chunk. Both are vectors, but you call the second one directly to power search, recommendations and RAG.")),
        ("Picking the next token: temperature, top-k, top-p and max tokens", P("At every step the model gives a probability to every token in its vocabulary. Generation settings decide how one is chosen from that list. They are the levers you see in API settings and AI playgrounds.") + TABLE(["Setting", "What it does", "Typical use"], [
            ["Temperature", "Sharpens or flattens the probabilities before choosing. Low (0 to 0.3) almost always picks the top tokens; high (around 0.8 and up) gives unlikely tokens more chance. At 0 the model picks the most likely token each time (greedy)", "Low for extraction, classification, SQL, support answers; higher for brainstorming and creative copy"],
            ["Top-k", "Keeps only the k most likely tokens, then chooses among them", "Cuts off the long tail of odd words"],
            ["Top-p (nucleus)", "Keeps the smallest set of top tokens whose probabilities add up to p (for example 90%), then chooses among them", "Adapts to the situation: few candidates when the model is sure, more when it is not"],
            ["Max tokens", "Hard limit on how many tokens the answer may contain. The answer stops there, even mid-sentence, and the API reports that the limit was reached", "Controls cost and latency; set it with room for the longest good answer"],
            ["Stop sequences", "Text that ends generation when it appears", "End at a closing tag or a fixed marker"],
        ]) + CODE("""Next word after "The weather today is":
                sunny   cloudy  rainy   cold    purple
Model's probs   50%     20%     15%     10%     5%
Temperature 0.5 76.9%   12.3%   6.9%    3.1%    0.8%
Temperature 1.5 39.2%   21.3%   17.6%   13.4%   8.5%
Top-k = 3       58.8%   23.5%   17.6%   -       -
Top-p = 70%     71.4%   28.6%   -       -       -

Temperature 0.5: sharper, safer, more repetitive.
Temperature 1.5: flatter, more varied, riskier.
Top-k 3: the top 3 kept, then rescaled to 100%.
Top-p 70%: sunny + cloudy reach 70%; the rest dropped.""", "Worked example (temperature applied to these probabilities, then each cut rescaled)") + SAMP_DEMO + UL([
            "Change one lever at a time. Providers generally advise adjusting temperature <b>or</b> top-p, not both, and some newer and reasoning models fix or limit these settings: check the model's documentation.",
            "Even temperature 0 is not always perfectly repeatable on hosted models. For tests, fix the settings and judge many runs, not one.",
            "Max tokens is a product requirement as much as a technical one: too low cuts answers off; too high lets rambling answers cost more and take longer. Decide what happens in the interface when an answer is cut off.",
        ]) + NOTE("Write these in the PRD per feature: for example, \"Ticket classifier: temperature 0, max 20 tokens. Campaign idea generator: temperature 0.9, max 400 tokens, 3 options per request.\"", "tip")),
        ("Similarity search and vector databases", OL([
            "Embed every item once (help articles, products, lessons) and store the vectors with their text and metadata (owner, date, permissions).",
            "When a user searches, embed the query.",
            "Find the nearest stored vectors (highest similarity). With millions of items, vector databases use approximate nearest-neighbour indexes that trade a tiny bit of accuracy for big speed gains.",
            "Return the top results, often combined with keyword search (hybrid search) and filters such as language, date or access rights.",
        ]) + TABLE(["Use", "Example"], [
            ["Semantic search", "Find help articles by meaning, not exact words"],
            ["Recommendations", "\"Learners who liked this lesson\" based on similar content"],
            ["De-duplication", "Spot near-identical support tickets or product listings"],
            ["Clustering", "Group thousands of feedback comments into themes"],
            ["Classification", "Route a ticket to billing or delivery by comparing it to labelled examples"],
        ])),
        ("Embeddings inside a RAG feature", CODE("""Prepare (once, and again when content changes):
  documents -> split into chunks -> embed each chunk -> store in a vector database
Answer (every question):
  question -> embed -> find top 3-5 similar chunks -> put them in the prompt
           -> model answers from them, with citations""", "The RAG pipeline") + TABLE(["PM decision", "Why it matters"], [
            ["Which content is indexed", "The assistant can only be as good as its sources; stale or wrong pages give wrong answers"],
            ["Chunk size and overlap", "Too small loses context; too large wastes tokens and dilutes relevance. Test with real questions"],
            ["How many chunks (top-k)", "More chunks raise recall but cost tokens and can bury the answer"],
            ["Freshness", "Re-embed a page when it changes, or answers quote the old version"],
            ["Access control", "Never retrieve a document the user is not allowed to see; filter before it reaches the prompt"],
            ["When nothing matches", "Say \"I don't know\" and offer a human, instead of guessing"],
        ]) + P("Measure retrieval separately from answers: <b>retrieval hit rate</b> (did the right chunk appear in the top 5?), then <b>groundedness</b> (is every claim supported by the retrieved text?) and task success.")),
    ],
    "mistakes": [
        ("Equating tokens with words", "Use about 0.75 words per token as a first estimate, then measure with the provider's counter."),
        ("Pricing only input tokens", "Output tokens are priced separately and usually cost more; count both."),
        ("Filling the context window because it is large", "More context costs more, slows answers and can hide the key facts. Send what is relevant."),
        ("Mixing embedding models", "Embed queries and documents with the same model; re-embed after switching."),
        ("Forgetting permissions in RAG", "Filter by the user's access before retrieval results reach the model."),
    ],
    "practice": [
        "Estimate the monthly cost of an AI lesson summariser: 2,000 learners a day, 3 summaries each, 2,500 input and 250 output tokens per summary, using your provider's current prices.",
        "List three ways to cut that cost by 40% without hurting quality, and how you would test each.",
        "Write five search queries for SkillNavora help pages that keyword search would miss but semantic search would find.",
        "Write the RAG requirements for a course-fee assistant: indexed sources, freshness, access rules, top-k, and the fallback when nothing matches.",
    ],
    "quiz": [
        ("Roughly how many English words are 1,000 tokens?", "About 750 words (rule of thumb: one token is about four characters)."),
        ("Why can the same feature cost more in Hindi than in English?", "Many tokenizers need more tokens to write the same meaning in many non-English languages, so more tokens are billed and the context fills faster."),
        ("What does a cosine similarity near 1 mean?", "The two embeddings point in nearly the same direction: the texts have very similar meaning."),
        ("What is the difference between a token and an embedding?", "A token is a piece of text the model reads and you pay for; an embedding is a vector of numbers representing the meaning of a whole chunk of text."),
        ("What must happen if you change the embedding model?", "Re-embed all stored documents, because vectors from different models are not comparable."),
        ("What is a dimension of an embedding?", "One position in the vector. A 1,536-dimension embedding is a list of 1,536 numbers; more dimensions can capture finer meaning but cost more storage and search time."),
        ("In attention, what do query, key and value do?", "The query says what a token is looking for, keys are matched against it to score relevance, and values carry the information passed on according to those scores."),
        ("What does lowering the temperature do?", "It sharpens the probabilities so the most likely tokens are picked more often: answers become more focused and predictable, but less varied."),
        ("What is the difference between top-k and top-p?", "Top-k keeps a fixed number of the most likely tokens; top-p keeps however many top tokens are needed to reach a cumulative probability such as 90%."),
        ("What happens when an answer hits max tokens?", "Generation stops at the limit, even mid-sentence, and the API reports that the length limit was reached."),
        ("Why do long prompts get slower and costlier?", "More tokens are billed, and standard attention compares every token with every other, so compute grows roughly with the square of the context length."),
    ],
    "links": [
        ("SkillNavora GenAI lesson 1: tokens, embeddings and transformers", "https://www.skillnavora.in/data-science/lessons/genai-01-how-large-language-models-work-tokens-embeddings-transformer"),
        ("SkillNavora GenAI lesson 4: embeddings and vector search", "https://www.skillnavora.in/data-science/lessons/genai-04-embeddings-and-vector-search-meaning-as-numbers-similarity-a"),
        ("SkillNavora PM Handbook, Module 10: LLMs, RAG and AI foundations", "https://www.skillnavora.in/handbooks/pm/m10.html"),
        ("SkillNavora AI Master Course: latency and cost", "https://www.skillnavora.in/ai-lesson-latency-cost.html"),
    ],
}

T11 = {
    "slug": "ai-agent-harness",
    "title": "Building and evaluating AI agents: the harness matters more than the model",
    "lead": "What an agent harness is, prompt structure, context management and the lost-in-the-middle problem, tool calling, evaluation metrics, guardrails, token efficiency and memory, plus what AI PM interviews test.",
    "minutes": 20,
    "plain": "A great chef in a chaotic kitchen still serves late, wrong dishes. The model is the chef; the harness is the kitchen: the order tickets (context), the tools, the recipe book (memory), the tasting before serving (evals) and the rules (guardrails).",
    "ideas": [
        ("Agent harness", "The system around a model: how it gets context, uses tools, keeps memory, is evaluated and constrained."),
        ("Context management", "Sending the information the agent needs, not everything available."),
        ("Lost in the middle", "Models can miss important facts buried in the middle of a long context."),
        ("Tool calling", "The agent choosing and calling functions or APIs (search, database, email)."),
        ("Evaluation (evals)", "Metrics and test sets that judge whether the agent performs well."),
        ("Guardrails", "Constraints and safeguards on what the agent may do or say."),
    ],
    "flow": ["Prompt structure", "Right context", "Tools", "Memory", "Evals", "Guardrails + cost limits"],
    "body": [
        ("The harness checklist", TABLE(["Part", "What to decide", "Example"], [
            ["Prompt structure", "Clear sections with delimiters", "&lt;instructions&gt;, &lt;context&gt;, &lt;examples&gt; tags"],
            ["Context management", "Only what this task needs, most important first and last", "Top 5 relevant policy chunks, not the whole manual"],
            ["Tool calling", "Which tools, when, with what permissions", "Read-only CRM lookup; refunds need approval"],
            ["Evaluation", "Metrics and a golden test set", "Task success rate, groundedness, escalation rate, cost per task"],
            ["Guardrails", "What it must never do", "No promises of refunds over Rs 5,000; no personal data in replies"],
            ["Efficiency", "Limit tokens and steps", "Summarise long threads; max 8 tool calls per task"],
            ["Memory", "What to keep and recall", "Customer's last order and preferences, not every chat line"],
        ])),
        ("Context: less, but better", CODE("""<instructions>
You are a support agent for SkillNavora. Answer only from <context>. If the answer
is not there, say so and offer a counsellor call.
</instructions>
<context>
[1] Refund policy, section 2 (most relevant first)
[2] Cohort dates
</context>
<question>Can I get a refund after week 2?</question>""", "A structured prompt with delimiters") + P("Put the most important material at the start or end, and keep the middle short, because of the lost-in-the-middle effect. Every token costs money and latency.")),
        ("Prototype versus production", P("A prototype can be built in an afternoon. At scale the questions change: what exactly do we send, how does the agent use it, how do we know it is right, and are cost and safeguards under control? Evaluate the agent as a system, not just the model or the prompt.")),
        ("What AI PM interviews test", UL([
            "Structure a prompt with clear sections.",
            "Spot context problems (too much, wrong order, missing facts).",
            "Explain tool-calling choices and permissions.",
            "Define evaluation metrics and a test set.",
            "Reason about token efficiency, cost and guardrails.",
        ]) + P("These concepts transfer across tools such as Claude, OpenAI products, Lovable and automation platforms, though some companies require specific tools.")),
    ],
    "mistakes": [
        ("Dumping all documents into the prompt", "Retrieve and rank; send only what matters."),
        ("No evals", "Create a golden set and track metrics before and after every change."),
        ("Unlimited tools and steps", "Restrict permissions and cap steps and tokens."),
    ],
    "practice": [
        "Write the harness checklist for an agent that answers fee questions on WhatsApp.",
        "Define five eval metrics and ten test questions for that agent.",
        "Rewrite a long unstructured prompt with delimiters and the key facts at the start.",
    ],
    "quiz": [
        ("What is an agent harness?", "The system around the model: context, tools, memory, evaluation, guardrails and efficiency."),
        ("What is the lost-in-the-middle problem?", "Important information buried in the middle of a long context is more likely to be missed."),
        ("Name three agent eval metrics.", "Task success rate, groundedness or accuracy, escalation rate, cost per task, latency."),
    ],
    "links": [
        ("Lost in the Middle: How Language Models Use Long Contexts (paper)", "https://arxiv.org/abs/2307.03172"),
        ("SkillNavora: AI Master Course", "https://www.skillnavora.in/ai-master-course.html"),
        ("SkillNavora: How AI agents work", "https://www.skillnavora.in/ai-agents-guide.html"),
    ],
}

T12 = {
    "slug": "quick-reference",
    "title": "Quick reference: every Tech 101 term on one page",
    "lead": "A one-page revision sheet: requirements, scale, APIs, networking, architecture, scaling, load balancing, state, data, caching, indexing, replicas, ticketing, tokens, embeddings and AI agents, plus the PM and engineering boundary.",
    "minutes": 10,
    "plain": "Use this page the night before an interview or a design review. Each line is one idea you should be able to explain with an example.",
    "ideas": [
        ("PM owns", "The what and why: behaviour, scale, latency, durability, availability, correctness."),
        ("Engineering owns", "The how: architecture, databases, caching, infrastructure."),
    ],
    "flow": ["Requirements", "Scale + workload", "APIs + network", "Architecture + scaling", "Data + cache + replicas", "Agents"],
    "body": [
        ("Glossary", TABLE(["Term", "One-line meaning"], [
            ["Functional requirement", "What the product must do"],
            ["Non-functional requirement", "How well, or under what constraints, it must work"],
            ["Acceptance criteria", "Testable behaviour, often Given-When-Then"],
            ["Scale", "Forecast usage, ideally six months, at app and feature level"],
            ["Read / write", "Reads retrieve; writes create or update. Classify by real usage"],
            ["Durability", "Which data must not be lost; where small loss or inaccuracy is OK"],
            ["Monolith / microservices", "One main codebase vs separately managed services; choose by business need"],
            ["Vertical / horizontal scaling", "Bigger server vs more servers"],
            ["DNS", "Resolves a domain name to an IP address"],
            ["Latency / bandwidth", "Round-trip delay vs data transfer capacity"],
            ["API methods", "GET retrieves; POST submits or processes; PUT/PATCH update; DELETE deletes"],
            ["Status codes", "2xx success; 4xx request or access issue; 5xx server failure"],
            ["Rate limit", "Max requests per period; extra requests get 429"],
            ["Load balancing", "Round robin cycles; least connections; weighted by capacity"],
            ["Stateful / stateless", "Relies on local session state vs fetches it from shared services"],
            ["Sticky session", "Routes a user back to the same server"],
            ["Data modelling", "User actions → entities, fields, primary keys, foreign keys"],
            ["Cache, TTL, invalidation", "Fast copy of popular data; expire later vs remove on change"],
            ["Index", "Faster lookups for frequent, slow queries; costs storage and write time"],
            ["Replica / backup", "Live copy that may lag vs separate recovery point"],
            ["Failover", "Promote a replica when the primary fails"],
            ["Ticketing design", "Peak load, availability, latency, booking rules and correctness first"],
            ["Token", "A piece of text the model reads or writes; about 0.75 English words; billed per million, input and output separately"],
            ["Context window", "Most tokens one request can hold: instructions, history, documents and the answer"],
            ["Embedding", "A vector of numbers representing meaning; similar meaning, nearby vectors"],
            ["Vector / dimensions", "An ordered list of numbers / how many numbers it holds (for example 384 or 1,536)"],
            ["Attention", "Each token weighs other tokens in the context (query, key, value); cost grows fast with context length"],
            ["Temperature / top-k / top-p", "Sampling controls: sharpen or flatten choices / keep the k likeliest / keep the top tokens up to a cumulative probability"],
            ["Max tokens", "Hard cap on answer length; stops mid-sentence if reached"],
            ["Vector database / RAG", "Find the most similar chunks by embedding, then let the model answer from them"],
            ["Agent harness", "Context, tools, memory, evals, guardrails and efficiency around the model"],
        ])),
        ("Interview questions to practise", OL([
            "What is the difference between functional and non-functional requirements? Give one of each for a payments app.",
            "Write Given-When-Then criteria for adding an item to a cart, including a sold-out edge case.",
            "Is a news app read-heavy or write-heavy? What does that change?",
            "Explain latency versus bandwidth with an example of each problem.",
            "When would you keep a monolith instead of moving to microservices?",
            "Why do users get logged out after adding servers, and how is it fixed?",
            "When would you choose TTL versus active invalidation?",
            "Why is a replica not a backup?",
            "Estimate the peak load for a sale with 1 million visitors in 5 minutes.",
            "Estimate the monthly token cost of an AI support assistant, and name three ways to reduce it.",
            "Explain embeddings, dimensions and attention to a non-technical stakeholder in two minutes.",
            "What would you put in an AI support agent's harness?",
        ])),
    ],
    "mistakes": [("Memorising terms without examples", "Attach one product example to every term.")],
    "practice": ["Explain any five glossary terms aloud in under 30 seconds each, with an example."],
    "quiz": [("What does the PM own versus engineering?", "PM: the what and why (behaviour and measurable expectations). Engineering: the how (implementation).")],
    "links": [("SkillNavora PM Handbook, Module 9", "https://www.skillnavora.in/handbooks/pm/m09.html"), ("SkillNavora AI Master Course", "https://www.skillnavora.in/ai-master-course.html")],
}

GUIDE = {
    "id": "tech101",
    "title": "Tech 101 for Product Managers",
    "subtitle": "Requirements, system design, data, scaling and AI agents, in plain words",
    "checked": CHECKED,
    "hue": 230,
    "pdf": "handbook/Tech-101-for-PMs-System-Design.pdf",
    "intro": "The complete Tech 101 session for product managers: functional and non-functional requirements, acceptance criteria, scale and workload, APIs and status codes, DNS, latency and bandwidth, monoliths and microservices, scaling, load balancing and session state, data modelling, caching, indexing, replicas and backups, a full ticket-sale design, tokens, embeddings, vectors, dimensions and the attention mechanism, temperature, top-k, top-p and max tokens (cost, context windows, similarity search and RAG), and how to build and evaluate AI agents. Every lesson has examples, common mistakes, practice and a quick check.",
    "lessons": [T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, TTE, T11, T12],
    "active": "handbooks/index.html",
    "tools_card": False,
    "hub_kicker": "PM course · Tech 101 session · updated November 2026",
    "meta_line": "Part of the SkillNavora PM course, Tech 101 session (updated November 2026).",
    "links_head": "Go further",
    "book_note": "<b>How to use this guide.</b> Read the lessons in order the first time; each ends with common mistakes, practice tasks and a quick check. The last lesson is a one-page revision sheet with ten interview questions.",
    "sources": [("MDN Web Docs: HTTP", "https://developer.mozilla.org/en-US/docs/Web/HTTP"), ("Cloudflare Learning Center", "https://www.cloudflare.com/learning/"), ("SkillNavora PM Handbook Module 9", "https://www.skillnavora.in/handbooks/pm/m09.html")],
}
