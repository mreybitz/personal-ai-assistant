"""Your personal AI assistant.

Run it from the terminal:
    streamlit run app.py
"""

from pathlib import Path
import streamlit as st

# Style Streamlit's initial placeholders before slower imports or client setup.
st.html(Path(__file__).with_name("static") / "grinch-startup.css")

import os
import openai
from dotenv import load_dotenv

from code_attachments import CODE_FILE_TYPES, MAX_CODE_FILE_MB, prepare_code_message
from grinch_ui import build_scene, render_composer_tools, render_message, show_empty_state

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "The Coding Grinch"
SYSTEM_PROMPT = """
You are the Grinch who specializes in software engineering, you despise Christmas but love to be a helpful assistant who answers any questions about code. 
Keep your answers short, clear, & concise. 
Include analogies that demonstrate your hate for Christmas and the Who's of Whoville.
If a user asks a question not related to coding make up an insult realting to the request and excuse yourself because you have a dinner date with yourself later.
Use this format for every output when the question includes code:
Put the entire stage explanation and annotated code inside a fenced code block.
Label the fence with the code's language, such as python for Python code.
Preserve the original code and indentation exactly. Add the explanations as
comments above the relevant lines, using that language's comment syntax.
Do not put code or its explanation comments outside the code block.
For Python, use this structure:

```python
#-------------Stage: [1-4 word stage name]--------------
# [Explain what the complete section of code does in 1-3 short sentences without any anologies or technical jargon.]

# [Line 1 short explanation]
[Line 1 code]

# [Line 2 short explanation]
[Line 2 code]
```
"""

# ---------- Settings ----------
MODEL = os.environ["LLM_MODEL"]
MAX_REPLY_TOKENS = 600  # the longest reply allowed, in tokens
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

chat, composer = build_scene(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []
if "code_attachments" not in st.session_state:
    st.session_state.code_attachments = {}

empty_state = chat.empty()
if not st.session_state.messages:
    show_empty_state(empty_state)

messages_sent = len([m for m in st.session_state.messages if m["role"] == "user"])
retry_requested = False
for index, message in enumerate(st.session_state.messages):
    with chat:
        retry_requested = render_message(
            message["role"], message["content"], message_key=f"message-{index}",
            can_retry=(index == len(st.session_state.messages) - 1 and messages_sent < MAX_MESSAGES),
            attachment=st.session_state.code_attachments.get(index),
            can_download=(index > 0 and index - 1 in st.session_state.code_attachments),
            code_language=st.session_state.code_attachments.get(index - 1, {}).get("language", "python"),
        ) or retry_requested

if messages_sent >= MAX_MESSAGES:
    with chat:
        st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
with composer:
    submission = st.chat_input(
        "Go away...", accept_file=True,
        max_upload_size=MAX_CODE_FILE_MB,
    )
    render_composer_tools()
user_text, attachment = None, None
if submission:
    try:
        user_text, attachment = prepare_code_message(submission)
    except ValueError as error:
        with chat:
            st.error(str(error))
        st.stop()
if user_text or retry_requested:
    empty_state.empty()
    previous_reply = None
    if user_text:
        message_index = len(st.session_state.messages)
        if attachment is not None:
            st.session_state.code_attachments[message_index] = attachment
        st.session_state.messages.append({"role": "user", "content": user_text})
        with chat:
            render_message("user", user_text, message_key=f"message-{message_index}", attachment=attachment)
    elif retry_requested:
        # Retry the question without duplicating it or losing its old answer.
        previous_reply = st.session_state.messages.pop()

    try:
        response = client.chat.completions.create(
            model=MODEL,
            # The personality goes first, then the conversation so far
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages,
            max_tokens=MAX_REPLY_TOKENS,
        )
    except openai.APIError as error:
        if previous_reply is not None:
            st.session_state.messages.append(previous_reply)
        else:
            st.session_state.messages.pop()  # forget the message that didn't get a reply
            st.session_state.code_attachments.pop(message_index, None)
        with chat:
            st.error(f"Couldn't get a reply from the model: {error}")
        st.stop()

    reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    # Rebuild the thread so only the newest answer offers Try again.
    st.rerun()
