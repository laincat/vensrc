import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const script = readFileSync(new URL('./picacg_login_observation.js.inc', import.meta.url), 'utf8');
const observe = vm.runInNewContext(`${script}\nobservePicacgLogin`, {});
const url = 'https://picaapi.picacomic.com/auth/sign-in';
const secret = 'fixture-secret-not-for-the-receipt';
const response = (status, overrides = {}) => ({ status, url, headers: new Headers(), ...overrides });

function evidence(reply, body = '', stage = 'account.login', method = 'POST', target = url) {
  const events = [];
  observe(event => events.push(event), stage, method, target, reply, Buffer.from(body));
  const output = JSON.stringify(events);
  assert(!output.includes(secret));
  return JSON.parse(output);
}

function diagnostic(httpStatus, present, category) {
  return [{event: 'login.diagnostic', stage: 'account.login', httpStatus, present, category}];
}

test('direct 200 reports token presence only and distinguishes missing token from unreadable body', () => {
  assert.deepEqual(evidence(response(200), JSON.stringify({data: {token: secret, email: secret}, cookie: secret})),
    diagnostic(200, true, null));
  for (const token of [undefined, '', ' ', null, false]) {
    assert.deepEqual(evidence(response(200), JSON.stringify({data: {token}})), diagnostic(200, false, 'missing_token'));
  }
  assert.deepEqual(evidence(response(200), `<html>${secret}</html>`), diagnostic(200, null, 'non_json'));
});

test('HTTP rejection is generic, including non-JSON 401 and 403', () => {
  assert.deepEqual(evidence(response(401), JSON.stringify({error: {message: secret}})), diagnostic(401, false, 'http_denied'));
  assert.deepEqual(evidence(response(403), `forbidden ${secret}`), diagnostic(403, null, 'http_denied'));
  assert.deepEqual(evidence(response(500), '{}'), diagnostic(500, false, 'unexpected_status'));
  assert.deepEqual(evidence(null), diagnostic(null, null, 'no_response'));
});

test('never attributes redirects, a challenge, or a known proxy response to the login API', () => {
  for (const reply of [response(200, {redirected: true}), response(403, {url: 'https://edge.invalid/'}), response(407),
    response(403, {headers: new Headers({'cf-mitigated': 'challenge'})}),
    response(401, {headers: new Headers({'proxy-authenticate': secret})}),
    response(403, {headers: new Headers({'via': secret})})]) {
    assert.deepEqual(evidence(reply, JSON.stringify({data: {token: secret}})), diagnostic(null, null, 'unverified_response'));
  }
});

test('wrong stage, method, endpoint or query do not emit a login diagnostic', () => {
  assert.deepEqual(evidence(response(401), '', 'search.load'), []);
  assert.deepEqual(evidence(response(401), '', 'account.reLogin'), []);
  assert.deepEqual(evidence(response(401), '', 'account.login', 'GET'), []);
  assert.deepEqual(evidence(response(401), '', 'account.login', 'POST', url.replace('/auth/sign-in', '/search')), []);
  assert.deepEqual(evidence(response(401), '', 'account.login', 'POST', `${url}?nonce=${secret}`), []);
});
