# Coding Grinch interface artwork

`grinch-scene.png` is the single 1024 x 1536 background used by the page.
It is a clean plate of the approved festive scenery, with blank parchment
and a blank dark input interior for the real chat widgets. The fur title,
frame, snow, candy-cane bar, mountain and houses are all on the same plate.
CSS draws it once on the scene container. Transparent layout sections retain
their original heights, message inset and input positioning. There are no
separate scenery masks to double the outlines or crop the left snow cap.

The upper-right peak is blank in the unified plate. The original small Grinch
is displayed from `grinch-reference.webp` through `grinch-peak-mask.svg`.
This mask traces only the figure's connected dark outline in the original
image: 522 pixels within bounds (892, 103) to (920, 141). It excludes the
separate mountain pixels and all surrounding moon and snow. The CSS source
window starts at (884, 94) and scales with the scene. The original pose is
not redrawn, and there is no rectangular terrain patch or feathered ridge.

The Code Tutor questions, replies, code, and input are native chat elements.
Questions align right; replies have a small Grinch face beside the answer,
wide code panels, icon-only Copy actions, and a retry icon on the latest
actual reply. Button names remain available to screen readers and hover
labels explain each action. Code explanations also offer a download icon
that saves the full answer and code as UTF-8 Markdown without calling the AI.

`anti-christmas.png` is a generated transparent storybook emblem: a crooked
lime tree crossed out in red. It is centered in the empty conversation and
clears when the first question or code file is submitted. It never enters
the conversation history or the OpenAI request. It is separate from the
background plate so it disappears without leaving a second baked-in emblem.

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
PNG bytes are preserved. It sits over `grinch-avatar-badge.png`, a generated
parchment disk with burgundy trim and a continuous green fur border. The
complete badge appears at 60 x 60 pixels within its original 40-pixel layout
column, keeping the answer in the same position. The face fits inside the
border, and "Coding Grinch" remains available to screen readers.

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
  Its original peak silhouette is shown through the traced figure mask.
- `grinch-clean.webp` contains an earlier cleaned parchment and input plate.
- `grinch-title-fur.png` contains the generated storybook fur title treatment,
  which is already present in the unified scene.
- `grinch-sender.png` retains the previous single-line nameplate artwork.
- `grinch-scenery.png` is the approved scenery source for the unified scene.
  It has festive side houses, a snowy mountain without houses, one restored
  foreground mountain hump, a large broken present at the lower left,
  curved solid Grinch footprints without separate toe marks, gifts and
  broken ornaments. The foreground green curl and stray gold cap are removed.
  Its baked-in chat emblem and input controls were removed from the unified
  plate to leave room for the real UI. The bar keeps its dimensions, controls
  and positioning.
