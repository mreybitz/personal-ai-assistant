# Coding Grinch interface artwork

The supplied reference is 1024 × 1536 pixels. `grinch-reference.webp` is a
lossless format conversion of that exact image. Its decoded RGB pixels were
compared with the original and are identical.

`grinch-clean.webp` contains the cleaned parchment and input interiors. CSS
uses only a small parchment region from this plate. The masthead outside
the word "Grinch", scenery, fur frame, and candy-cane border use the original
reference pixels through CSS background positioning.

The Code Tutor questions, replies, code, and input are native chat elements.
Questions align right; replies have a small Grinch face beside the answer,
wide code panels, Copy actions, and Try again on the latest actual reply.
The initial example is presentation only and is never sent to OpenAI or
saved in the user's conversation. The first submitted message clears it.

`grinch.css` keeps the original coordinates at a 1024-pixel scene width and
adapts the chat area for smaller screens. `grinch_ui.py` embeds the artwork
to keep the interface portable without external asset requests.

`crumpit-send.webp` is the generated Mount Crumpit Dispatch send-button
artwork: a burgundy wax seal, lime upward arrow, and snowy cap on transparent
alpha. It decorates the native accessible submit button and retains its
keyboard, focus, and disabled behavior. The surrounding page art is unchanged.

`grinch-avatar.png` is the face-only version of the approved artwork, with
the black silhouette, lime eyes, and grin on transparent alpha. It appears
at 60 x 60 pixels using a visual transform within its original 40-pixel
column, so enlarging it does not move the answer. "Coding Grinch"
remains available to screen readers. The generated PNG bytes are preserved.
`grinch-sender.png` retains the previous single-line nameplate artwork.

`grinch-title-fur.png` contains the generated storybook fur treatment for
the main title. The masthead overlays only the clipped region around the
word "Grinch"; the rest of the page continues to use the reference artwork.

The question bar uses Streamlit's native code-file attachment control.
Its selected-file preview stays inside the bar without changing the
illustrated page dimensions or the chat-only scrolling behavior.
