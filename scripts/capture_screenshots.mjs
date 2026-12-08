/**
 * Capture running UI screenshots into docs/screenshots/.
 * Run from frontend/: node ../scripts/capture_screenshots.mjs
 */
import { chromium } from "../frontend/node_modules/@playwright/test/index.js";
import { mkdir } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const BASE = process.env.APP_URL || "http://localhost:3000";
const OUT = path.resolve(__dirname, "../docs/screenshots");

async function main() {
  await mkdir(OUT, { recursive: true });
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 900 } });
  await page.goto(`${BASE}/login`);
  await page.fill('input[type="email"]', "manager@eurotrans.example");
  await page.fill('input[type="password"]', "ChangeMeUser123!");
  await page.click('button[type="submit"]');
  await page.waitForTimeout(2000);
  for (const [route, file] of [
    ["/dashboard", "dashboard.png"],
    ["/builder", "agent-builder.png"],
    ["/marketplace", "marketplace.png"],
    ["/workflows", "workflow-editor.png"],
    ["/conversations", "conversations.png"],
    ["/knowledge", "knowledge.png"],
  ]) {
    await page.goto(`${BASE}${route}`);
    await page.screenshot({ path: path.join(OUT, file), fullPage: true });
  }
  await page.goto(`${BASE}/login`);
  await page.fill('input[type="email"]', "reviewer@eurotrans.example");
  await page.fill('input[type="password"]', "ChangeMeReviewer123!");
  await page.click('button[type="submit"]');
  await page.waitForTimeout(1500);
  await page.goto(`${BASE}/approvals`);
  await page.screenshot({ path: path.join(OUT, "approvals.png"), fullPage: true });
  await page.goto(`${BASE}/login`);
  await page.screenshot({ path: path.join(OUT, "login.png"), fullPage: true });
  await browser.close();
  console.log(`Screenshots written to ${OUT}`);
}

main().catch((error) => {
  console.error(error);
  process.exit(1);
});
