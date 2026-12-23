// English and Arabic. The page is written in English. In Arabic, every sentence is looked up in arabic.js.
// What is not in the list stays as it is, for example names, titles and links.
(function (root) {
  const MONTHS = { January: "يناير", February: "فبراير", March: "مارس", April: "أبريل", May: "مايو", June: "يونيو", July: "يوليو", August: "أغسطس", September: "سبتمبر", October: "أكتوبر", November: "نوفمبر", December: "ديسمبر" };
  const words = {}, rules = [], missing = new Set();
  const add = (list = {}, more = []) => { Object.assign(words, list); rules.push(...more); };
  const one = (text) => text.replace(/\s+/g, " ").trim();

  function find(text, deep = 0) {
    if (text in words) return words[text];
    const day = /^(\d{1,2}) ([A-Z][a-z]+)(?: (\d{4}))?$/.exec(text);
    if (day && MONTHS[day[2]]) return `${day[1]} ${MONTHS[day[2]]}${day[3] ? " " + day[3] : ""}`;
    for (const [pattern, make] of rules) { const m = pattern.exec(text); if (m) return make(m, (part) => find(part, deep + 1) ?? part); }
    if (deep > 3) return null;
    const end = /^(.+?)([.:!?,])$/.exec(text);
    if (end) { const t = find(end[1], deep + 1); if (t != null) return t + ({ "?": "؟", ",": "،" }[end[2]] ?? end[2]); }
    if (text.includes(", ")) { const all = text.split(/, (?!or )/).map((p) => (/^[\d\s.]+$|[\u0600-\u06ff]/.test(p) ? p : find(p, deep + 1))); if (all.every((p) => p != null)) return all.join("، "); }
    return null;
  }
  // Give the Arabic text, or the same text when there is none.
  function say(text) {
    const core = one(String(text));
    if (!/[A-Za-z]{2}/.test(core)) return text;
    const t = find(core);
    if (t == null) { missing.add(core); return text; }
    return (/^\s/.test(text) ? " " : "") + t + (/\s$/.test(text) ? " " : "");
  }
  root.Language = { add, say, find: (t) => find(one(t)), missing, arabic: false };
  if (typeof module !== "undefined") module.exports = root.Language;
  if (typeof document === "undefined") return;

  const KEEP = "script,style,textarea,code,pre,[lang=ar]:not(html),[data-raw]", LABELS = ["placeholder", "title", "aria-label", "alt", "aria-valuetext"];
  let want = null;
  try { want = new URLSearchParams(location.search).get("lang") || localStorage.getItem("language"); } catch { /* private window */ }
  const arabic = (root.Language.arabic = want === "ar");
  if (arabic) { document.documentElement.lang = "ar"; document.documentElement.dir = "rtl"; }

  function change(node) {
    if (node.nodeType === 3) {
      if (!node.data.trim() || node.parentElement?.closest(KEEP)) return;
      const t = say(node.data); if (t !== node.data) node.data = t;
    } else if (node.nodeType === 1 && !node.matches(KEEP)) {
      for (const a of LABELS) if (node.hasAttribute(a)) { const old = node.getAttribute(a), t = say(old); if (t !== old) node.setAttribute(a, t); }
      node.childNodes.forEach(change);
    }
  }
  function start() {
    const place = document.querySelector("[data-language]") || document.querySelector("header nav") || document.querySelector("header") || document.body, b = document.createElement("button");
    b.type = "button"; b.className = "language"; b.lang = arabic ? "en" : "ar"; b.textContent = arabic ? "English" : "العربية"; b.dataset.raw = "";
    b.onclick = () => { const next = arabic ? "en" : "ar"; try { localStorage.setItem("language", next); } catch { /* private window */ } const u = new URL(location.href); u.searchParams.delete("lang"); if (new URLSearchParams(location.search).has("lang") || location.protocol === "file:") u.searchParams.set("lang", next); u.href === location.href ? location.reload() : location.assign(u); };
    place.append(b);
    if (!arabic) return;
    const land = new Intl.DisplayNames(["ar"], { type: "region" });
    for (const o of document.querySelectorAll("option")) if (/^[A-Z]{2}$/.test(o.value) && !(one(o.textContent) in words)) try { words[one(o.textContent)] = land.of(o.value); } catch { /* not a country */ }
    document.title = say(document.title); change(document.body);
    new MutationObserver((list) => { for (const m of list) { if (m.type === "characterData") change(m.target); else if (m.type === "attributes") { if (!m.target.closest(KEEP)) { const old = m.target.getAttribute(m.attributeName); if (old) { const t = say(old); if (t !== old) m.target.setAttribute(m.attributeName, t); } } } else m.addedNodes.forEach(change); } })
      .observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: LABELS });
  }
  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", start) : start();
})(typeof window === "undefined" ? globalThis : window);
