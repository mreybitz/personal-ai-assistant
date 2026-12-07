"""Read an attached source file as text without executing it."""

import re
from pathlib import PurePosixPath


MAX_CODE_FILE_MB = 1
MAX_CODE_FILE_BYTES = MAX_CODE_FILE_MB * 1024 * 1024
CODE_FILE_TYPES = (
    "py", "js", "jsx", "ts", "tsx", "html", "css", "scss", "json",
    "yaml", "yml", "toml", "xml", "md", "txt", "java", "c", "cpp",
    "h", "hpp", "cs", "go", "rs", "rb", "php", "sh", "sql",
    "ipynb", "r", "kt", "swift", "vue", "svelte", "ps1", "bat",
)
_LANGUAGES = {
    "py": "python", "js": "javascript", "jsx": "jsx", "ts": "typescript",
    "tsx": "tsx", "yml": "yaml", "md": "markdown", "txt": "text",
    "h": "c", "hpp": "cpp", "cs": "csharp", "rs": "rust",
    "rb": "ruby", "sh": "bash", "ipynb": "json", "kt": "kotlin",
    "ps1": "powershell", "bat": "batch",
}


def prepare_code_message(submission):
    """Return API text and optional display data; ordinary messages stay exact."""
    if isinstance(submission, str):
        return submission, None
    text = submission.text
    files = submission.files
    if not files:
        return text, None
    if len(files) != 1:
        raise ValueError("Attach one code file at a time.")

    uploaded = files[0]
    name = PurePosixPath(uploaded.name.replace("\\", "/")).name
    name = "".join(char if ord(char) >= 32 else " " for char in name)
    extension = PurePosixPath(name).suffix.lstrip(".").lower()
    if extension not in CODE_FILE_TYPES:
        raise ValueError("Choose a source-code or text file, such as .py, .js, .json, or .txt.")
    raw = uploaded.getvalue()
    if len(raw) > MAX_CODE_FILE_BYTES:
        raise ValueError("That code file is too large. Choose a file up to 1 MB.")
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    try:
        code = raw.decode(encoding)
    except UnicodeError as error:
        raise ValueError("Save the code file as UTF-8 or UTF-16 text and attach it again.") from error
    if any(ord(char) < 32 and char not in "\t\n\r\f" for char in code):
        raise ValueError("That file contains binary data. Attach a text source-code file.")
    if not code.strip():
        raise ValueError("That code file is empty. Choose a file containing code.")

    question = text if text.strip() else "Explain the code in this file."
    language = _LANGUAGES.get(extension, extension)
    # Longer fences preserve source containing its own Markdown code blocks.
    longest = max((len(match.group()) for match in re.finditer(r"`+", code)), default=0)
    fence = "`" * max(3, longest + 1)
    content = f"{question}\n\nAttached code file: {name}\n\n{fence}{language}\n{code}\n{fence}"
    attachment = {"name": name, "code": code, "language": language, "question": question}
    return content, attachment
