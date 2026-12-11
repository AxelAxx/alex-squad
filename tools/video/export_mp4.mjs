// Render video/index.html to an MP4: every frame is a screenshot of the page at an exact time,
// and the soundtrack is the page's own audio graph rendered offline.
//
//   node tools/video/export_mp4.mjs --ffmpeg <path> [--chrome <path>] [--lang es|en] [--out dist/xr-squad-explainer.mp4]
//   node tools/video/export_mp4.mjs --ffmpeg <path> --page skills.html --width 1920 --height 1080 --total 46 --crf 20 --out dist/unity-squad-skills.mp4
//
// --page is a file in video/; --total must equal the TOTAL constant of that page.
//
// Needs Node 22+ (built-in WebSocket), Chrome or Edge, and an ffmpeg with libx264 and aac.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { readFile, writeFile, mkdtemp, mkdir, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");
const FFMPEG = arg("ffmpeg", "ffmpeg");
const CHROME = arg("chrome", "C:/Program Files/Google/Chrome/Application/chrome.exe");
const LANG = arg("lang", "es");
const OUT = path.resolve(ROOT, arg("out", "dist/xr-squad-explainer.mp4"));
const PAGE = arg("page", "index.html"), CRF = arg("crf", "16");
const WIDTH = +arg("width", 1080), HEIGHT = +arg("height", 1080), TOTAL = +arg("total", 60);
const FPS = 30, HOLD = 1, RATE = 44100, LEAD = 0.08;   // LEAD: the page schedules audio 80 ms ahead

// ---- static server for video/ ----------------------------------------------
const TYPES = { ".html": "text/html; charset=utf-8", ".png": "image/png" };
const server = createServer(async (req, res) => {
  const rel = decodeURIComponent(new URL(req.url, "http://x").pathname).replace(/^\/+/, "") || "index.html";
  const file = path.join(ROOT, "video", rel);
  if (!file.startsWith(path.join(ROOT, "video"))) { res.writeHead(403).end(); return; }
  let body; try { body = await readFile(file); } catch { res.writeHead(404).end(); return; }
  res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" }).end(body);
});
await new Promise(r => server.listen(0, "127.0.0.1", r));
const url = `http://127.0.0.1:${server.address().port}/${PAGE}`;

// ---- headless browser over the DevTools protocol ----------------------------
const profile = await mkdtemp(path.join(tmpdir(), "xr-squad-export-"));
const chrome = spawn(CHROME, ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--hide-scrollbars",
  "--force-device-scale-factor=1", `--window-size=${WIDTH},${HEIGHT}`, "--no-first-run", "--mute-audio", "about:blank"], { stdio: ["ignore", "ignore", "pipe"] });
const wsUrl = await new Promise((resolve, reject) => {
  let buf = ""; chrome.stderr.on("data", d => { buf += d; const m = buf.match(/DevTools listening on (ws:\/\/\S+)/); if (m) resolve(m[1]); });
  chrome.on("exit", c => reject(new Error("browser exited early: " + c))); setTimeout(() => reject(new Error("browser did not start")), 20000);
});
const ws = new WebSocket(wsUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; });
let seq = 0; const waiting = new Map(), events = [];
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiting.has(d.id)) { const [ok, no] = waiting.get(d.id); waiting.delete(d.id); d.error ? no(new Error(d.error.message)) : ok(d.result); } else events.push(d); };
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { const id = ++seq; waiting.set(id, [ok, no]); ws.send(JSON.stringify({ id, method, params, sessionId })); });
const { targetId } = await send("Target.createTarget", { url: "about:blank" });
const { sessionId } = await send("Target.attachToTarget", { targetId, flatten: true });
const cdp = (m, p) => send(m, p, sessionId);
const js = async (expression) => { const r = await cdp("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };

let ff;
try {
  await cdp("Emulation.setDeviceMetricsOverride", { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false });
  await cdp("Page.enable"); await cdp("Page.navigate", { url });
  await js(`new Promise(r => document.readyState === "complete" ? r() : addEventListener("load", r))`);
  const fonts = await js(`document.fonts.ready.then(() => Promise.all(["700 40px 'Barlow Condensed'", "italic 800 40px 'Barlow Condensed'", "500 20px Barlow", "500 18px 'JetBrains Mono'"].map(f => document.fonts.load(f)))).then(() => [...document.fonts].filter(f => f.status === "loaded").length)`);
  if (!fonts) throw new Error("web fonts did not load (no network?); the video would use fallback fonts");
  const pageTotal = await js(`TOTAL`);
  if (pageTotal !== TOTAL) throw new Error(`--total is ${TOTAL} but ${PAGE} runs for ${pageTotal} s`);
  await js(`(() => { ${LANG === "en" ? 'document.getElementById("lang-en")?.click();' : ""} document.body.classList.add("rec"); dispatchEvent(new Event("resize")); document.getElementById("scrub").step = "any"; })()`);
  const box = await js(`(() => { const r = document.querySelector(".stage").getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); })()`);
  if (box.join() !== [0, 0, WIDTH, HEIGHT].join()) throw new Error(`stage is not ${WIDTH} x ${HEIGHT} px at the origin: ${box}`);

  // ---- soundtrack: the page's own scheduler, rendered by an OfflineAudioContext
  const pcm = await js(`(async () => {
    const len = ${TOTAL + HOLD}, off = new OfflineAudioContext(1, ${RATE} * (len + 1), ${RATE}), Real = window.AudioContext;
    off.resume = () => Promise.resolve(); window.AudioContext = function () { return off; };
    Snd.start(0); window.AudioContext = Real;
    const d = (await off.startRendering()).getChannelData(0), skip = Math.round(${LEAD} * ${RATE}), n = ${RATE} * len, out = new Int16Array(n);
    let peak = 0; for (let i = 0; i < n; i++) { const v = d[i + skip] || 0; if (Math.abs(v) > peak) peak = Math.abs(v); }
    const k = peak > .89 ? .89 / peak : 1;
    for (let i = 0; i < n; i++) out[i] = Math.max(-1, Math.min(1, (d[i + skip] || 0) * k)) * 32767;
    const b = new Uint8Array(out.buffer); let s = ""; for (let i = 0; i < b.length; i += 32768) s += String.fromCharCode.apply(null, b.subarray(i, i + 32768));
    return JSON.stringify({ peak, b64: btoa(s) });
  })()`).then(JSON.parse);
  const data = Buffer.from(pcm.b64, "base64"), head = Buffer.alloc(44);
  head.write("RIFF", 0); head.writeUInt32LE(36 + data.length, 4); head.write("WAVEfmt ", 8); head.writeUInt32LE(16, 16); head.writeUInt16LE(1, 20); head.writeUInt16LE(1, 22);
  head.writeUInt32LE(RATE, 24); head.writeUInt32LE(RATE * 2, 28); head.writeUInt16LE(2, 32); head.writeUInt16LE(16, 34); head.write("data", 36); head.writeUInt32LE(data.length, 40);
  const wav = path.join(profile, "audio.wav"); await writeFile(wav, Buffer.concat([head, data]));
  console.log(`audio: ${(data.length / 2 / RATE).toFixed(1)} s, peak ${pcm.peak.toFixed(2)}`);

  // ---- frames straight into the encoder -------------------------------------
  await mkdir(path.dirname(OUT), { recursive: true });
  ff = spawn(FFMPEG, ["-y", "-hide_banner", "-loglevel", "error", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "png", "-i", "-", "-i", wav,
    "-c:v", "libx264", "-preset", "medium", "-crf", CRF, "-pix_fmt", "yuv420p", "-r", String(FPS), "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", String(RATE), "-c:a", "aac", "-b:a", "192k",   // -16 LUFS, the usual level for social video
    "-t", String(TOTAL + HOLD), "-movflags", "+faststart", OUT], { stdio: ["pipe", "inherit", "inherit"] });
  const done = new Promise((r, j) => ff.on("exit", c => c === 0 ? r() : j(new Error("ffmpeg exited with " + c))));
  const frames = (TOTAL + HOLD) * FPS, started = Date.now();
  for (let i = 0; i < frames; i++) {
    const t = Math.min(TOTAL, i / FPS);
    await js(`new Promise(r => { const s = document.getElementById("scrub"); s.value = ${t}; s.dispatchEvent(new Event("input")); requestAnimationFrame(() => requestAnimationFrame(r)); })`);
    const shot = await cdp("Page.captureScreenshot", { format: "png", clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT, scale: 1 }, optimizeForSpeed: true });
    if (!ff.stdin.write(Buffer.from(shot.data, "base64"))) await new Promise(r => ff.stdin.once("drain", r));
    if (i % 150 === 0) console.log(`frame ${i}/${frames} (${((Date.now() - started) / 1000).toFixed(0)} s)`);
  }
  ff.stdin.end(); await done;
  console.log("wrote " + OUT);
} finally {
  try { ws.close(); } catch {}
  chrome.kill(); server.close();
  await new Promise(r => setTimeout(r, 500));
  await rm(profile, { recursive: true, force: true }).catch(() => {});
}
