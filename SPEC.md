# Suggestion Bot specification

| Implemented behavior | Acceptance |
|---|---|
| Receive text, photo, video and document submissions and forward supported content/formatting and sender identity to the configured admin. | Mock each supported message type and verify unsupported input gets a notice instead of a success reply. |
| Limit `/ban` and `/unban` to the administrator and persist bans. | Mock admin/non-admin calls; verify `banned.json` and blocked submissions. |

Submissions go to one administrator rather than a public channel; ban state is local and not shared among instances.
