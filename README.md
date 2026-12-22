# claude-mac-control

A Claude Code skill and a tiny MCP bridge for driving a Mac **visibly and safely** by screenshot,
mouse and keyboard.

- `skills/mac-gui-control/SKILL.md` – precise working rules for Claude: look before every action,
  verify after it, never type secrets, never confirm payments or deletions, stop when paused.
- `bridge/mcp_server.py` – an MCP server (stdio, Python standard library only, ~120 lines) that
  forwards Claude's tool calls to a local agent app on `127.0.0.1`.
- `docs/local-api.md` – the small HTTP contract that agent app must implement, with the safety
  rules it must follow (loopback only, token, pause switch, visible pointer, no content in logs).

Nothing leaves your Mac. No cloud service, no third-party packages.

## Setup

### 1. Install the skill

```bash
git clone https://github.com/jwilke2101-tech/claude-mac-control.git
mkdir -p ~/.claude/skills
cp -R claude-mac-control/skills/mac-gui-control ~/.claude/skills/
```

Claude Code picks it up in the next session. The skill also works with other screenshot/click
tool sets, not only this bridge.

### 2. Run a local agent app

The bridge needs an app that answers the endpoints in [`docs/local-api.md`](docs/local-api.md).
It needs two macOS permissions, granted once by you in
**System Settings → Privacy & Security**:

1. **Accessibility** – for mouse and keyboard events
2. **Screen & System Audio Recording** – for screenshots

Create the token file the app and the bridge share:

```bash
mkdir -p ~/.macagent && chmod 700 ~/.macagent
python3 -c "import secrets; print(secrets.token_hex(32))" > ~/.macagent/agent.token
chmod 600 ~/.macagent/agent.token
```

### 3. Connect Claude Code

```bash
claude mcp add macagent -- /usr/bin/python3 -I "$PWD/claude-mac-control/bridge/mcp_server.py"
```

Optional environment variables: `MACAGENT_PORT` (default `8470`),
`MACAGENT_TOKEN_FILE` (default `~/.macagent/agent.token`).

Tools: `screenshot`, `screen_info`, `mouse_move`, `click`, `double_click`, `right_click`,
`drag`, `scroll`, `type_text`, `press_key`.

### 4. Check it

Ask Claude: *"Take a screenshot and tell me which app is in front."*
If it answers "Mac agent unreachable", the app is not running or the token file is missing.

## Security

- Anyone who can read the token file can control your Mac. Treat it like a password.
- Keep the agent on `127.0.0.1`. Do not expose the port to your network or the internet.
- Keep the pause switch within reach and revoke the two permissions when you stop using it.

## License

MIT
