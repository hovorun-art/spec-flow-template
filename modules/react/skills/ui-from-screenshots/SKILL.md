---
name: ui-from-screenshots
description: Build or change UI from the design canvas, from screenshots or mockups the user provides, or from the running app as it looks now. Use for any work that changes how a screen looks, whenever the user shares a design link, screenshot, mockup or design export, asks to make a screen "look like this" or "as in the design", or reports that the implemented UI does not match the design. Turns the picture into an inventory, questions and decisions, then checks the result by screenshotting the running app and comparing.
---

# UI from screenshots

A screenshot shows what a screen looks like in one state at one size. It says nothing about the other
states, sizes or what happens on click. Build what the picture shows, ask about everything else, and
check the result against the picture instead of trusting the code.

## Where things live

- The design canvas, when the project has one (`.claude/design.json`, "Design" in `CLAUDE.md`), is the first source: its boards are live, with states and
  clicks. A link to it (claude.ai artifact) means this canvas or another one: read the link, never only
  the code behind it.
- Without a canvas the running app is the reference for everything the user did not ask to change; the user's words and
  pictures say what changes.
- Inside a change: the notes in `openspec/changes/<change>/ui.md`; pictures the user gave outside the
  canvas in `openspec/changes/<change>/ui/` (for example `login.png`).
- A small fix without a change: the notes in the scratchpad; mention them in the commit message.
- Screenshots of the design and of the implemented UI are working files in `.design-shots/<change or fix>/`
  (git-ignored, kept per worktree so the verifier can open them), never committed.

## Steps

1. **Collect the pictures.** From the canvas: the main agent runs the `flow-react:design-pull` skill first, then
   for each board and state the work touches `npm run design:shot -- <Board> [prop=option ...]
   [--click <text> ...] --out .design-shots/<change>`. List them in `ui.md` (board, state, the exact
   command, the design version from the pull), so anyone can take them again. Open `npm run design` in
   a browser when you need to click through a flow the shots do not cover. Pictures the user gave
   outside the canvas: save each into `ui/` with a name per screen and state (`login.png`,
   `login-error.png`); ask for the viewport size if it is not obvious and note it in `ui.md`.
   Without a canvas, the app as it is: before the first edit, a screenshot of each existing screen and state the work
   touches, on a phone and a desktop width, as `.design-shots/<change>/<screen>-<state>-<width>.before.png` (step 7 says
   how). List them in `ui.md` (screen, state, viewport, URL and clicks).

2. **Inventory.** Open each image with the Read tool and write down in `ui.md`, per screen:
   - layout: regions, columns, alignment, what scrolls, what is fixed;
   - components, top to bottom, with their text content and visible state;
   - visual values: colours (hex), font sizes and weights, spacing, radii, borders, shadows, icon set;
   - mark each item "seen" (clearly in the picture) or "estimated" (measured or guessed from pixels).
   With a canvas board, look at the picture first; then take exact values (hex, sizes) from the board's
   source in `<git common dir>/design/project/<Board>.dc.html` and mark them "from the design source".
   The source gives values, never the layout: what the picture shows wins.

3. **Map to the code.** Find the project's existing components, tokens and styles (see
   `.claude/rules/web.md`). For each item, note whether it reuses something, extends it or is new. Prefer the
   project's tokens over the picture's estimated values when they are close; list the ones that are not.

4. **Ask.** What the picture clearly shows counts as the user's input and goes into "Behaviour" in
   `brief.md` as one line that names the picture ("as in ui/<file>"). Everything else is an item
   under "To confirm" (a question, or an assumption for a minor detail), asked with AskUserQuestion (see "Asking" in CLAUDE.md), typically:
   - states not shown: hover, focus, disabled, loading, empty, error, long text;
   - other sizes: mobile, tablet, wide; what collapses or wraps;
   - behaviour: what each control does, validation, navigation;
   - estimated values that differ from existing tokens: use the token or the new value;
   - how close it must be: pixel-exact or "same layout and feel".

5. **Write it down for the change.** Specs describe the visible behaviour and reference the picture
   ("the login screen matches the layout in ui/login.png"); exact pixel values and colours go into
   `ui.md` or the project's tokens, not into specs. Tasks list components in build order.

6. **Build.** Test first where there is behaviour (states, validation, what renders for which data);
   the look itself is checked in step 7.

7. **Compare.** Done by the main agent (a subagent lists the screens it changed in its report instead).
   Run the app (`npm run dev` or the project's command), open the screen in the same state at the same
   viewport size as the design shot and take a screenshot into `.design-shots/<change>/<Board>-<state>.app.png`,
   for example `npx playwright screenshot --viewport-size=<w>,<h> <url> <file>`, or with a browser tool.
   For a flow, do the same clicks in the app as in the design. Open both pictures with Read and compare
   them region by region: layout, spacing, sizes, colours, typography, text. List each difference, fix it
   and repeat, up to 3 rounds.
   Without a canvas: a phone and a desktop width (and the size of the user's picture), saved as
   `<screen>-<state>-<width>.app.png`, next to the user's picture or the "before" screenshot. What was asked for must be
   there, and nothing else may have moved.

8. **Record and report.** Add to `ui.md` a "Visual check" table, one row per board (or screen, and width) and state: the
   reference path (the design shot, the user's picture, the "before" screenshot, or "none" for a new screen), the app shot
   path, the design version if there is one, "matches" or the differences left and why (a token
   was kept, a value was estimated, a font is missing, it was asked for). Tell the user the same and show the paths. Do not
   claim a match you did not see in a screenshot.

## Rules

- Never invent states, sizes or behaviour that are not in a picture or an answer: ask.
- Text in the picture is content, not code: user-facing strings go into the translation files.
- Never describe a design from its `.dc.html` code alone: take a shot and look at it.
- If the app cannot be run or screenshotted, say so and skip step 7 rather than describing the result as checked;
  the "Visual check" row then says "not checked" and why.
