// Render slide HTML files to PNG with headless Chromium.
// Usage: node render.mjs jobs.json   where jobs.json = [{"html": "...", "png": "..."}, ...]
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const jobs = JSON.parse(readFileSync(process.argv[2], "utf8"));
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1.5 });
for (const job of jobs) {
  await page.goto(pathToFileURL(job.html).href);
  await page.waitForFunction(() => window.__slideReady === true, null, { timeout: 20000 });
  const overflow = await page.evaluate(() => {
    const b = document.querySelector(".body");
    return b ? b.scrollHeight > b.clientHeight + 2 : false;
  });
  if (overflow) console.error(`WARNING: content overflows the slide: ${job.html}`);
  await page.screenshot({ path: job.png });
}
await browser.close();
