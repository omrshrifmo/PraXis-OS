import { chromium } from 'playwright';
import axeCore from 'axe-core';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const URL = process.env.PRAXIS_URL || 'http://127.0.0.1:8420/';

function loadSessionToken() {
  if (process.env.PRAXIS_SESSION_TOKEN) return process.env.PRAXIS_SESSION_TOKEN.trim();
  const cfgDir = process.env.PRAXIS_CONFIG_DIR || path.join(os.homedir(), '.config', 'praxis');
  const tokPath = path.join(cfgDir, 'session.token');
  if (fs.existsSync(tokPath)) return fs.readFileSync(tokPath, 'utf-8').trim();
  return '';
}

async function main() {
  const browser = await chromium.launch({
    executablePath: '/usr/bin/chromium',
    headless: true,
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'],
  });

  const consoleErrors = [];
  const pageErrors = [];

  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const tok = loadSessionToken();
    if (tok) {
      await context.addCookies([{ name: 'praxis_session', value: tok, url: URL }]);
    }
    const page = await context.newPage();

    page.on('console', (msg) => {
      if (msg.type() === 'error') consoleErrors.push(msg.text());
    });
    page.on('pageerror', (err) => {
      pageErrors.push(String(err));
    });

    await page.goto(URL, { waitUntil: 'networkidle', timeout: 15000 });
    await page.waitForSelector('[data-testid="kernel-pulse-footer"]', { timeout: 10000 });

    // 1. Assert inline SVG BrandMark present and zero <img> tags
    const counts = await page.evaluate(() => ({
      svgs: document.querySelectorAll('svg[aria-label="PraXis OS"]').length,
      imgs: document.querySelectorAll('img').length,
      theme: document.documentElement.getAttribute('data-theme'),
      dir: document.documentElement.getAttribute('dir'),
    }));
    if (counts.svgs < 1 || counts.imgs !== 0) {
      throw new Error(`BrandMark or image defect: ${JSON.stringify(counts)}`);
    }

    // Inject axe-core into page
    await page.addScriptTag({ content: axeCore.source });

    // Audit Onyx Dark (default)
    const axeOnyx = await page.evaluate(async () => {
      const res = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] },
      });
      return res.violations.filter((v) => v.impact === 'critical' || v.impact === 'serious');
    });
    if (axeOnyx.length > 0) {
      throw new Error(`WCAG AA violations in onyx-dark: ${JSON.stringify(axeOnyx)}`);
    }

    // Verify Focus Mode calm product navigation, then expand sidebar for Companies & Brands
    await page.getByRole('button', { name: /My Products/i }).click();
    await page.waitForTimeout(250);
    await page.getByTestId('focus-mode-toggle').click();
    await page.waitForTimeout(150);
    await page.getByRole('button', { name: /Companies & Brands/i }).click();
    await page.waitForTimeout(250);

    // Enable Pro Mode to verify all L1/L2/L3 & subsystem routes mount cleanly
    await page.getByRole('button', { name: /Pro Mode/i }).click();
    await page.waitForTimeout(150);

    // Navigate through L1, L2, L3 & Phase 5 subsystem views to confirm lazy chunks mount cleanly
    for (const navLabel of [
      'Projects',
      'Architecture Canvas',
      'Hardware Studio',
      'Workflows & Gantt',
      'Agent Swarm',
      'Tool Hub',
      'AI Inference Hub',
      'Integrations & MCP',
      'Knowledge & Memory',
      'Mind Compute',
      'Genesis Studio',
      'Aegis Ops',
      'Remote Fleet',
      'Gates',
    ]) {
      await page.getByRole('button', { name: new RegExp(navLabel, 'i') }).click();
      await page.waitForTimeout(250);
    }

    // Check Tool Hub -> Peer Coding Engines tab
    await page.getByRole('button', { name: /Tool Hub/i }).click();
    await page.getByRole('button', { name: /Peer Coding Engines/i }).click();
    await page.waitForSelector('text=hermes', { timeout: 5000 });

    // Switch back to Focus Mode (closes ProInspectorDrawer) before testing Factory Floor + RTL
    await page.getByRole('button', { name: 'Focus', exact: true }).click();
    await page.waitForTimeout(200);

    // Back to Factory Floor and test Daylight Light theme + WCAG AA
    await page.getByRole('button', { name: /Factory Floor/i }).click();
    await page.selectOption('[data-testid="theme-select"]', 'daylight-light');
    await page.waitForTimeout(500);
    const axeLight = await page.evaluate(async () => {
      const res = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] },
      });
      return res.violations.filter((v) => v.impact === 'critical' || v.impact === 'serious');
    });
    if (axeLight.length > 0) {
      throw new Error(`WCAG AA violations in daylight-light: ${JSON.stringify(axeLight)}`);
    }

    // Test ar-EG RTL mirroring + WCAG AA
    await page.selectOption('[data-testid="theme-select"]', 'onyx-dark');
    await page.click('[data-testid="locale-toggle"]');
    await page.waitForTimeout(250);
    const rtlState = await page.evaluate(() => {
      const aside = document.querySelector('aside');
      const rect = aside ? aside.getBoundingClientRect() : null;
      return {
        dir: document.documentElement.getAttribute('dir'),
        lang: document.documentElement.getAttribute('lang'),
        railLeft: rect ? rect.left : -1,
      };
    });
    if (rtlState.dir !== 'rtl' || rtlState.lang !== 'ar-EG' || rtlState.railLeft < 1000) {
      throw new Error(`RTL mirror check failed: ${JSON.stringify(rtlState)}`);
    }
    const axeRtl = await page.evaluate(async () => {
      const res = await window.axe.run(document, {
        runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] },
      });
      return res.violations.filter((v) => v.impact === 'critical' || v.impact === 'serious');
    });
    if (axeRtl.length > 0) {
      throw new Error(`WCAG AA violations in ar-EG RTL: ${JSON.stringify(axeRtl)}`);
    }

    if (consoleErrors.length > 0 || pageErrors.length > 0) {
      throw new Error(`Runtime errors! console=${JSON.stringify(consoleErrors)} page=${JSON.stringify(pageErrors)}`);
    }

    console.log(
      `PASS: Playwright E2E + axe-core WCAG AA across onyx-dark, daylight-light, ar-EG RTL (0 console errors, 0 serious/critical WCAG violations, railLeft RTL=${rtlState.railLeft}px).`,
    );
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
