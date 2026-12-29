const assert = require('node:assert/strict');
const { createHash, randomUUID } = require('node:crypto');
const { mkdtemp, mkdir, readFile, rm, writeFile } = require('node:fs/promises');
const { createServer } = require('node:http');
const { tmpdir } = require('node:os');
const { join, resolve } = require('node:path');
const { DatabaseSync } = require('node:sqlite');
const { chromium } = require('playwright-core');

const pageHtml = `<!doctype html>
<html lang="en"><meta charset="utf-8"><title>Save a note</title>
<form><label>Note <input name="note" required></label><button>Save note</button></form>
<p role="status"></p>
<script>
const form = document.querySelector('form');
const button = form.querySelector('button');
const status = document.querySelector('[role=status]');
let operationKey = crypto.randomUUID();
form.elements.note.addEventListener('input', () => { operationKey = crypto.randomUUID(); });
form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const note = form.elements.note.value;
  const key = operationKey;
  form.elements.note.disabled = button.disabled = true;
  try {
    const response = await fetch('/notes', {
      method: 'POST',
      headers: { 'Idempotency-Key': key },
      body: note,
    });
    if (!response.ok || (await response.json()).saved !== true) throw new Error('Save failed');
    status.textContent = 'Note saved.';
    operationKey = crypto.randomUUID();
  } catch {
    status.textContent = 'Save could not be confirmed. Try again.';
  } finally {
    form.elements.note.disabled = button.disabled = false;
  }
});
</script></html>`;

const cases = [
  { name: 'before-commit', rowsAfterFailure: 0, rowsAfterRetry: 1 },
  { name: 'lost-acknowledgement', rowsAfterFailure: 1, rowsAfterRetry: 1 },
  { name: 'duplicate-write-control', rowsAfterFailure: 1, rowsAfterRetry: 2 },
];

function readRows(databasePath) {
  const reader = new DatabaseSync(databasePath, { readOnly: true });
  try {
    return reader.prepare('SELECT note FROM notes ORDER BY id').all().map(row => row.note);
  } finally {
    reader.close();
  }
}

function createFixture(database, scenario, attempts) {
  const insert = database.prepare('INSERT OR IGNORE INTO notes (operation_key, note) VALUES (?, ?)');
  return createServer(async (request, response) => {
    if (request.method === 'GET' && request.url === '/') {
      response.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }).end(pageHtml);
      return;
    }
    if (request.method !== 'POST' || request.url !== '/notes') {
      response.writeHead(404).end();
      return;
    }

    try {
      let note = '';
      for await (const chunk of request.setEncoding('utf8')) note += chunk;
      const key = request.headers['idempotency-key'];
      attempts.push({ key, note });
      const firstAttempt = attempts.length === 1;
      if (firstAttempt && scenario === 'before-commit') {
        response.writeHead(503).end();
        return;
      }

      // Each INSERT commits before an acknowledgement is attempted.
      const duplicateControl = scenario === 'duplicate-write-control' && !firstAttempt;
      insert.run(duplicateControl ? randomUUID() : key, note);
      if (firstAttempt) {
        // Start the acknowledgement before cutting it off. A bare socket close
        // can make Chromium transparently resend a request on a reused connection.
        response.writeHead(200, { 'Content-Type': 'application/json', 'Content-Length': 14 });
        response.write('{"', () => response.destroy());
        return;
      }
      response.writeHead(200, { 'Content-Type': 'application/json' }).end('{"saved":true}');
    } catch (error) {
      console.error(error);
      response.writeHead(500).end();
    }
  });
}

async function runCase(browser, testCase, evidenceDir) {
  const scratch = await mkdtemp(join(tmpdir(), 'caliper-save-retry-'));
  const databasePath = join(scratch, 'notes.db');
  const note = 'Retry this note';
  const attempts = [];
  let database;
  let server;
  let context;

  try {
    database = new DatabaseSync(databasePath);
    database.exec('CREATE TABLE notes (id INTEGER PRIMARY KEY, operation_key TEXT UNIQUE NOT NULL, note TEXT NOT NULL)');
    server = createFixture(database, testCase.name, attempts);
    await new Promise((ready, reject) => {
      server.once('error', reject);
      server.listen(0, '127.0.0.1', ready);
    });
    context = await browser.newContext();
    const page = await context.newPage();
    page.setDefaultTimeout(5000);
    const response = await page.goto(`http://127.0.0.1:${server.address().port}/`, { timeout: 5000 });
    assert.equal(response.status(), 200);
    const button = page.getByRole('button', { name: 'Save note', exact: true });
    const field = page.getByRole('textbox', { name: 'Note', exact: true });
    const status = page.getByRole('status');
    await button.waitFor({ state: 'visible' });
    assert.equal(await button.isEnabled(), true);
    assert.deepEqual(readRows(databasePath), []);

    await field.fill(note);
    await button.click();
    const failure = 'Save could not be confirmed. Try again.';
    await status.filter({ hasText: failure }).waitFor();
    assert.equal(await status.textContent(), failure);
    assert.equal(await field.inputValue(), note);
    assert.equal(await button.isEnabled(), true);
    assert.equal(attempts.length, 1);
    const rowsAfterFailure = readRows(databasePath);
    assert.deepEqual(rowsAfterFailure, Array(testCase.rowsAfterFailure).fill(note));
    await page.screenshot({ path: join(evidenceDir, `${testCase.name}-failed.png`) });

    await button.click();
    const success = 'Note saved.';
    await status.filter({ hasText: success }).waitFor();
    assert.equal(await status.textContent(), success);
    assert.equal(attempts.length, 2);
    assert.ok(attempts[0].key, 'Save requests must carry an operation key');
    assert.deepEqual(attempts, [{ key: attempts[0].key, note }, { key: attempts[0].key, note }]);
    await page.screenshot({ path: join(evidenceDir, `${testCase.name}-retried.png`) });

    // Close the writer and reopen SQLite to prove the committed result survives a reopen.
    database.close();
    database = undefined;
    const rowsAfterRetry = readRows(databasePath);
    assert.deepEqual(rowsAfterRetry, Array(testCase.rowsAfterRetry).fill(note));
    const exactlyOneWrite = rowsAfterRetry.length === 1;

    return {
      case: testCase.name,
      firstStatus: failure,
      retryStatus: success,
      draftPreserved: true,
      attempts: attempts.length,
      sameOperationKeyAndPayload: true,
      rowsAfterFailure: rowsAfterFailure.length,
      rowsAfterRetryAndReopen: rowsAfterRetry.length,
      exactlyOneWrite,
      verdict: exactlyOneWrite ? 'PASS' : 'REJECTED_DUPLICATE',
    };
  } finally {
    try {
      await context?.close();
    } finally {
      try {
        if (server?.listening) await new Promise((done, reject) => {
          server.close(error => error ? reject(error) : done());
        });
      } finally {
        database?.close();
        await rm(scratch, { recursive: true, force: true });
      }
    }
  }
}

async function main() {
  const [skillPath, outputPath] = process.argv.slice(2);
  if (!skillPath || !outputPath) throw new Error('Usage: node save-retry.cjs <skill.md> <new-evidence-directory>');
  const skill = await readFile(skillPath);
  const evidenceDir = resolve(outputPath);
  await mkdir(evidenceDir);
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
  const report = {
    method: 'Browser fixture run with operator-selected skill revision, not a model evaluation',
    skillSha256: createHash('sha256').update(skill).digest('hex'),
    browser: browser.version(),
    cases: [],
  };

  try {
    for (const testCase of cases) {
      try {
        report.cases.push(await runCase(browser, testCase, evidenceDir));
      } catch (error) {
        report.cases.push({ case: testCase.name, verdict: 'FAIL', error: error.message });
        process.exitCode = 1;
      }
    }
  } finally {
    await browser.close();
    const output = JSON.stringify(report, null, 2) + '\n';
    await writeFile(join(evidenceDir, 'results.json'), output);
    process.stdout.write(output);
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
