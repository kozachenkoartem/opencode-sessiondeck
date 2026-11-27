# OpenCode SessionDeck

SSH-friendly terminal dashboard for monitoring and switching between OpenCode
sessions running in tmux.

- One place for your running agents, organized by workspace and directory.
- See working, idle, waiting, pending approval, parked, stopped, and unreachable states.
- Approve once or deny a tool request directly from the dashboard.
- Keep the real OpenCode TUI for prompts, questions, and editing.
- Disconnect and reconnect over SSH without stopping the agents.
- Completed sessions disappear from the active view; their records can be
  inspected and cleared without deleting OpenCode history.
- Park inactive work to release its tmux/OpenCode runtime without losing the
  task or conversation; resume it explicitly when needed.

## Requirements

- Linux, Python 3.12+, tmux (tested with 3.4), a UTF-8 terminal.
- **OpenCode 1.19.2** on `PATH`. Other versions are not supported yet.

## Install

```sh
pipx install --python python3.12 .
```

For development:

```sh
uv venv --python python3.12
uv pip install -e '.[dev]'
```

## Start

```sh
sessiondeck start --workspace work --directory ~/projects/app --title "Review changes"
sessiondeck start --workspace work --directory ~/projects/app --title "Plan tests" --agent plan --prompt "Prepare an implementation plan."
sessiondeck start --workspace personal --directory ~/projects/home
sessiondeck
```

`start` creates an OpenCode backend and TUI in a persistent tmux window. Pass
`--prompt` to begin work immediately; `--agent` selects the OpenCode agent for
that prompt. Without `--prompt`, select the session in the dashboard and enter
your message in OpenCode. A project appears after its first session is registered.

**Layout-independent shortcut: `Ctrl+Space`.** From an agent it returns to the
list; from the list it detaches your terminal. The agents keep working in both
cases. `Ctrl-b`, then `d` remains available as an alternative.
Run `sessiondeck` again from another SSH terminal, including your phone.

The dedicated socket is `opencode-sessiondeck`; your regular tmux server is
not modified. All clients share the selected window in v1.

To resume an existing conversation, its ID is enough; SessionDeck looks up
the original project directory:

```sh
sessiondeck start --workspace work --session SESSION_ID
```

Let the old agent finish and exit its original instance before resuming. This
restores the saved conversation, not an in-flight model request or tool process.

## Event Integration

Deliver an external event to a live managed OpenCode conversation:

```sh
sessiondeck api v1 prompt SESSION_ID --text 'GitLab: reviewer requested changes: https://gitlab.example/MR/1'
```

The command uses OpenCode's normal message queue: a busy agent receives the
message after its current response stops. It never switches tmux windows or
interrupts work. Success returns JSON with `state: "queued"`, the managed
SessionDeck ID, and the OpenCode session ID.

The command returns a JSON error and non-zero exit status when the conversation
is not managed, its pane is stopped, or its backend is unavailable. Event
handlers should treat that result as a notification to the user rather than
attempting to create or resume a session automatically.

### Session Status Updates

An agent can publish a concise status for its current SessionDeck pane. The
dashboard shows it in the `Update` column.

```sh
sessiondeck api v1 status --text "Running focused unit tests"
```

Run this command only inside a SessionDeck-managed tmux pane. Status text is
limited to 160 characters and cannot target another session.

## Parking And Archive

`p` parks the selected idle native session after confirmation. Its tmux/OpenCode
runtime is stopped, but the task remains visible in its original `Work` or
`Personal` workspace as `parked`; selecting it resumes the saved OpenCode
conversation. Parked sessions have no dashboard worker, OpenCode polling, or
event stream.

SessionDeck also checks every five minutes for native sessions that have been
idle for at least 72 hours. It validates that every conversation sharing their
runtime is still idle before parking the group. Active, waiting, approval-pending,
retrying, and unreachable sessions are never automatically parked.

`X` unloads a session into the archive. Press `H` to view the 20 most recently
active archived records across workspaces; selecting one explicitly restores its
saved OpenCode conversation in its original workspace.

## Navigation

| Key | Action |
| --- | --- |
| `1` / `2` / `3` | Work / Personal / All project groups |
| Arrows, `Enter` | Choose a directory, then open its OpenCode session |
| `Escape` / `Backspace` | Back to directories |
| `a` / `d` | Allow the displayed permission once / deny it |
| `n` | Show the next pending permission |
| `r` | Refresh the current workspace |
| `R` | Retry automatic recovery |
| `N` | Create a named session; browse a directory from the project list |
| `C` | Continue a saved OpenCode session in the selected directory |
| `p` | Park the selected idle session and stop its runtime |
| `X` | Unload a session into the archive without deleting its OpenCode history |
| `g` | Toggle grouped and flat session lists |
| `h` | Show/hide completed sessions |
| `H` | Show/hide the separate archive view (20 latest records) |
| `c` | Archive completed records in the current workspace/directory view |
| `Ctrl+Space` | Agent → dashboard; dashboard → detach |
| `Ctrl+Q` | Detach the current terminal |
| `Ctrl-b d` | Alternative: agent → dashboard; dashboard → detach |

`d` alone is a permission decision; `Ctrl+Space`, `Ctrl+Q`, and `Ctrl-b d`
are handled by tmux. Questions are visible in the dashboard but answered inside
OpenCode. At narrow widths, the table and details stack vertically and can be
scrolled. Pending permissions and questions from OpenCode subagents are shown
on their root SessionDeck session.

Cleanup rechecks that a session is completed; working and temporarily
unreachable agents are retained.

## Integrate your launcher

An existing launcher can use the [local registration API](docs/registration-api.md).
SessionDeck does not depend on GitHub, GitLab, or an MR-specific launcher.

Plain terminals and arbitrary tmux servers are not auto-discovered: launch in
the managed runtime and explicitly register the OpenCode endpoint, conversation
and pane. Additional conversations created with OpenCode's `/new` also need
registration; a registered binding is not silently changed to another conversation.

See [usage and recovery](docs/usage.md) and [verification](docs/verification.md).

See [the architecture and design](docs/design.md).
