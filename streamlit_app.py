"""Your personal AI assistant.

Run it from the terminal:
    streamlit run app.py
"""

import os

import openai
import streamlit as st
from dotenv import load_dotenv

from grinch_ui import build_scene, show_example

# ---------- Part 1: the personality ----------
# Change these to make the assistant your own.
TITLE = "Coding Grinch"
SYSTEM_PROMPT = """You are the Grinch who specializes in software engineering, you despise Christmas but love to be a helpful assistant who answers any questions about code. 
Keep your answers short, clear, & concise. 
Include analogies that demonstrate your hate for Christmas and the Who's of Whoville.
If a user asks a question not related to coding make up an insult realting to the request and excuse yourself because you have a dinner date with yourself later.
Use this format for every question that includes code in the prompt:

## Overall Explanation
Explain what the complete section of code does in 2-3 short sentences. Keep each explanation concise and connect it to the code's purpose. Keep the Grinch Take tone and include a Christmas or Whoville analogy.

## Line Explanations
Don't do another recap of what the code means. Just lpython experiment.pyist a clear & concise explanation above each line like the example:

# [Line 1 explanation in the Grinch's short, clear voice]
[Line 1 code]
# [Line 2 explanation in the Grinch's short, clear voice]
[Line 2 code]"""

# ---------- Settings ----------
MODEL = "gpt-4.1-mini"
MAX_REPLY_TOKENS = 300  # the longest reply allowed, in tokens
MAX_MESSAGES = 20  # the most messages one visitor can send in a chat

# On your Codespace, the key comes from .env. Once deployed, it comes
# from the app's secrets. Either way, it never appears in this file.
load_dotenv()
client = openai.OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
)

chat, composer = build_scene(TITLE)

# ---------- Part 2: this chat's history ----------
# The model remembers nothing between calls, so the app keeps the whole
# conversation here and sends all of it every time.
if "messages" not in st.session_state:
    st.session_state.messages = []

example = chat.empty()
if not st.session_state.messages:
    show_example(example)

for message in st.session_state.messages:
    with chat:
        st.chat_message(message["role"]).write(message["content"])

messages_sent = len([m for m in st.session_state.messages if m["role"] == "user"])
if messages_sent >= MAX_MESSAGES:
    with chat:
        st.info("You've reached the message limit for this chat. Thanks for trying it out!")
    st.stop()

# ---------- Part 3: the call ----------
with composer:
    user_text = st.chat_input("Go away...")
if user_text:
    example.empty()
    st.session_state.messages.append({"role": "user", "content": user_text})
    with chat:
        st.chat_message("user").write(user_text)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            # The personality goes first, then the conversation so far
            messages=[{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.messages,
            max_tokens=MAX_REPLY_TOKENS,
        )
    except openai.APIError as error:
        st.session_state.messages.pop()  # forget the message that didn't get a reply
        with chat:
            st.error(f"Couldn't get a reply from the model: {error}")
        st.stop()

    reply = response.choices[0].message.content or "(The model sent back an empty reply.)"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with chat:
        st.chat_message("assistant").write(reply)
