# Brief: <!-- change name -->

Kind: <!-- CRUD or flow -->

## Product

Goal: <!-- one sentence: what the user gets and why -->

Behaviour:
- <!-- at most 8 lines, one per thing the user will be able to do or see -->

Not doing:
- <!-- what stays out of this change -->

## Database

<!-- `Database: no change`, or: the models are already edited in the SCHEMA_FILE of .claude/flow.conf -->
Changed models:
- <!-- Model: new | + field (type, required, default) | - field | enum value -->
Migration: <!-- what happens to the rows that exist, and what is lost; "new tables only" -->

## Data flow

<!-- `Data flow: CRUD only`, or: -->
### <!-- Who does what to what, as a plain sentence -->

```mermaid
sequenceDiagram
  actor A as <!-- who starts it -->
  participant S as Server
  participant T1 as <!-- model it reads -->
  participant T2 as <!-- model it writes -->
  A->>S: <!-- what it sends -->
  S->>T1: <!-- what is read (field) -->
  rect rgba(128, 128, 128, 0.1)
    Note over S: one transaction
    S->>T2: <!-- what happens, in plain words (field or row) -->
    opt <!-- condition -->
      S->>T2: <!-- what happens (field) -->
    end
  end
```

States:
```mermaid
stateDiagram-v2
  [*] --> a
  a --> b: <!-- action -->
  b --> [*]
```
Lost: <!-- every deleted row, overwritten value or quantity that arrives nowhere, and why; or "nothing" -->

## Technical

New: <!-- new library, module, endpoint, contract or pattern: what and why; no plumbing -->
Risks: <!-- what could go wrong and how it is handled; omit if none -->
Capabilities: <!-- `capability-path` (new) or (modified), three at most -->

## To confirm

- [ ] <!-- an expensive point the user has not confirmed; empty when the brief is ready for approval -->
