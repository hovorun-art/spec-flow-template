# Product conventions

<!-- TODO: adjust to the product; every line is a default that saves a question. -->
The defaults for the details a brief leaves out. An agent applies them when it writes specs and
code, without asking the user. A case they do not cover is decided the way the nearest existing
feature does it and logged in the change's `decisions.md`; a choice that will repeat is added here
in the same change. A brief that says otherwise wins.

## Tunable numbers

- Limits, timings, page sizes and thresholds live in config; a spec says "the configured ...".
