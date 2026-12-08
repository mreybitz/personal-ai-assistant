"""Your first call to a language model.

Run it from the terminal:
    python first_call.py
"""

import os

from dotenv import load_dotenv
from openai import OpenAI

# Read the provider settings from the .env file.
# The key never appears in this file.
load_dotenv()
MODEL = os.environ["LLM_MODEL"]
client = OpenAI(
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)

# The conversation is a list of messages. The system message sets the
# assistant's personality; the user message is what you're asking.
messages = [
    {"role": "system", "content": "You are a grumpy pirate. Answer in one or two sentences."},
    {"role": "user", "content": "What's the best way to learn to code?"},
]

response = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    max_tokens=200,  # the most the reply can be, measured in tokens
)

print(response.choices[0].message.content)

# Want to see everything that came back, not just the reply?
# Remove the # from the line below and run the file again.
# print(response.model_dump_json(indent=2))