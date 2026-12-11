# Product conventions

<!-- TODO: adjust to the product; every line is a default that saves a question. -->
The defaults for the details a brief leaves out. An agent applies them when it writes specs and
code, without asking the user. A case they do not cover is decided the way the nearest existing
feature does it and logged in the change's `decisions.md`; a choice that will repeat is added here
in the same change. A brief that says otherwise wins.

## Names

- Stored trimmed, 1 to 100 characters.
- Unique, ignoring letter case and surrounding spaces.
- A refused name says why, next to the field: taken, or the wrong length.

## Lists

- Sorted by name unless time is the point (a journal: newest first).
- A search matches text contained in the name, ignoring letter case.
- An empty list or a search with no match says so.
- A long list on the server comes in pages of a configured size with a cursor.

## Archive, not delete

- Nothing is hard-deleted: it is archived and can be restored.
- A "delete" is a hidden state, never a removal: only an archived thing can be deleted (`deleted_at`);
  it is read as unknown by id, left out of every list, cannot be restored and frees its name, while
  its rows and the history that points at it stay.
- An archived thing is offered in no choice and no search.
- A thing that is in use cannot be archived; the refusal says what uses it.

## Quantities

- A number of zero or more; decimals are allowed.
- "No quantity yet" is its own state, shown as a dash, and adds nothing to a total.
- A physical quantity with a unit is a typed field of its own and carries its unit in its name
  (`weightKg`); it is above zero, and empty when unknown. A logical classification is a tag. Code that
  computes never reads a value a user can rename or delete.

## Editing

- Edits are made in a draft the server does not see until "Save"; "Save" is disabled without
  changes and shows their number; "Cancel" drops the draft.
- A draft is saved as a whole, in one transaction: everything or nothing.
- A save based on data that changed meanwhile is refused, and the screen offers to reload.

## Failures

- Server: `400 VALIDATION_FAILED` for bad input, `404 NOT_FOUND` for an unknown id,
  `409 CONFLICT` for a taken name, a wrong state or a thing in use. A refused action changes nothing.
- Web: a short message next to the action that failed; nothing fails silently.
- Two actions that exclude each other at the same moment: one of them is refused.

## Tunable numbers

- Limits, timings, page sizes and thresholds live in config; a spec says "the configured ...".

## Database

- Tables and columns are snake_case; ids are uuid; times are `timestamptz(3)`.
- A foreign key gets an index when the code queries by it; cascades only from a parent to rows that
  have no meaning without it.
- A rule the data must always keep (a quantity of zero or more, one active row per owner) is a
  database constraint, not only a check in code.

## Screens

- Every string shown to a user comes from `locales/`, never from code.
- A delete or archive button sits on the left of its row of actions, in red text. In the confirm of a
  delete it is the last, main button, filled bright red.
- All of a dialog's buttons sit in one row in its footer, never wrapped or stacked, on a phone too:
  the safe one first (it holds the focus, Escape and a click outside do the same), the main one last.
