# Coding Grinch interface artwork

The supplied reference is 1024 × 1536 pixels. `grinch-reference.webp` is a
lossless format conversion of that exact image. Its decoded RGB pixels were
compared with the original and are identical.

`grinch-clean.webp` contains the cleaned parchment and input interiors. CSS
uses only a small parchment region from this plate. The masthead, scenery,
fur frame, candy-cane border, silhouettes, and Python icon use the original
reference pixels through CSS background positioning.

The question, explanation, code, and input are real interface elements.
The initial example is presentation only and is never sent to OpenAI or
saved in the user's conversation. The first submitted message clears it.

`grinch.css` keeps the original coordinates at a 1024-pixel scene width and
adapts the chat area for smaller screens. `grinch_ui.py` embeds the artwork
to keep the interface portable without external asset requests.
