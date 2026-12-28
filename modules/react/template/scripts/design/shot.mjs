// A screenshot of one design board in one state, at the board's own size, to look at instead of its code.
// Usage: node scripts/design/shot.mjs <Board> [prop=option ...] [--click <visible text> ...] [--out <dir>]
//   npm run design:shot -- SignIn step=waiting
//   npm run design:shot -- Main --click Фільтр          (allow-non-english)
import { chromium } from '@playwright/test';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { parseArgs } from 'node:util';
import { designDir, findBoard, readCanvas } from './boards.mjs';
import { serveDesign } from './serve.mjs';

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { click: { type: 'string', multiple: true, default: [] }, out: { type: 'string', default: '.design-shots' } },
});
const [name, ...pairs] = positionals;
const board = findBoard(readCanvas(designDir()), name ?? '');
const chosen = Object.fromEntries(pairs.map((pair) => pair.split('=')));

function shotName() {
  const parts = [board.file.replace('.dc.html', ''), ...Object.values(chosen)];
  if (values.click.length > 0) parts.push(`click-${values.click.length}`);
  return `${parts.join('-').replace(/[^\p{L}\p{N}_-]+/gu, '_')}.png`;
}

const server = await serveDesign(0);
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ viewport: { width: board.w, height: board.h } });
  const query = new URLSearchParams(chosen).toString();
  await page.goto(`http://127.0.0.1:${server.address().port}/${board.file}${query ? `?${query}` : ''}`);
  await page.waitForLoadState('networkidle');
  for (const text of values.click) {
    await page.getByText(text, { exact: true }).first().click();
    await page.waitForTimeout(400);
  }
  mkdirSync(values.out, { recursive: true });
  const file = path.resolve(values.out, shotName());
  await page.screenshot({ path: file, fullPage: board.expand === 'fill' });
  console.log(file);
} finally {
  await browser.close();
  server.close();
}
