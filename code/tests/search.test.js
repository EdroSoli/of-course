const test = require("node:test"), assert = require("node:assert"), Search = require("../search.js");
const c = (t, more = {}) => ({ t, u: "https://example.org/" + t, p: "MIT", s: "", l: "en", c: "free", o: ["Engineering"], ...more });
const names = (list) => list.map((x) => x.t);

test("the exact title comes first", () => assert.deepEqual(names(Search.find(Search.prepare([c("Deep learning for robots"), c("Machine learning"), c("Learning about machines")]), "machine learning")).slice(0, 1), ["Machine learning"]));
test("all words must be there", () => assert.deepEqual(names(Search.find(Search.prepare([c("Roman history"), c("Roman art")]), "roman history")), ["Roman history"]));
test("a whole word is better than the start of a word", () => assert.deepEqual(names(Search.find(Search.prepare([c("Romantic poetry"), c("Roman law")]), "roman")), ["Roman law", "Romantic poetry"]));
test("Arabic, accents and capital letters", () => {
  const list = Search.prepare([c("إدارة الأعمال", { l: "ar" }), c("Économie")]);
  assert.equal(Search.find(list, "ادارة").length, 1); assert.equal(Search.find(list, "ECONOMIE").length, 1);
});
test("filters", () => {
  const list = Search.prepare([c("A", { h: 3, z: true }), c("B", { h: 30, c: "paid" }), c("C", { r: "CC BY" }), c("D", { l: "it", o: ["Health"] })]), f = (x) => names(Search.find(list, "", x));
  assert.deepEqual(f({ time: "5" }), ["A"]); assert.deepEqual(f({ time: "999" }), ["B"]); assert.deepEqual(f({ price: "paid" }), ["B"]); assert.deepEqual(f({ reuse: true }), ["C"]); assert.deepEqual(f({ shelf: "Health", lang: "it" }), ["D"]); assert.deepEqual(f({ cert: true }), ["A"]);
});
test("looking around mixes the platforms", () => assert.deepEqual(names(Search.mix([c("1"), c("2"), c("3"), c("Y", { p: "Yale" })])), ["1", "Y", "2", "3"]));
test("a search in other places is a safe address", () => { for (const [, url] of Search.outside("c++ & <b>")) { assert.match(url, /^https:\/\//); assert.ok(!/[<> ]/.test(url)); } });

test("the day you finish", () => { assert.equal(Search.finish(12, 3, "2026-12-23"), "2027-01-20"); assert.equal(Search.finish(1, 7, "2026-12-23"), "2026-12-24"); assert.equal(Search.finish(0, 3, "2026-12-23"), null); assert.equal(Search.finish(10, 0, "2026-12-23"), null); });
