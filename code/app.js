(() => {
  const $ = (q, e = document) => e.querySelector(q), $$ = (q, e = document) => [...e.querySelectorAll(q)];
  const el = (tag, props = {}, ...kids) => { const e = document.createElement(tag); for (const [k, v] of Object.entries(props)) if (v != null && v !== false) k in e ? (e[k] = v) : e.setAttribute(k, v); e.append(...kids.filter((k) => k != null && k !== "")); return e; };
  const read = (k, empty) => { try { return JSON.parse(localStorage.getItem(k)) ?? empty; } catch { return empty; } }, write = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private window */ } };
  const { sources, platforms, made } = window.DATA, courses = Search.prepare(window.DATA.courses), PAGE = 30;
  const COLOURS = { "Computer science": "#3b5bdb", "Data and AI": "#7a4fd0", Engineering: "#e8590c", Mathematics: "#1098ad", "Natural sciences": "#2f9e44", Health: "#e03161", "Business and money": "#b08900", "Arts and design": "#d6409f", "History and ideas": "#8d5a34", "Languages and writing": "#0c8599", "Society and law": "#495057", "Teaching and learning": "#5c940d", More: "#868e96" };
  const PRICE = { free: "Free", part: "Free to start", paid: "Paid" }, today = new Date().toISOString().slice(0, 10), STATE = { want: "I want to take it", now: "I am learning", done: "Finished" };
  const tongue = new Intl.DisplayNames([Language.arabic ? "ar" : "en"], { type: "language" }), number = (n) => n.toLocaleString("en"), nice = (d) => new Intl.DateTimeFormat("en-GB", { day: "numeric", month: "long", year: "numeric" }).format(new Date(d + "T12:00"));
  let shelf = "", shown = PAGE, list = [];
  const mine = () => read("course-desk", {}), badge = () => { const n = Object.keys(mine()).length; $("#count").textContent = n; $("#count").hidden = !n; };
  const keep = (c, change) => { const all = mine(); if (change) all[c.u] = { t: c.t, p: c.p, o: c.o, h: c.h || 0, ...all[c.u], ...change }; else delete all[c.u]; write("course-desk", all); badge(); };

  const REPORT = (c) => `mailto:abode_na200151@outlook.com?subject=${encodeURIComponent("Of Course: " + c.t)}&body=${encodeURIComponent(`Something is wrong with this course:\n${c.t}\n${c.u}\n\nWhat is wrong: `)}`;
  function row(c) {
    const has = mine()[c.u], star = el("button", { type: "button", className: "plain", ariaPressed: !!has, ariaLabel: (has ? "Take from my desk: " : "Put on my desk: ") + c.t }, has ? "On my desk" : "Keep");
    star.onclick = () => { keep(c, mine()[c.u] ? null : { state: "want" }); star.replaceWith(row(c).querySelector("button")); };
    const facts = [c.c !== "free" ? null : "", c.h ? (c.h === 1 ? "About 1 hour" : `About ${c.h} hours`) : "", c.v && c.v[0].toUpperCase() + c.v.slice(1), c.k === "video" ? "Videos" : c.k === "book" ? "Textbook" : "", c.l !== "en" ? tongue.of(c.l) : "", c.y ? `From ${c.y}` : "", c.r ? (c.r === "see the book" ? "Open licence" : `Open licence ${c.r}`) : ""].filter(Boolean);
    return el("li", { style: `--c:${COLOURS[c.o[0]]}` }, el("div", {}, el("h2", { dir: "auto", "data-raw": "1" }, el("a", { href: c.u, target: "_blank", rel: "noopener" }, c.t)), el("p", { className: "from", "data-raw": "1" }, el("b", {}, c.p), c.s && c.s !== c.p && !c.p.includes(c.s) ? `, ${c.s}` : ""), el("p", { className: "facts" }, el("span", { className: "tag " + c.c }, PRICE[c.c]), c.z ? el("span", { className: "tag cert" }, "Certificate") : "", facts.join(", ")), el("p", { className: "check" }, sources[c.f] ? `Checked on ${nice(sources[c.f].day)}` : "Chosen by hand", el("a", { href: REPORT(c) }, "Something is wrong"))), star);
  }
  const filter = () => ({ shelf, price: $("#price").value, lang: $("#lang").value, time: $("#time").value, level: $("#level").value, platform: $("#platform").value, cert: $("#cert").checked, reuse: $("#reuse").checked });
  function draw() {
    const text = window.ARABIC_SEARCH ? ARABIC_SEARCH($("#words").value.trim()) : $("#words").value.trim(), f = filter();
    list = Search.find(courses, text, f); if (!text && !f.platform) list = Search.mix(list);
    $("#found").replaceChildren(el("b", {}, number(list.length)), list.length === 1 ? " course" : " courses", shelf ? ` on the shelf ${shelf}` : "", text ? ` for "${text}"` : "", list.length ? "" : ". Try fewer words, or look in the other places below.");
    $("#list").replaceChildren(...list.slice(0, shown).map(row)); $("#more").hidden = list.length <= shown;
    for (const b of $$(".book")) b.ariaPressed = b.dataset.shelf === shelf;
    const topic = text || shelf; $("#elsewhere").hidden = !topic; $("#outside").replaceChildren(...Search.outside(topic).map(([name, url]) => el("a", { className: "button plain", href: url, target: "_blank", rel: "noopener" }, name)));
  }
  const again = () => { shown = PAGE; draw(); };

  // One clear next step: the course that you are learning now, or the first that you want.
  function next(all) {
    const [u, c] = all.find(([, c]) => c.state === "now") || all.find(([, c]) => c.state === "want") || [];
    if (!u) return "";
    const week = +read("course-week", 3) || 3, input = el("input", { type: "number", min: 1, max: 60, value: week }), end = Search.finish(c.h, week, today);
    input.onchange = () => { write("course-week", Math.min(60, Math.max(1, Math.round(+input.value) || 3))); drawDesk(); };
    return el("div", { className: "next" }, el("h2", {}, c.state === "now" ? "Go on with this one" : "Start with this one"), el("h3", { dir: "auto", "data-raw": "1" }, c.t),
      el("p", {}, end ? `About ${c.h} hours. You finish around ${nice(end)}.` : "The platform does not say how long it is."),
      el("p", { className: "buttons" }, el("a", { className: "button", href: /^https?:/.test(u) ? u : "#", target: "_blank", rel: "noopener" }, "Open the course"), el("label", {}, "Hours each week ", input)));
  }
  function drawDesk() {
    const all = Object.entries(mine()), hours = all.filter(([, c]) => c.state === "done").reduce((s, [, c]) => s + (c.h || 0), 0);
    $("#mine").replaceChildren(...(all.length ? [next(all), hours ? el("p", { className: "big" }, `You finished about ${hours} hours of courses.`) : "", ...Object.entries(STATE).map(([s, label]) => { const some = all.filter(([, c]) => c.state === s); return some.length ? el("section", {}, el("h2", {}, `${label} (${some.length})`), el("ul", { className: "deskrow" }, ...some.map(([u, c]) => { const pick = el("select", { ariaLabel: "State of " + c.t }, ...Object.entries(STATE).map(([v, l]) => el("option", { value: v, selected: v === s }, l))); pick.onchange = () => { keep({ ...c, u }, { state: pick.value }); drawDesk(); }; const out = el("button", { type: "button", className: "plain" }, "Remove"); out.onclick = () => { keep({ u }, null); drawDesk(); }; return el("li", { style: `--c:${COLOURS[c.o?.[0]] || "#868e96"}` }, el("div", {}, el("h3", { dir: "auto", "data-raw": "1" }, el("a", { href: /^https?:/.test(u) ? u : "#", target: "_blank", rel: "noopener" }, c.t)), el("p", { className: "from" }, c.p)), pick, out); }))) : ""; })] : [el("p", { className: "empty" }, "Your desk is empty. Press Keep on a course.")]));
  }
  function page() {
    const id = ["library", "desk", "platforms", "about"].find((x) => location.hash === "#" + x) || "library";
    for (const s of $$("main > section")) s.hidden = s.id !== id;
    for (const a of $$("nav a")) a.hash === "#" + id ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
    if (id === "desk") drawDesk(); if (id === "library") draw(); scrollTo(0, 0);
  }

  // Start
  const count = (key) => Object.entries(courses.reduce((s, c) => { for (const k of [].concat(c[key])) s[k] = (s[k] || 0) + 1; return s; }, {})).sort((a, b) => b[1] - a[1]);
  const free = courses.filter((c) => c.c === "free").length;
  $("#lead").textContent = `${number(courses.length)} courses and textbooks from ${Object.keys(sources).length} open catalogues, on every subject. ${number(free)} of them are free. You find it here, and learn at their platform.`;
  $("#made").textContent = nice(made);
  $("#shelf").append(...count("o").filter(([k]) => k !== "More").map(([k, n], i) => { const b = el("button", { type: "button", className: "book", ariaPressed: false, style: `--c:${COLOURS[k]};--h:${[236, 214, 250, 224, 242, 206, 232, 218, 246, 228, 212, 238][i % 12]}px` }, el("span", {}, k), el("small", {}, number(n))); b.dataset.shelf = k; b.onclick = () => { shelf = shelf === k ? "" : k; again(); }; return b; }));
  $("#lang").append(...count("l").filter(([, n]) => n > 5).map(([k, n]) => el("option", { value: k }, `${tongue.of(k)} (${number(n)})`)));
  $("#platform").append(...count("p").filter(([, n]) => n > 9).map(([k, n]) => el("option", { value: k }, `${k} (${number(n)})`)));
  $("#sources").append(...Object.entries(sources).map(([k, s]) => el("li", {}, `${k}: ${number(s.count)} courses, read on ${nice(s.day)}`)));
  const KIND = { big: "For everybody", school: "Famous universities", italy: "From Italy", arabic: "In Arabic", europe: "From Europe", code: "Technology", language: "Languages", world: "From the rest of the world" };
  for (const [k, label] of Object.entries(KIND)) $("#spots").append(el("h2", {}, label), el("ul", { className: "spots" }, ...platforms.filter((p) => p.kind === k).map((p) => el("li", {}, el("h3", {}, el("a", { href: p.url, target: "_blank", rel: "noopener" }, p.name)), el("p", {}, p.what), el("p", { className: "from" }, p.how)))));
  $("#ask").onsubmit = (e) => { e.preventDefault(); again(); $("#found").scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }); };
  let wait; $("#words").oninput = () => { clearTimeout(wait); wait = setTimeout(again, 200); };
  for (const x of ["price", "lang", "time", "level", "platform", "cert", "reuse"]) $("#" + x).onchange = again;
  $("#more").onclick = () => { const from = shown; shown += PAGE; $("#list").append(...list.slice(from, shown).map(row)); $("#more").hidden = list.length <= shown; };
  addEventListener("hashchange", page); badge(); page();
})();
