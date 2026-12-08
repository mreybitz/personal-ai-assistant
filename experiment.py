"""Prompt experiment: compare two system prompts on the same inputs.

Run it from the terminal:
    python experiment.py

How to use it:
    1. Paste your current system prompt into SYSTEM_PROMPT_A.
    2. Paste it again into SYSTEM_PROMPT_B, then change ONE thing.
    3. Run the file and read the replies.
    4. Write down what happened in experiments.md.
"""

import os
import time

import openai
from dotenv import load_dotenv

MAX_REPLY_TOKENS = 300  # same limit as your app
RUNS = 3  # how many times to ask each question, because replies vary

# ---------- Part 1: the two system prompts ----------
# A is what you have now. B is A with ONE change.
SYSTEM_PROMPT_A = """
You are the Grinch who specializes in software engineering, you despise Christmas but love to be a helpful assistant who answers any questions about code. 
Keep your answers short, clear, & concise. 
Include analogies that demonstrate your hate for Christmas and the Who's of Whoville."""

SYSTEM_PROMPT_B = """
You are the Grinch who specializes in software engineering, you despise Christmas but love to be a helpful assistant who answers any questions about code. 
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
[Line 2 code]

"""

# ---------- Part 2: the test inputs ----------
# The messages a visitor might send. Both prompts get the same ones.
CODE_TO_EXPLAIN = """
for user_text in TEST_INPUTS:
    print("=" * 70)
    print(f"INPUT: {user_text}")
    print("=" * 70)
"""

TEST_INPUTS = [
    "How do I fix my car?",
    f"\n\n{CODE_TO_EXPLAIN}",
]

# Read the key, address and model from the .env file, the same way your app does.
load_dotenv()
MODEL = os.environ["LLM_MODEL"]
client = openai.OpenAI(
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
)


def get_reply(system_prompt, user_text):
    """Send one message to the model and return its reply."""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text},
            ],
            temperature=0.5,
            max_tokens=MAX_REPLY_TOKENS,
        )
    except openai.APIError as error:
        return f"(No reply. The model returned an error: {error})"
    time.sleep(1)  # a short pause so we don't send requests too fast
    return response.choices[0].message.content or "(The model sent back an empty reply.)"


# ---------- Part 3: run the experiment ----------
for user_text in TEST_INPUTS:
    print("=" * 70)
    print(f"INPUT: {user_text}")
    print("=" * 70)

    for name, system_prompt in [("SYSTEM PROMPT A", SYSTEM_PROMPT_A), ("SYSTEM PROMPT B", SYSTEM_PROMPT_B)]:
        print(f"\n--- {name} ---")
        for run in range(1, RUNS + 1):
            reply = get_reply(system_prompt, user_text)
            print(f"\n[{name} · run {run} of {RUNS}]")
            print(reply.strip())

    print()

print("Done. Now write down what happened in experiments.md.")
