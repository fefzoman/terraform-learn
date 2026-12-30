const assert = require("node:assert/strict");
const { spawn } = require("node:child_process");
const { mkdtempSync, readFileSync, rmSync } = require("node:fs");
const { tmpdir } = require("node:os");
const { join } = require("node:path");
const { pathToFileURL } = require("node:url");
const { once } = require("node:events");
const { setTimeout: pause } = require("node:timers/promises");

async function run() {
  const profile = mkdtempSync(join(tmpdir(), "terraform-reader-"));
  const chrome = spawn(process.env.CHROME_BIN || "chromium", [
    "--headless=new", "--remote-debugging-port=0", "--disable-background-networking",
    "--no-first-run", "--user-data-dir=" + profile, "about:blank",
  ], { stdio: "ignore" });
  const exited = once(chrome, "exit");
  exited.catch(() => {});
  let ws;
  try {
    await once(chrome, "spawn");
    let port;
    for (let i = 0; !port && i < 100; i++) {
      try { port = readFileSync(join(profile, "DevToolsActivePort"), "utf8").split("\n")[0]; }
      catch { await pause(100); }
    }
    assert(port, "Chrome did not open its disposable debugging port");
    const tabs = await (await fetch("http://127.0.0.1:" + port + "/json")).json();
    ws = new WebSocket(tabs.find(tab => tab.type === "page").webSocketDebuggerUrl);
    await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
    const pending = new Map();
    let id = 0;
    ws.onmessage = ({ data }) => {
      const reply = JSON.parse(data);
      if (pending.has(reply.id)) {
        pending.get(reply.id)(reply);
        pending.delete(reply.id);
      }
    };
    const cdp = (method, params = {}) => new Promise((resolve, reject) => {
      const request = ++id;
      const deadline = setTimeout(() => reject(Error(method + " timed out")), 5000);
      pending.set(request, ({ result, error }) => {
        clearTimeout(deadline);
        error ? reject(Error(error.message)) : resolve(result);
      });
      ws.send(JSON.stringify({ id: request, method, params }));
    });
    const js = async expression => {
      const reply = await cdp("Runtime.evaluate", { expression, returnByValue: true });
      assert(!reply.exceptionDetails, JSON.stringify(reply.exceptionDetails));
      return reply.result.value;
    };
    const page = pathToFileURL(join(__dirname, "..", "index.html")).href;
    const navigate = async (hash = "") => { await cdp("Page.navigate", { url: page + hash }); await pause(400); };
    const el = selector => "document.querySelector(" + JSON.stringify(selector) + ")";
    const click = async selector => { await js(el(selector) + ".click()"); await pause(70); };
    async function press(key, windowsVirtualKeyCode) {
      for (const type of ["keyDown", "keyUp"])
        await cdp("Input.dispatchKeyEvent", { type, key, code: key, windowsVirtualKeyCode });
      await pause(70);
    }
    for (const width of [1440, 390]) {
      await cdp("Emulation.setDeviceMetricsOverride", { width, height: 900, deviceScaleFactor: 1, mobile: width < 500 });
      await navigate();
      await js("localStorage.clear()");
      await cdp("Page.reload");
      await pause(400);
      assert.equal(await js("document.documentElement.dataset.theme"), "light");
      await js(el(".primary") + ".focus()");
      await press("Enter", 13);
      assert.equal(await js("location.hash"), "#tf01");
      assert.equal(await js('document.activeElement.closest("article").id'), "tf01");
      assert.equal(await js(el("#contents") + ".open"), width > 500);
      assert(await js("document.documentElement.scrollWidth <= document.documentElement.clientWidth"));
      await click("#theme");
      assert.equal(await js("document.documentElement.dataset.theme"), "dark");
      await js(el(".mast a") + ".focus()");
      await press("Tab", 9);
      assert.equal(await js("document.activeElement.id"), "study-route");
      await js(el("#study-route") + '.value="intensive"; ' + el("#study-route") + '.dispatchEvent(new Event("change"))');
      await click(".mast a");
      const entries = Object.fromEntries(Array.from({ length: 16 }, (_, i) =>
        ["tf" + String(i + 1).padStart(2, "0"), { done: true, lab: "", notes: "older backup" }]));
      await click("#backups summary");
      await js(el("#backup-text") + ".value=" + JSON.stringify(JSON.stringify({ version: 1, theme: "dark", entries })));
      await click("#import");
      assert.equal(await js(el("#resume") + ".hash"), "#tf18-lab");
      await cdp("Page.reload"); await pause(400);
      assert.equal(await js(el("#study-route") + ".value"), "intensive");
      assert.equal(await js(el("#resume") + ".hash"), "#tf18-lab");
      await click("#resume");
      assert.equal(await js("document.activeElement.id"), "tf18-lab");
      assert.equal(await js(el("#tf18 .sequence a") + ".hash"), "#tf16");
      await navigate("#tf17-lab");
      assert.equal(await js(el("#tf17") + ".getClientRects().length"), 1);
      await navigate("#tf16");
      assert.equal(await js(el("#tf16 .sequence a:last-child") + ".hash"), "#tf18");
      await js(el("#study-route") + '.value="full"; ' + el("#study-route") + '.dispatchEvent(new Event("change"))');
      assert.equal(await js(el("#tf16 .sequence a:last-child") + ".hash"), "#tf17");
      console.log("PASS Chrome file reader at " + width + "px");
    }
  } finally {
    ws?.close();
    chrome.kill();
    await exited.catch(() => {});
    rmSync(profile, { recursive: true, force: true, maxRetries: 5 });
  }
}
run().catch(error => { console.error(error); process.exitCode = 1; });
