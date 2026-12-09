"""Presentation only: the supplied artwork around native Streamlit chat widgets."""

from base64 import b64encode
from html import escape
from mimetypes import guess_type
from pathlib import Path
import re

import streamlit as st

from code_downloads import python_download


_ASSET_URL = re.compile(r"app/static/([A-Za-z0-9_.-]+)")
_MIME_TYPES = {".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml"}


def _artwork_versions(css):
    """Discover current CSS assets, including files added while the app is running."""
    assets = Path(__file__).with_name("static")
    versions = []
    for name in dict.fromkeys(_ASSET_URL.findall(css)):
        info = (assets / name).stat()
        versions.append((name, info.st_mtime_ns, info.st_size))
    return tuple(versions)


@st.cache_data(show_spinner=False)
def _stylesheet(css, asset_versions):
    """Embed local art so previews and hosted apps need no separate asset server."""
    assets = Path(__file__).with_name("static")

    def embed(match):
        name = match.group(1)
        image = b64encode((assets / name).read_bytes()).decode("ascii")
        mime = _MIME_TYPES.get(Path(name).suffix.lower()) or guess_type(name)[0] or "application/octet-stream"
        return f"data:{mime};base64,{image}"

    return _ASSET_URL.sub(embed, css)


def build_scene(title):
    """Return the message and input containers without changing chat state."""
    assets = Path(__file__).with_name("static")
    st.set_page_config(page_title=title, page_icon=str(assets / "anti-christmas-favicon.png"), layout="wide")
    css = (assets / "grinch.css").read_text(encoding="utf-8")
    st.html(f"<style>{_stylesheet(css, _artwork_versions(css))}</style>")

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


def render_message(role, content, *, message_key, can_retry=False, attachment=None, can_download=False):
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
                    f'data-copy-text="{escape(content, quote=True)}" '
                    'aria-label="Copy reply" title="Copy reply" data-copy-state="idle">'
                    '<span class="grinch-copy-icon" aria-hidden="true"></span>'
                    '<span class="grinch-copied-icon" aria-hidden="true"></span>'
                    '<span class="grinch-copy-error-icon" aria-hidden="true"></span>'
                    '<span class="grinch-sr-only" aria-live="polite">Copy reply</span></button>'
                    '''<script>
                    (() => {
                      document.querySelectorAll('.grinch-copy-answer:not([data-copy-bound])').forEach(button => {
                        button.dataset.copyBound = 'true';
                        button.addEventListener('click', async () => {
                          const label = button.querySelector('.grinch-sr-only');
                          try {
                            await navigator.clipboard.writeText(button.dataset.copyText);
                            button.dataset.copyState = 'copied';
                            label.textContent = 'Copied';
                          } catch {
                            button.dataset.copyState = 'error';
                            label.textContent = 'Copy failed';
                          }
                          button.setAttribute('aria-label', label.textContent);
                          button.title = label.textContent;
                          setTimeout(() => {
                            button.dataset.copyState = 'idle';
                            label.textContent = 'Copy reply';
                            button.setAttribute('aria-label', 'Copy reply');
                            button.title = 'Copy reply';
                          }, 2000);
                        });
                      });
                    })();
                    </script>''',
                    width="content",
                    unsafe_allow_javascript=True,
                )
                if can_retry:
                    retry = st.button("Try again", key=f"retry-{message_key}",
                                      icon=":material/replay:",
                                      help="Generate another answer to your last question.")
                # Save Python source with explanatory comments without rerunning the model.
                if can_download or re.search(r"(?im)```|~~~|`[^`\n]+`|^#{1,6}\s+(?:Code and )?Line Explanations\b", content):
                    st.download_button(
                        "Download Python file", data=python_download(content).encode("utf-8"),
                        file_name="coding-grinch-explanation.py", mime="text/x-python",
                        key=f"download-{message_key}", icon=":material/download:",
                        help="Download Python code with explanation comments (.py)", on_click="ignore",
                    )
    return retry


def show_empty_state(placeholder):
    """Decorate a new chat without adding anything to the conversation history."""
    placeholder.html(
        '<div class="grinch-empty-state">'
        '<div class="grinch-anti-christmas" role="img" '
        'aria-label="No Christmas: a crossed-out Christmas tree"></div></div>'
    )
