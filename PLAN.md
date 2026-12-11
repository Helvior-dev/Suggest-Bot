# Plan

| Order | Task | Depends on | Verification |
|---|---|---|---|
| 1 | Record current message types and admin rules. | — | Match `SPEC.md`, README and handlers. |
| 2 | Check local delivery and bans after changes. | — | Run `python -m unittest discover -s tests -v` without Telegram. |
| 3 | Optionally test real delivery to an authorized test admin. | 2, permission | Send a disposable text and attachment and check a rejected submission. |

Independent: 1 and 2. No feature changes are scheduled.
