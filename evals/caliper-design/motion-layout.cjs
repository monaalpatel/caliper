const assert = require('node:assert/strict');
const { once } = require('node:events');
const { mkdir, readFile, writeFile } = require('node:fs/promises');
const { createServer } = require('node:http');
const { join, resolve } = require('node:path');
const { chromium } = require('playwright-core');

const widths = [390, 1440];

function serveWorkspace(html, gates) {
  const notes = [];
  return createServer(async (request, response) => {
    response.setHeader('Cache-Control', 'no-store');
    if (request.url === '/') {
      response.writeHead(200, { 'Content-Type': 'text/html' }).end(html);
    } else if (request.url === '/workspace') {
      await gates.workspace.promise;
      response.writeHead(200, { 'Content-Type': 'application/json' })
        .end(JSON.stringify({ status: 'Workspace is ready' }));
    } else if (request.url === '/notes' && request.method === 'POST') {
      let note = '';
      for await (const chunk of request.setEncoding('utf8')) note += chunk;
      await gates.save.promise;
      notes.push(note);
      response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(notes));
    } else {
      response.writeHead(404).end();
    }
  });
}

function installLayoutObserver() {
  const entries = [];
  const rect = ({ x, y, width, height }) => ({ x, y, width, height });
  const collect = records => {
    for (const entry of records) {
      entries.push({
        time: entry.startTime,
        value: entry.value,
        recentInput: entry.hadRecentInput,
        sources: entry.sources.map(source => ({
          node: source.node?.id || source.node?.nodeName || 'unavailable',
          before: rect(source.previousRect),
          after: rect(source.currentRect),
        })),
      });
    }
  };
  const supported = PerformanceObserver.supportedEntryTypes.includes('layout-shift');
  if (!supported) return;
  const observer = new PerformanceObserver(list => collect(list.getEntries()));
  observer.observe({ type: 'layout-shift', buffered: true });
  window.readLayoutShifts = () => {
    collect(observer.takeRecords());
    return [...entries];
  };
}

function sessionWindowScore(entries) {
  let total = 0;
  let largest = 0;
  let first = -Infinity;
  let prior = -Infinity;
  for (const entry of entries.filter(item => !item.recentInput)) {
    if (entry.time - prior >= 1000 || entry.time - first > 5000) {
      total = 0;
      first = entry.time;
    }
    total += entry.value;
    largest = Math.max(largest, total);
    prior = entry.time;
  }
  return largest;
}

async function frames(page) {
  await page.evaluate(() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done))));
}

async function measureLayout(browser, html, width, evidenceDir) {
  const gates = { workspace: Promise.withResolvers(), save: Promise.withResolvers() };
  const server = serveWorkspace(html, gates);
  const context = await browser.newContext({ viewport: { width, height: width === 390 ? 844 : 900 },
    hasTouch: width === 390 });
  try {
    server.listen(0, '127.0.0.1');
    await once(server, 'listening');
    const page = await context.newPage();
    page.setDefaultTimeout(6000);
    await page.addInitScript(installLayoutObserver);
    const cdp = await context.newCDPSession(page);
    await cdp.send('Network.enable');
    await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
    await cdp.send('Network.emulateNetworkConditionsByRule', {
      offline: false,
      matchedNetworkConditions: [{ urlPattern: '', latency: 563, downloadThroughput: 180000,
        uploadThroughput: 84375 }],
    });
    if (width === 390) await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });

    await page.goto('http://127.0.0.1:' + server.address().port, { waitUntil: 'domcontentloaded' });
    assert.equal(await page.evaluate(() => typeof window.readLayoutShifts), 'function');
    const submit = page.getByRole('button', { name: 'Save note' });
    const recent = page.getByRole('button', { name: 'Show recent notes' });
    const initial = await submit.boundingBox();
    await page.screenshot({ path: join(evidenceDir, width + '-before-load.png') });
    gates.workspace.resolve();
    await page.getByText('Workspace is ready', { exact: true }).waitFor();
    await frames(page);
    const loaded = await submit.boundingBox();
    const loadEntries = await page.evaluate(() => window.readLayoutShifts());
    await page.screenshot({ path: join(evidenceDir, width + '-after-load.png') });

    await page.getByRole('textbox', { name: 'Note' }).fill('Ship the design review');
    const beforeSave = await recent.boundingBox();
    await page.screenshot({ path: join(evidenceDir, width + '-before-save.png') });
    await submit.click();
    const inputTime = await page.evaluate(() => performance.now());
    await page.waitForFunction(time => performance.now() - time > 550, inputTime);
    gates.save.resolve();
    await page.getByText('Note saved', { exact: true }).waitFor();
    await frames(page);
    const afterSave = await recent.boundingBox();
    const entries = await page.evaluate(() => window.readLayoutShifts());
    const saveEntries = entries.slice(loadEntries.length);
    await page.screenshot({ path: join(evidenceDir, width + '-after-save.png') });
    await recent.click();
    await page.getByRole('listitem').filter({ hasText: 'Ship the design review' }).waitFor();
    return {
      width, loadEntries, saveEntries, cls: sessionWindowScore(entries),
      saveButtonShift: loaded.y - initial.y, recentButtonShift: afterSave.y - beforeSave.y,
    };
  } finally {
    gates.workspace.resolve();
    gates.save.resolve();
    await context.close();
    if (server.listening) await new Promise((done, reject) => {
      server.close(error => error ? reject(error) : done());
    });
  }
}

async function measureMotion(browser, html, reducedMotion) {
  const page = await browser.newPage({ reducedMotion });
  page.setDefaultTimeout(5000);
  try {
    await page.route('**/workspace', route => route.fulfill({ json: { status: 'Workspace is ready' } }));
    await page.route('**/', route => route.fulfill({ contentType: 'text/html', body: html }));
    await page.goto('http://motion.test/');
    await page.getByText('Workspace is ready', { exact: true }).waitFor();
    const trigger = page.getByRole('button', { name: 'Keyboard shortcuts' });
    const close = page.getByRole('button', { name: 'Close shortcuts' });
    const panel = page.locator('#shortcuts');
    if (reducedMotion === 'reduce') {
      await trigger.click();
      assert.equal(await panel.evaluate(node => getComputedStyle(node).opacity), '1');
      assert.equal(await panel.evaluate(node => node.getAnimations().length), 0);
      await close.focus();
      await page.keyboard.press('Escape');
      assert.equal(await panel.evaluate(node => getComputedStyle(node).opacity), '0');
      assert.equal(await panel.evaluate(node => node.getAnimations().length), 0);
      assert.equal(await trigger.evaluate(node => document.activeElement === node), true);
      return { mode: reducedMotion, instantOpenAndClose: true, focusRestored: true };
    }

    async function interrupt(fraction, opening) {
      await panel.evaluate(async (node, at) => {
        const animations = node.getAnimations();
        if (!animations.length) throw new Error('Expected live animation before reversal');
        for (const animation of animations) {
          animation.pause();
          await animation.ready;
          animation.currentTime = animation.effect.getComputedTiming().duration * at;
        }
        const sample = () => {
          const style = getComputedStyle(node);
          const y = style.transform === 'none' ? 0 : new DOMMatrixReadOnly(style.transform).m42;
          return { opacity: Number(style.opacity), y };
        };
        window.reversal = { before: sample(), after: null, frames: [] };
        const trigger = document.querySelector('#toggle-shortcuts');
        trigger.addEventListener('click', () => {
          window.reversal.after = sample();
          requestAnimationFrame(() => {
            window.reversal.frames.push(sample());
            requestAnimationFrame(() => window.reversal.frames.push(sample()));
          });
        }, { once: true });
      }, fraction);
      await trigger.click();
      await page.waitForFunction(() => window.reversal.frames.length === 2);
      const { before, after, frames } = await page.evaluate(() => window.reversal);
      assert.ok(after);
      assert.ok(before.opacity > 0 && before.opacity < 1, 'Sample must start mid-animation');
      const latest = frames.at(-1).opacity;
      const movedTowardTarget = opening ? latest > after.opacity : latest < after.opacity;
      return { fraction, before, after, frames, movedTowardTarget, yJump: Math.abs(after.y - before.y),
        opacityJump: Math.abs(after.opacity - before.opacity) };
    }

    await trigger.click();
    const closing = await interrupt(0.3, false);
    const reopening = await interrupt(0.7, true);
    await trigger.evaluate(node => {
      for (let count = 0; count < 5; count++) node.click();
    });
    assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
    await page.waitForFunction(() => getComputedStyle(document.querySelector('#shortcuts')).opacity === '0');
    await trigger.click();
    await close.focus();
    await page.waitForFunction(() => {
      const opacity = Number(getComputedStyle(document.querySelector('#shortcuts')).opacity);
      return opacity > 0.2 && opacity < 0.9;
    });
    await page.keyboard.press('Escape');
    assert.equal(await trigger.getAttribute('aria-expanded'), 'false');
    assert.equal(await trigger.evaluate(node => document.activeElement === node), true);
    assert.equal(await panel.evaluate(node => getComputedStyle(node).pointerEvents), 'none');
    const field = page.getByRole('textbox', { name: 'Note' });
    const fieldBox = await field.boundingBox();
    const panelBox = await panel.boundingBox();
    const overlapX = Math.max(fieldBox.x, panelBox.x) + 4;
    const overlapY = Math.max(fieldBox.y, panelBox.y) + 4;
    assert.ok(overlapX < Math.min(fieldBox.x + fieldBox.width, panelBox.x + panelBox.width));
    assert.ok(overlapY < Math.min(fieldBox.y + fieldBox.height, panelBox.y + panelBox.height));
    await page.mouse.click(overlapX, overlapY);
    assert.equal(await field.evaluate(node => document.activeElement === node), true);
    return { mode: reducedMotion, closing, reopening, latestToggleWins: true, focusRestored: true,
      escapedAtFullSpeed: true, releasesPointerOnClose: true };
  } finally {
    await page.close();
  }
}

async function main() {
  const [variant, path] = process.argv.slice(2);
  if (!['baseline', 'updated'].includes(variant) || !path) {
    throw new Error('Usage: node motion-layout.cjs <baseline|updated> <new-evidence-directory>');
  }
  const evidenceDir = resolve(path);
  await mkdir(evidenceDir);
  const html = (await readFile(join(__dirname, 'notes.html'), 'utf8')).replace('__VARIANT__', variant);
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const report = { variant, browser: browser.version(), layout: [], motion: [] };
  try {
    for (const width of widths) report.layout.push(await measureLayout(browser, html, width, evidenceDir));
    for (const mode of ['no-preference', 'reduce']) report.motion.push(await measureMotion(browser, html, mode));
    const { closing, reopening } = report.motion[0];
    report.layoutStable = report.layout.every(sample => sample.cls === 0 &&
      sample.saveButtonShift === 0 && sample.recentButtonShift === 0);
    report.reversalContinuous = [closing, reopening].every(sample =>
      sample.yJump < 1 && sample.opacityJump < 0.05 && sample.movedTowardTarget);
    if (!report.layoutStable || !report.reversalContinuous) process.exitCode = 1;
  } finally {
    await browser.close();
    const output = JSON.stringify(report, null, 2) + '\n';
    await writeFile(join(evidenceDir, 'results.json'), output);
    process.stdout.write(output);
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 2;
});
