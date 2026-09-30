import test from 'node:test';
import assert from 'node:assert/strict';
import { hydrateCore } from '../plugins/baseline-duty/lib/hydrate-core.mjs';

test('hydration passes from a Baseline checkout with valid ledger state', () => {
  const result = hydrateCore({ cwd: process.cwd(), actor: 'test-agent' });
  assert.equal(result.ok, true, JSON.stringify(result.failures));
  assert.equal(result.receipt.status, 'PASS');
  assert.equal(result.receipt.repository, 'proclean808/Baseline');
  assert.ok(result.receipt.commit_sha);
  assert.match(result.brief, /BASELINE COUNCIL ENTRY: PASS/);
  assert.ok(result.receipt.granted_sources.some((source) => /^knowledge\/operations\/service-summary-\d{4}-\d{2}-\d{2}\.md$/.test(source)));
  assert.match(result.brief, /LATEST SESSION SERVICE SUMMARY/);
  assert.match(result.brief, /Grok bots/);
});

test('hydration fails closed outside a Baseline checkout', () => {
  const result = hydrateCore({ cwd: '/tmp', actor: 'cold-start-test' });
  assert.equal(result.ok, false);
  assert.equal(result.receipt, null);
  assert.match(result.failures.join('\n'), /Not inside a Baseline checkout/);
});
