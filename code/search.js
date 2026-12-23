// The search. Works in the browser and in the tests.
(function (root) {
  const flat = (s) => String(s ?? "").normalize("NFKD").replace(/[\u0300-\u036f\u064b-\u065f]/g, "").replace(/[إأآ]/g, "ا").toLowerCase().replace(/[^\p{L}\p{N}+#]+/gu, " ").trim();
  // People write a short word, courses use a long one. Both ways count.
  const SAME = { ai: ["artificial intelligence", "machine learning"], ml: ["machine learning"], js: ["javascript"], excel: ["spreadsheet"], coding: ["programming"], programming: ["coding", "programmazione"], psychology: ["psychological"], robotics: ["robot"], robots: ["robot"], maths: ["mathematics", "math"], math: ["mathematics"], history: ["historical"], law: ["legal"], photography: ["photo"], money: ["finance"], cooking: ["cook", "food"], "c++": ["cpp"] };
  const SMALL = new Set("a an the of to in for and or with i want learn about course courses how me my on".split(" "));

  function prepare(courses) {
    for (const c of courses) { c.a = ` ${flat(c.t)} `; c.b = ` ${flat([c.s, c.p, ...c.o].join(" "))} `; }
    return courses;
  }
  function wishes(text) {
    const all = flat(text).split(" ").filter(Boolean), words = all.filter((w) => !SMALL.has(w));
    return (words.length ? words : all).slice(0, 8);
  }
  // Start of a word: "photo" finds "photography". Title 5, the exact word 8, school or subject 2.
  function points(c, word) {
    const at = (text, w) => text.includes(` ${w}`), best = (w, less) => (c.a.includes(` ${w} `) ? 8 : at(c.a, w) && w.length > 2 ? 3.5 : c.b.includes(` ${w} `) || (w.length > 3 && at(c.b, w)) ? 2 : 0) * less;
    return Math.max(best(word, 1), ...(SAME[word] || []).map((w) => best(w, 0.7)));
  }
  const fits = (c, f) => (!f.shelf || c.o.includes(f.shelf)) && (!f.price || c.c === f.price) && (!f.lang || c.l === f.lang) && (!f.platform || c.p === f.platform) && (!f.level || c.v === f.level) && (!f.cert || c.z) && (!f.reuse || c.r) && (!f.time || (c.h && (f.time === "999" ? c.h > 20 : c.h <= +f.time)));

  function find(courses, text, filter = {}) {
    const words = wishes(text), phrase = flat(text), out = [];
    for (const c of courses) {
      if (!fits(c, filter)) continue;
      let sum = 0, all = true;
      for (const w of words) { const p = points(c, w); if (!p) { all = false; break; } sum += p; }
      if (!all) continue;
      if (words.length > 1 && c.a.includes(` ${phrase} `)) sum += 10;
      if (words.length && c.a.trim() === phrase) sum += 10;
      out.push([sum + (c.f === "Chosen by hand" ? (words.length ? 3 : 50) : 0) + (c.c === "free" ? 0.5 : 0) + (c.z ? 0.3 : 0) + Math.max(0, (c.y || 0) - 2000) / 100, c]);
    }
    return out.sort((x, y) => y[0] - x[0]).map(([, c]) => c);
  }
  // When you only look around, do not show forty courses of the same platform.
  function mix(list) {
    const groups = new Map();
    for (const c of list) groups.set(c.p, [...(groups.get(c.p) || []), c]);
    const rows = [...groups.values()].sort((a, b) => b.length - a.length), out = [];
    for (let i = 0; out.length < list.length; i++) for (const g of rows) if (g[i]) out.push(g[i]);
    return out;
  }
  const OUTSIDE = { Coursera: "https://www.coursera.org/search?query=", edX: "https://www.edx.org/search?q=", Udemy: "https://www.udemy.com/courses/search/?q=", YouTube: "https://www.youtube.com/results?search_query=", "Khan Academy": "https://www.khanacademy.org/search?page_search_query=", "Class Central": "https://www.classcentral.com/search?q=" };
  const outside = (text) => Object.entries(OUTSIDE).map(([name, url]) => [name, url + encodeURIComponent(text.trim() + (name === "YouTube" ? " full course" : ""))]);
  // When do you finish? hours of the course, hours each week.
  const finish = (hours, week, today) => (hours > 0 && week > 0 ? new Date(Date.parse(today + "T00:00Z") + Math.ceil((hours / week) * 7) * 864e5).toISOString().slice(0, 10) : null);
  root.Search = { finish, flat, prepare, wishes, find, mix, outside };
  if (typeof module !== "undefined") module.exports = root.Search;
})(typeof window === "undefined" ? {} : window);
