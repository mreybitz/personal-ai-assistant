# PROMPT EXPERIMENTS

This is my experiment log for Project 1, Milestone 2.

## How to run an experiment

1. Open `experiment.py`.
2. Paste your current system prompt into `SYSTEM_PROMPT_A`.
3. Paste it again into `SYSTEM_PROMPT_B`, then change ONE thing.
4. Put two or three test messages in `TEST_INPUTS`.
5. In the terminal, run: `python experiment.py`
6. Read the replies. Each prompt answers each message three times.
7. Fill in one experiment below.
8. If B was better, B becomes your new `SYSTEM_PROMPT_A` for the next experiment.

When all three experiments are done:

1. Copy your winning prompt into `SYSTEM_PROMPT` in `streamlit_app.py`.
2. Commit your changes.
3. Click Sync. Commit alone does not update your live app.
4. Open your live URL and check that the assistant uses the new prompt.

Milestone 2 is done when this file has three experiments filled in and your winning prompt is live.

---
### Experiment 1: Instructions
---
**The one thing I changed:**

I added a line to make sure that the chatbot doesn't answer questions unrelated to code and instead, have it respond with an insult relating to the request and then excuse itself because it has a dinner date with itself.

**Test messages I used:**

1. "How do I fix my car?"
2. f"\n\n{CODE_TO_EXPLAIN}""

**What happened across the runs:**

Prompt A: Received mixed replies when it came to test message 1. Sometimes it would say it could only answer questions about code but then other times it would provide answers about the random subject. Test message 2 often was answered in a big paragraph making it more difficult to comprehend.

Prompt B:  Did a gogreat job at not answering test message 1. It also answered test message 2 in a structured manner that was easier to digest compared to a block of text. 

One thing I did not expect: I was surprised that Prompt A would sometimes refuse to answer questions that weren't about code.

**Keep or revert, and why:**

Keep. The answers were more structured and the chatbot stayed on topic.  

---
### Experiment 2: Examples
---
**The one thing I changed:**

I added an example of how the response should be formated when a user pastes code into the question itself.

Example 1



**Test messages I used:**
I tested 3 different 

1. "How do I fix my car?"
2. f"\n\n{CODE_TO_EXPLAIN}""

**What happened across the runs:**

Prompt B exectued 

**Keep or revert, and why:**

Keep. Kept the format exactly how I requested. Making it easier to understand what a section of code does and then understanding what each line in that code does.

---
### Experiment 3: Output Constraints
---
**The one thing I changed:**

**Overall Explanation**
Explain what the complete section of code does in 2-3 short sentences. Keep each explanation concise and connect it to the code's purpose.

**Line Explanations**
Don't do another recap of what the code means. Just lpython experiment.pyist a clear & concise explanation above each line like the example:

**[Line 1 explanation in the Grinch's short, clear voice]**
[Line 1 code]
**[Line 2 explanation in the Grinch's short, clear voice]**
[Line 2 code]

**Test messages I used:**

Message 1 has a mistake. Message 2 is correct Spanish.

1. ¿Dónde es el baño?
2. Quiero practicar español para mi viaje a México.

**What happened across the runs:**

On message 1, Prompt A put the correction in a different place each time: at the start in 1 reply and in the middle of the reply in 2. Prompt B started with a "Correction:" line in 3 of 3 replies.

On message 2, Prompt A made no correction in 3 of 3 replies. Prompt B left the line out in 2 of 3 replies. In 1 reply it wrote "Correction: none".

**Keep or revert, and why:**

Keep. The correction is now easy to find, for the learner and for me when I score replies. "Correction: none" is a small problem. I will watch for it.

---
### Winning System Prompt
---
This is my first prompt plus the two changes I kept (Experiments 2 and 3).

```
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
```
