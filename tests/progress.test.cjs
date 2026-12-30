const { test } = require("node:test");
const assert = require("node:assert/strict");
const readProgress = require("../assets/course.js");

const modes = new Map([["tf01", ["", "Local verified"]], ["tf09", ["", "Simulated"]]]);
const entry = { done: false, lab: "Simulated", notes: "Mocked only" };
const backup = { version: 1, theme: "dark", entries: { tf09: entry } };

test("intensive order sorts by week, keeps same-week prerequisites, and skips optional lessons", () => {
  const lessons = [["tf01", "5"], ["tf09", "7"], ["tf04", "5"], ["tf17", "+"], ["tf18", "8"]]
    .map(([id, week]) => ({ id, dataset: { week } }));
  assert.deepEqual(readProgress.studyOrder(lessons, "full"), lessons);
  assert.deepEqual(readProgress.studyOrder(lessons, "intensive").map(a => a.id),
    ["tf01", "tf04", "tf09", "tf18"]);
});

test("backup round trips without gaining fields or evidence", () => {
  assert.deepEqual(readProgress(JSON.parse(JSON.stringify(backup)), modes), backup);
  assert.deepEqual(readProgress({ ...backup, entries: { tf09: { ...entry, unsafe: true } } }, modes), backup);
});

test("reject corrupt, oversized, future and wrong-course entries", () => {
  for (const data of [null, { ...backup, version: 2 }, { ...backup, entries: [] },
    { ...backup, theme: "custom" },
    { ...backup, entries: { tf99: entry } },
    { ...backup, entries: { tf09: { ...entry, lab: "Local verified" } } },
    { ...backup, entries: { tf09: { ...entry, done: "false" } } },
    { ...backup, entries: { tf09: { ...entry, notes: "x".repeat(4001) } } },
    JSON.parse('{"version":1,"theme":"","entries":{"__proto__":{}}}'),
  ]) assert.throws(() => readProgress(data, modes));
});
