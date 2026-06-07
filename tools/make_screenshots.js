const { chromium } = require('playwright');
const path = require('path');

const root = path.resolve(__dirname, '..');
const out = path.join(root, 'images');
const base = process.env.EXOSALES_URL || 'http://127.0.0.1:8097';

(async () => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 950 } });

  await page.goto(base, { waitUntil: 'networkidle' });
  await page.screenshot({ path: path.join(out, 'landing-desktop.png'), fullPage: false });

  await page.goto(`${base}/demo`, { waitUntil: 'networkidle' });
  await page.screenshot({ path: path.join(out, 'demo-before.png'), fullPage: false });

  await page.click('button[type="submit"]');
  await page.waitForSelector('.result-card', { timeout: 10000 });
  await page.screenshot({ path: path.join(out, 'demo-result.png'), fullPage: false });

  await page.setViewportSize({ width: 390, height: 900 });
  await page.goto(base, { waitUntil: 'networkidle' });
  await page.screenshot({ path: path.join(out, 'landing-mobile.png'), fullPage: false });

  await browser.close();
})();
