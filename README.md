# My AI Assistant

Your personal AI assistant for the AI Engineer Bootcamp (Project 1).

To get started, follow the setup guide your instructor shared, then open this repository in a Codespace.

Use the attachment button in the question bar to add one source-code or text
file up to 1 MB. Send it with a question, or send the file alone for an
explanation. UTF-8 and UTF-16 files are supported. Submitted files appear
in the conversation as expandable code previews.

New chats display an anti-Christmas emblem until the first question is sent.
Questions preserve the line breaks, blank lines, and indentation the user typed.
The expand icon beside the attachment control opens a larger code draft above
the question bar. Collapse it with the same icon or Escape; the draft and
attachment stay intact. Shift+Enter adds a line and Enter sends the question.
Code answers use syntax-highlighted code boxes with line numbers. Stage and
line explanations appear as comments alongside the original code.
Long answers scroll vertically inside the code box, and long lines scroll
horizontally without wrapping.
Reply icons copy an answer or regenerate the latest answer. Code explanations
also have a download icon that saves a Python (.py) file. Python code is preserved,
and explanations or examples in other languages are included as comments.

Run the application with `streamlit run streamlit_app.py`.
Run the attachment checks with `python -m unittest discover -s tests -v`.
Run the startup URL checks with `node --test tests/test_startup_url.cjs`.
