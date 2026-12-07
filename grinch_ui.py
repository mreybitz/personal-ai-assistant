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
    for name in ("grinch-reference.webp", "grinch-clean.webp", "crumpit-send.webp", "grinch-avatar.png", "grinch-title-fur.png"):
        image = b64encode((assets / name).read_bytes()).decode("ascii")
        mime = "image/png" if name.endswith(".png") else "image/webp"
        css = css.replace(f'app/static/{name}', f'data:{mime};base64,{image}')
    return css


def build_scene(title):
    """Return the message and input containers without changing chat state."""
    st.set_page_config(page_title=title, page_icon="🎄", layout="wide")
    assets = Path(__file__).with_name("static")
    versions = tuple((assets / name).stat().st_mtime_ns for name in
                     ("grinch.css", "grinch-reference.webp", "grinch-clean.webp", "crumpit-send.webp", "grinch-avatar.png", "grinch-title-fur.png"))
    st.html(f"<style>{_stylesheet(versions)}</style>")

    with st.container(key="grinch-scene"):
        st.html(
            '<header class="grinch-masthead">'
            f'<h1 class="grinch-sr-only">Ask the {escape(title)}</h1>'
            '<p class="grinch-sr-only">Get clear quick explanations for code...'
            'with a Grinchy twist!</p></header>'
        )
        with st.container(key="grinch-board"):
            # Use a native fixed-height chat container so new replies can auto-scroll.
            # CSS scales its height to the existing illustrated frame.
            messages = st.container(key="grinch-messages", height=700, border=False)
        composer = st.container(key="grinch-composer")
        st.html('<div class="grinch-snowbank" aria-hidden="true"></div>')

    return messages, composer


def render_message(role, content, *, message_key, can_retry=False, attachment=None):
    """Render Code Tutor messages with native Markdown and copyable code."""
    retry = False
    with st.chat_message(role):
        if role == "assistant":
            st.html('<span class="grinch-sr-only">Coding Grinch</span>')
        if role == "user" and attachment is not None:
            st.write(attachment["question"])
            with st.expander(f'📎 {attachment["name"]}', expanded=False):
                st.code(attachment["code"], language=attachment["language"])
        else:
            st.write(content)
        if role == "assistant":
            with st.container(horizontal=True, gap="small", key=f"grinch-actions-{message_key}"):
                # Escape reply text into data, never into executable JavaScript.
                # Clipboard access runs only after the reader clicks Copy.
                st.html(
                    '<button type="button" class="grinch-copy-answer" '
                    f'data-copy-text="{escape(content, quote=True)}" aria-label="Copy reply">'
                    '<span>Copy</span></button>'
                    '''<script>
                    (() => {
                      document.querySelectorAll('.grinch-copy-answer:not([data-copy-bound])').forEach(button => {
                        button.dataset.copyBound = 'true';
                        button.addEventListener('click', async () => {
                          const label = button.querySelector('span');
                          try {
                            await navigator.clipboard.writeText(button.dataset.copyText);
                            label.textContent = 'Copied';
                          } catch {
                            label.textContent = 'Copy failed';
                          }
                          setTimeout(() => { label.textContent = 'Copy'; }, 2000);
                        });
                      });
                    })();
                    </script>''',
                    width="content",
                    unsafe_allow_javascript=True,
                )
                if can_retry:
                    retry = st.button("Try again", key=f"retry-{message_key}",
                                      help="Generate another answer to your last question.")
    return retry


def show_example(placeholder):
    """Use the live message layout for the example without adding API history."""
    with placeholder.container():
        st.html('<span class="grinch-sr-only">Example coding conversation</span>')
        render_message("user", 'Why does this print "Freezing"?', message_key="example-question")
        render_message(
            "assistant",
            '32 is at or below freezing, so this condition is true.\n\n'
            '```python\nif temperature <= 32:\n    print("Freezing")\n```\n\n'
            'Even the Whos can follow that rule.',
            message_key="example-answer",
        )
        render_message("user", "What changes at 33?", message_key="example-follow-up")
        render_message("assistant", "The condition is false, so the else branch runs.",
                       message_key="example-follow-up-answer")
