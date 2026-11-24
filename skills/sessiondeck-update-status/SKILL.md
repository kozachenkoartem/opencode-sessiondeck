---
name: sessiondeck-update-status
description: Use when updating the short SessionDeck status shown for the current managed OpenCode session.
---

# Update SessionDeck Status

Run this only inside the current SessionDeck-managed OpenCode session:

```bash
sessiondeck api v1 status --text "<short status>"
```

Use a concise factual update of at most 160 characters. The command updates only the current tmux pane's SessionDeck session. Do not supply another session ID or edit SessionDeck storage directly.
