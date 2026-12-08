# Coding Grinch interface artwork

The supplied reference is 1024 × 1536 pixels. `grinch-reference.webp` is a
lossless format conversion of that exact image. Its decoded RGB pixels were
compared with the original and are identical.

`grinch-clean.webp` contains the cleaned parchment and input interiors. CSS
uses only a small parchment region from this plate. The masthead outside
the word "Grinch", fur frame, and candy-cane border use the original
reference pixels through CSS background positioning. Scenery overlays are
restricted to the mountain village, outer houses, and snow below the input.

The Code Tutor questions, replies, code, and input are native chat elements.
Questions align right; replies have a small Grinch face beside the answer,
wide code panels, icon-only Copy actions, and a retry icon on the latest
actual reply. Button names remain available to screen readers and hover
labels explain each action. Code explanations also offer a download icon
that saves the full answer and code as UTF-8 Markdown without calling the AI.

`anti-christmas.png` is a generated transparent storybook emblem: a crooked
lime tree crossed out in red. It is centered in the empty conversation and
clears when the first question or code file is submitted. It never enters
the conversation history or the OpenAI request.

`grinch.css` keeps the original coordinates at a 1024-pixel scene width and
adapts the chat area for smaller screens. `grinch_ui.py` embeds the artwork
to keep the interface portable without external asset requests.

`crumpit-send.webp` is the generated Mount Crumpit Dispatch send-button
artwork: a burgundy wax seal, lime upward arrow, and snowy cap on transparent
alpha. It decorates the native accessible submit button and retains its
keyboard, focus, and disabled behavior. The surrounding page art is unchanged.

`grinch-avatar.png` is the face-only version of the approved artwork, with
the black silhouette, lime eyes, and grin on transparent alpha. Its original
PNG bytes are preserved. It sits over `grinch-avatar-badge.png`, a generated
parchment disk with burgundy trim, a green fur border, and a snowy cap. The
complete badge appears at 60 x 60 pixels within its original 40-pixel layout
column, keeping the answer in the same position. The face fits inside the
border, and "Coding Grinch" remains available to screen readers.
`grinch-sender.png` retains the previous single-line nameplate artwork.

`grinch-title-fur.png` contains the generated storybook fur treatment for
the main title. The masthead overlays only the clipped region around the
word "Grinch"; the rest of the page continues to use the reference artwork.

The question bar uses Streamlit's native code-file attachment control.
Its selected-file preview stays inside the bar without changing the
illustrated page dimensions or the chat-only scrolling behavior.
The preview uses dark filename text on a light parchment-green chip, with
the full filename available on hover. The text field has its own bounded
viewport beside the chip, so long questions cannot run behind attachments
or the send button.

`grinch-scenery.png` is an edited 1024 x 1536 plate with Grinch footprints,
broken ornaments and abandoned presents in the foreground snow, festive
lights and garlands on the side houses, and a snowy mountain without houses.
The latest approved version adds a large broken present at the lower left,
restores one foreground mountain hump, and uses solid curved Grinch-foot
impressions without separate toe marks. The green foreground curl and
stray gold cap beside the red bauble remain removed. CSS uses only these scenery regions, including
a small patch outside the bar's left edge. The message bar retains its
original reference background, borders, dimensions, controls, and positioning.
