# flow-unity

The Unity module of spec-flow (a prototype). It adds to the core and takes nothing away:

| Part | Where |
|---|---|
| The brief has Feel, Tuning and Playtest instead of Database and Data flow | `template/openspec/`, `flow/propose.md`, `flow/brief-reviewer.md` |
| What the player sees or feels is tried on a sandbox scene before the brief | `skills/sandbox`, `agents/sandbox-looker.md` |
| The agent plays the game before a group's commit | `skills/playtest`, `flow/apply.md` |
| The user tries the feature by hand before the final checks | `flow/apply.md`, `flow/checks.md` |
| The check commands, slow commands and folders of a Unity project | `flow.conf` |
| The look-verifier, only for old changes with a `look/` folder | `agents/look-verifier.md` |

## Using it

1. `./install.sh <project-dir> --module unity`, then `claude plugin install flow-unity@spec-flow`.
2. In `.claude/flow.conf`: `MODULES='flow-unity'`, and delete the lines whose value should come from the module (the check
   commands, `INSTALL_CMD`, `DEPS_DIR`, `SRC_PATTERN`, `TEST_PATTERN`, `TRANSLATIONS_DIR`, `IGNORED_DIRS`).
3. Start a new session: the module registers itself at its start.

## What the project has to have

The module does not bring these yet; they are the project's own:

- `scripts/check.sh` (the EditMode tests), `scripts/check-final.sh` (EditMode, then PlayMode), `scripts/clone-library.sh`;
- `scripts/unity/`: `compile.sh`, `test.sh <EditMode|PlayMode> [<filter>]`, `try.sh [<scene>]`, `play.py`, `editor_cli.py`,
  `frame_sheet.py`;
- `.claude/rules/unity.md` (with "Sandbox", "Speed" and "Shared pieces"), `.claude/rules/tuning.md`,
  `.claude/rules/testing.md` (with "What the user notices stays checked"), and `docs/tuning.md`.
