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
_CODE_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})([^\r\n]*)\r?\n?$")
_STAGE_COMMENT = re.compile(r"(?im)^\s*#\s*-+\s*Stage:")
_LINE_EXPLANATIONS = re.compile(r"(?im)^#{1,6}[ \t]+(?:Code and )?Line Explanations[^\n]*(?:\n|$)")


def _render_unfenced_answer(text, language):
    """Keep older annotated answers in a code box even without Markdown fences."""
    if not text.strip():
        return False
    if _STAGE_COMMENT.search(text):
        st.code(text.strip("\r\n"), language=language, line_numbers=True)
        return True
    heading = _LINE_EXPLANATIONS.search(text)
    if heading and text[heading.end():].strip():
        st.markdown(text[:heading.end()])
        st.code(text[heading.end():].strip("\r\n"), language=language, line_numbers=True)
        return True
    st.markdown(text)
    return False


def _render_answer(content, language):
    """Render code separately from prose, preserving source spacing and comments."""
    pending = []
    fence = None
    code_language = language
    has_code = False
    for line in content.splitlines(keepends=True):
        marker = _CODE_FENCE.match(line)
        if marker and fence is None:
            has_code = _render_unfenced_answer("".join(pending), language) or has_code
            pending.clear()
            fence = marker.group(1)
            label = marker.group(2).strip().split()
            code_language = label[0].lower() if label else language
            if code_language in {"py", "py3", "python3"}:
                code_language = "python"
        elif (marker and marker.group(1)[0] == fence[0]
              and len(marker.group(1)) >= len(fence) and not marker.group(2).strip()):
            st.code("".join(pending).rstrip("\r\n"), language=code_language, line_numbers=True)
            has_code = True
            pending.clear()
            fence = None
        else:
            pending.append(line)
    # A reply cut off before its closing fence should still look like source code.
    if fence is not None:
        st.code("".join(pending).rstrip("\r\n"), language=code_language, line_numbers=True)
        return True
    return _render_unfenced_answer("".join(pending), language) or has_code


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
    # Hide partial UI with a small first message, before sending the large artwork CSS.
    st.html(assets / "grinch-startup.css")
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


def render_composer_tools():
    """Expand the native input in place so its unsent draft and file stay intact."""
    script = (Path(__file__).with_name("static") / "grinch-composer.js").read_text(encoding="utf-8")
    st.html(
        '<div class="grinch-composer-tools">'
        '<button type="button" class="grinch-expand-input" aria-expanded="false" '
        'aria-label="Expand code editor" title="Expand code editor">'
        '<span aria-hidden="true"></span></button>'
        '<div class="grinch-editor-heading" aria-hidden="true">'
        '<span>Code draft</span><span>Shift+Enter: new line</span></div></div>'
        f'<script>{script}</script>',
        unsafe_allow_javascript=True,
    )


def render_message(role, content, *, message_key, can_retry=False, attachment=None, can_download=False,
                   code_language="python"):
    """Render Code Tutor messages with native Markdown and copyable code."""
    retry = False
    has_code = False
    with st.chat_message(role):
        if role == "assistant":
            st.html('<span class="grinch-sr-only">Coding Grinch</span>')
        if role == "user":
            # Treat questions as literal text so Markdown cannot collapse their spacing.
            question = attachment["question"] if attachment is not None else content
            st.html(f'<div class="grinch-question-text">{escape(question)}</div>')
            if attachment is not None:
                with st.expander(f'📎 {attachment["name"]}', expanded=False):
                    st.code(attachment["code"], language=attachment["language"])
        elif role == "assistant":
            has_code = _render_answer(content, code_language)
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
                if can_download or has_code or re.search(r"(?im)```|~~~|`[^`\n]+`|^#{1,6}\s+(?:Code and )?Line Explanations\b", content):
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
