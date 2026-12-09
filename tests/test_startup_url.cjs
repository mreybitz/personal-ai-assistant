const assert = require('node:assert/strict');
const {readFileSync} = require('node:fs');
const {join} = require('node:path');
const {test} = require('node:test');
const vm = require('node:vm');

const script = readFileSync(join(__dirname, '../static/grinch-composer.js'), 'utf8');

function page(href) {
  const state = {key: 'existing-router-state'};
  const view = {location: {href}, writes: [], history: {state}};
  view.history.replaceState = (nextState, title, url) => {
    assert.equal(nextState, state);
    view.writes.push(url);
    view.location.href = url;
  };
  view.parent = view;
  return view;
}

function run(window) {
  // No composer yet: this also exercises the first-render URL setup in isolation.
  vm.runInNewContext(script, {window, URL, document: {querySelector: () => null}});
}

test('remove only the legacy loading option and preserve other query values and fragment', () => {
  const view = page('https://codinggrinch.streamlit.app/?lesson=loops&embed_options=light_theme&embed_options=hide_loading_screen#example');
  run(view);
  const result = new URL(view.location.href);
  assert.equal(result.searchParams.get('lesson'), 'loops');
  assert.deepEqual(result.searchParams.getAll('embed_options'), ['light_theme']);
  assert.equal(result.hash, '#example');
  assert.equal(result.pathname, '/');
  assert.equal(view.writes.length, 1);
});

test('a clean URL stays unchanged across repeated renders', () => {
  const view = page('https://codinggrinch.streamlit.app/');
  run(view);
  run(view);
  assert.equal(view.writes.length, 0);
  assert.equal(view.location.href, 'https://codinggrinch.streamlit.app/');
});

test('legacy cleanup is idempotent and leaves no empty question mark', () => {
  const view = page('https://codinggrinch.streamlit.app/?embed_options=hide_loading_screen');
  run(view);
  run(view);
  assert.equal(view.location.href, 'https://codinggrinch.streamlit.app/');
  assert.equal(view.writes.length, 1);
});

test('Cloud iframe and same-origin outer URL both lose only the legacy option', () => {
  const outer = page('https://codinggrinch.streamlit.app/?lesson=loops&embed_options=hide_loading_screen');
  const inner = page('https://codinggrinch.streamlit.app/~/+/?lesson=loops&embed_options=hide_loading_screen');
  inner.parent = outer;
  run(inner);
  for (const view of [inner, outer]) {
    const result = new URL(view.location.href);
    assert.equal(result.searchParams.get('lesson'), 'loops');
    assert.equal(result.searchParams.has('embed_options'), false);
  }
});

test('cross-origin host access cannot block the app from loading', () => {
  const inner = page('https://codinggrinch.streamlit.app/?embed_options=hide_loading_screen');
  inner.parent = {};
  Object.defineProperty(inner.parent, 'location', {get() { throw new Error('Cross-origin frame'); }});
  assert.doesNotThrow(() => run(inner));
  assert.equal(inner.location.href, 'https://codinggrinch.streamlit.app/');
});
