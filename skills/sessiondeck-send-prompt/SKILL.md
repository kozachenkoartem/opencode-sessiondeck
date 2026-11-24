---
name: sessiondeck-send-prompt
description: Use when the user asks to send a message, prompt, GitLab event, review feedback, pipeline result, or notification to an existing SessionDeck-managed OpenCode session by its session ID.
---

# Send a Message to a SessionDeck Session

Deliver a message only through the SessionDeck API. Do not attach to the tmux pane, send terminal keystrokes, interrupt the agent, or create a replacement session.

```bash
sessiondeck api v1 prompt "<OpenCode-session-ID>" --text "<message>"
```

The OpenCode session ID must begin with `ses_`. Preserve the user's message exactly, including URLs, review comments, pipeline links, and identifiers.

The API queues the message behind the agent's current response. A successful response has `"ok": true` and `data.state` equal to `"queued"`.

If the API returns `"ok": false`, report the structured error. Do not retry by creating, resuming, attaching, unloading, or stopping a session. External event handlers should notify the user about that failure.
