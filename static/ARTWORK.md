# Coding Grinch interface artwork

The supplied reference is 1024 × 1536 pixels. `grinch-reference.webp` is a
lossless format conversion of that exact image. Its decoded RGB pixels were
compared with the original and are identical.

`grinch-clean.webp` contains the cleaned parchment and input interiors. CSS
uses only a small parchment region from this plate. The masthead, scenery,
fur frame, and candy-cane border use the original
reference pixels through CSS background positioning.

The Code Tutor questions, replies, code, and input are native chat elements.
Questions align right; replies use the approved Grinch sender artwork,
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

`grinch-sender.png` is the approved transparent single-line artwork: the
Wild Tufts Grinch icon, cream "Coding" and Swept Fur "Grinch" lettering,
and the smooth red underline. The generated PNG bytes are preserved.
It identifies each AI reply at the requested 120-pixel width and keeps the
accessible name "Coding Grinch". CSS contains the whole artwork at its
original 2172:724 aspect ratio without clipping the fur, icon, or underline.
