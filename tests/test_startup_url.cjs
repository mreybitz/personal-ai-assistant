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

test('hide-loading option preserves existing query options, route, and fragment', () => {
  const view = page('https://codinggrinch.streamlit.app/?lesson=loops&embed_options=light_theme#example');
  run(view);
  const result = new URL(view.location.href);
  assert.equal(result.searchParams.get('lesson'), 'loops');
  assert.deepEqual(result.searchParams.getAll('embed_options'), ['light_theme', 'hide_loading_screen']);
  assert.equal(result.hash, '#example');
  assert.equal(result.pathname, '/');
  assert.equal(view.writes.length, 1);
});

test('refresh option is idempotent across repeated renders', () => {
  const view = page('https://codinggrinch.streamlit.app/');
  run(view);
  run(view);
  assert.equal(view.writes.length, 1);
});

test('Cloud iframe and same-origin outer URL both keep the refresh option', () => {
  const outer = page('https://codinggrinch.streamlit.app/?lesson=loops');
  const inner = page('https://codinggrinch.streamlit.app/~/+/?lesson=loops');
  inner.parent = outer;
  run(inner);
  for (const view of [inner, outer]) {
    const result = new URL(view.location.href);
    assert.equal(result.searchParams.get('lesson'), 'loops');
    assert.equal(result.searchParams.get('embed_options'), 'hide_loading_screen');
  }
});

test('cross-origin host access cannot block the app from loading', () => {
  const inner = page('https://codinggrinch.streamlit.app/');
  inner.parent = {};
  Object.defineProperty(inner.parent, 'location', {get() { throw new Error('Cross-origin frame'); }});
  assert.doesNotThrow(() => run(inner));
  assert.equal(new URL(inner.location.href).searchParams.get('embed_options'), 'hide_loading_screen');
});
