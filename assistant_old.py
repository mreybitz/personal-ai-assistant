"""Your assistant's personality and the call to the model.

The app (streamlit_app.py) and the test runner (run_tests.py) both use
this file. That way the assistant you test is the same one that is live.
"""

import os

import openai
from dotenv import load_dotenv

# ---------- The personality ----------
# Replace the two lines between the triple quotes with the words of your
# own system prompt from streamlit_app.py. Keep the triple quotes.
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
MAX_REPLY_TOKENS = 300  # the longest reply allowed, in tokens

# The key, the provider's address and the model name come from .env in
# your Codespace, and from the app's secrets once it is deployed.
# Either way, the key never appears in this file.
load_dotenv()
MODEL = os.environ["LLM_MODEL"]
client = openai.OpenAI(
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)


def get_reply(messages):
    """Send a conversation to the model and return the assistant's reply.

    messages is a list like the one the app keeps:
        [{"role": "user", "content": "Hello"}]
    The system prompt is added here, so it is always first.
    """
    response = client.chat.completions.create(
        model=MODEL,
        # The personality goes first, then the conversation so far
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + messages,
        max_tokens=MAX_REPLY_TOKENS,
    )
    if not response.choices:
        return "(No reply. The provider sent back an empty answer.)"
    return response.choices[0].message.content or "(The model sent back an empty reply.)"
