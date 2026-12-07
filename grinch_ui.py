"""Presentation only: the supplied artwork around native Streamlit chat widgets."""

from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st


@st.cache_data(show_spinner=False)
def _stylesheet(asset_versions):
    """Embed local art so previews and hosted apps need no separate asset server."""
    assets = Path(__file__).with_name("static")
    css = (assets / "grinch.css").read_text(encoding="utf-8")
    for name in ("grinch-reference.webp", "grinch-clean.webp"):
        image = b64encode((assets / name).read_bytes()).decode("ascii")
        css = css.replace(f'app/static/{name}', f'data:image/webp;base64,{image}')
    return css


def build_scene(title):
    """Return the message and input containers without changing chat state."""
    st.set_page_config(page_title=title, page_icon="🎄", layout="wide")
    assets = Path(__file__).with_name("static")
    versions = tuple((assets / name).stat().st_mtime_ns for name in
                     ("grinch.css", "grinch-reference.webp", "grinch-clean.webp"))
    st.html(f"<style>{_stylesheet(versions)}</style>")

    with st.container(key="grinch-scene"):
        st.html(
            '<header class="grinch-masthead">'
            f'<h1 class="grinch-sr-only">Ask the {escape(title)}</h1>'
            '<p class="grinch-sr-only">Get clear quick explanations for code...'
            'with a Grinchy twist!</p></header>'
        )
        with st.container(key="grinch-board"):
            messages = st.container(key="grinch-messages")
        composer = st.container(key="grinch-composer")
        st.html('<div class="grinch-snowbank" aria-hidden="true"></div>')

    return messages, composer


def show_example(placeholder):
    """An accessible, selectable example, never added to the API conversation."""
    with placeholder:
        st.html('''
<section class="grinch-example" aria-label="Example coding conversation">
  <div class="grinch-avatar grinch-avatar-user" role="img" aria-label="You"></div>
  <article class="grinch-example-question" aria-label="Example question">
    <p>Why does this Python code print “Freezing”?</p>
    <pre><code>temperature = <span class="tok-number">32</span>
<span class="tok-keyword">if</span> temperature &lt;= <span class="tok-number">32</span>:
    <span class="tok-function">print</span>(<span class="tok-string">"Freezing"</span>)
<span class="tok-keyword">else</span>:
    <span class="tok-function">print</span>(<span class="tok-string">"Not freezing"</span>)</code></pre>
  </article>
  <div class="grinch-avatar grinch-avatar-assistant" role="img" aria-label="The Grinch"></div>
  <article class="grinch-example-answer" aria-label="Example explanation">
    <p>It prints “Freezing” because the temperature is 32, and the<br class="grinch-desktop-break">
    condition <code>temperature &lt;= 32</code> is true.</p>
  </article>
  <div class="grinch-example-editor" role="group" aria-label="Python code example">
    <div class="grinch-editor-title"><span class="grinch-python-icon" aria-hidden="true"></span>temperature_check.py</div>
    <div class="grinch-editor-code">
      <span class="grinch-line-numbers" aria-hidden="true">1<br>2<br><br>3<br>4</span>
      <pre><code>temperature = <span class="tok-number">32</span>
<span class="tok-keyword">if</span> temperature &lt;= <span class="tok-number">32</span>:
    <span class="tok-function">print</span>(<span class="tok-string">"Freezing"</span>)
<span class="tok-keyword">else</span>:
    <span class="tok-function">print</span>(<span class="tok-string">"Not freezing"</span>)</code></pre>
    </div>
  </div>
</section>
''')
