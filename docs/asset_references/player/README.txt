RUTE KAMPUS: JALAN PULANG — CHARACTER ASSETS v1

Character design: male university student, short messy black hair, maroon hoodie, black backpack, black jeans, white sneakers, no helmet.
Art style: stylized 2D cartoon with dark outlines and cel shading.

SPRITE SHEETS
- Idle_spritesheet.png: 4 frames
- Walk_spritesheet.png: 6 frames
- Jump_spritesheet.png: 4 frames
- Hurt_spritesheet.png: 3 frames
- Death_spritesheet.png: 5 frames

Each frame cell is 229 x 229 pixels. Sheets are horizontal and have transparent RGBA backgrounds.
Individual frames are also included in folders named Idle, Walk, Jump, Hurt, and Death.

CONSTRUCT 2 IMPORT NOTES
1. Add a Sprite object and open the animation editor.
2. Set the animation name to match the sheet (Idle, Walk, etc.).
3. Import the corresponding horizontal sprite sheet and split it into frames of 229 x 229 pixels (or import the individual PNG frames in sequence).
4. Set looping: Idle and Walk = loop; Jump, Hurt, Death = non-looping (suggested starting point).
5. Set a consistent origin point near the bottom-center of each frame; adjust collision polygon to fit the character.

IMPORTANT
These are generated concept-production sprites. Inspect frame edges and animation continuity in Construct 2 before final use. The background is transparent; unused trailing cells were omitted from each animation sheet.
