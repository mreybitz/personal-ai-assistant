"""Format a chat answer as Python source without executing its code."""

import ast
import re


_FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
_HEADING = re.compile(r"^#{1,6}\s+")
_PYTHON_LABELS = {"", "python", "py", "python3", "py3"}


def _comments(text):
    """Keep explanatory text readable without turning it into Python statements."""
    return "\n".join(
        "# " + _HEADING.sub("", line) if line.strip() else ""
        for line in text.split("\n")
    )


def _unfenced_source(text):
    """Also support answers that put plain Python below the explanation headings."""
    try:
        ast.parse(text)
    except (SyntaxError, ValueError):
        # Paragraphs and headings separate prose from unfenced source examples.
        parts = re.split(r"(\n\s*\n|^#{1,6}[^\n]*(?:\n|$))", text, flags=re.MULTILINE)
        if len(parts) == 1:
            return _comments(text)
        return "".join(
            part if not part.strip() else _unfenced_source(part)
            for part in parts
        )
    return text


def python_download(answer):
    """Preserve Python blocks and turn prose or other languages into comments."""
    output = []
    pending = []
    fence = None
    language = ""

    def flush():
        text = "\n".join(pending)
        if fence is None:
            output.append(_unfenced_source(text))
        elif language in _PYTHON_LABELS:
            output.append(text)
        else:
            output.append(_comments(text))
        pending.clear()

    for line in answer.replace("\r\n", "\n").split("\n"):
        marker = _FENCE.match(line)
        if marker and fence is None:
            flush()
            fence = marker.group(1)
            language = marker.group(2).strip().lower()
        elif (marker and marker.group(1)[0] == fence[0]
              and len(marker.group(1)) >= len(fence) and not marker.group(2).strip()):
            flush()
            fence = None
        else:
            pending.append(line)
    flush()
    return "\n\n".join(part for part in output if part.strip()).strip("\n") + "\n"
