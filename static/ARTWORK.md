# Coding Grinch interface artwork

`grinch-scenery.png` is the supplied 1024 x 1536 artwork, displayed directly
and in full on the scene container with `background-size: contain`. Its PNG
bytes are unchanged. SHA-256:
`c9b51e3b62905b0c4eb791bc70edfef9e65fce87c234032a92dcda28b198ae0e`.
The title, silhouette, moon, mountain, fur frame, houses and foreground all
come from this one image. No cropped artwork overlays are drawn.

The supplied picture already includes the empty-chat emblem. It appears
once, with the native placeholder retaining its accessible description.
After the first message, a CSS parchment surface inside the chat area covers
the emblem so conversation text stays readable. That surface uses only a
color gradient, with no image crop or regenerated artwork. The functional
input covers the picture's baked-in controls inside the same candy-cane bar.

The Code Tutor questions, replies, code, and input are native chat elements.
Questions align right; replies have a small Grinch face beside the answer,
wide code panels, icon-only Copy actions, and a retry icon on the latest
actual reply. Button names remain available to screen readers and hover
labels explain each action. Code explanations also offer a download icon
that saves the full answer and code as UTF-8 Markdown without calling the AI.

The empty-state emblem never enters conversation history or the OpenAI
request. `anti-christmas.png` is retained as a source asset but is no longer
drawn separately over the emblem in the supplied background.
`anti-christmas-favicon.png` is the browser tab version of that emblem, with
a white fill inside the red circle and transparency outside the artwork.
It is set through Streamlit's page configuration. The original emblem and
the supplied full-page background are unchanged.

`grinch.css` keeps the original coordinates at a 1024-pixel scene width and
adapts the chat area for smaller screens. `grinch_ui.py` embeds only the
active artwork to keep the interface portable without external asset requests.
It discovers local image and mask URLs from the current CSS on each run.
The cache follows CSS content plus each asset's name, modification time and
size, so newly deployed artwork cannot be omitted by an older filename list.

`crumpit-send.webp` is the generated Mount Crumpit Dispatch send-button
artwork: a burgundy wax seal, lime upward arrow, and snowy cap on transparent
alpha. It decorates the native accessible submit button and retains its
keyboard, focus, and disabled behavior.

`grinch-avatar.png` is the face-only version of the approved artwork, with
the black silhouette, lime eyes, and grin on transparent alpha. Its original
PNG bytes are preserved. Only the head is displayed beside AI replies, at
the same size and position as before. Its 40-pixel layout column and visual
scale remain unchanged, and "Coding Grinch" stays available to screen readers.
`grinch-avatar-badge.png` is retained as an unused source asset; its outer
ring and parchment disk are no longer drawn.

The question bar uses Streamlit's native code-file attachment control.
Its selected-file preview stays inside the bar without changing the
illustrated page dimensions or the chat-only scrolling behavior.
The preview uses dark filename text on a light parchment-green chip, with
the full filename available on hover. The text field has its own bounded
viewport beside the chip, so long questions cannot run behind attachments
or the send button.

Original source assets are retained for reference:

- `grinch-reference.webp` is a lossless conversion of the supplied 1024 x 1536
  reference. Its decoded RGB pixels were compared with the original and are identical.
- `grinch-peak-mask.svg` retains the previous silhouette mask and is not used.
- `grinch-scene.png` retains the previous edited plate and is not used.
- `grinch-clean.webp` contains an earlier cleaned parchment and input plate.
- `grinch-title-fur.png` contains the earlier storybook fur title treatment.
- `grinch-sender.png` retains the previous single-line nameplate artwork.
