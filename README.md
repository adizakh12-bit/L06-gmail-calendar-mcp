# gmail-calendar MCP server

A small MCP server (Python, official MCP SDK / FastMCP, stdio transport)
that lets an MCP client such as Claude Code or Claude Desktop work with
your Gmail and Google Calendar.

## Tools

| Tool | What it does |
|------|--------------|
| `search_emails(query, max_results)` | Search Gmail with Gmail search syntax |
| `read_email(message_id)` | Read one email (headers + text body) |
| `create_draft(to, subject, body)` | Save a **draft** only - never sends |
| `list_events(days_ahead)` | List upcoming calendar events |
| `find_free_slots(date, duration_minutes)` | Free slots on a day, 09:00-18:00 |
| `create_event(title, start, end, description)` | Add a calendar event |

There is **no** tool that sends or deletes anything.
All calendar times use the **Asia/Jerusalem** time zone. A time without an
offset, such as `2026-12-01T10:00`, is read as Jerusalem time.

## Secrets

The server reuses the Google OAuth client and `token.json` from last week.
They stay in your private folder (for example `C:\my-private`); the server
finds it through the `GOOGLE_PRIVATE_DIR` environment variable.

- Never copy `token.json` or `client_secret*.json` into this project.
  `.gitignore` blocks them (and `credentials.json`, `.env`) just in case.
- The server never prints secrets and never opens a browser.
- When the access token expires, the server refreshes it and saves the
  new token back to `GOOGLE_PRIVATE_DIR\token.json`.
- If the refresh fails (token revoked or too old), run last week's login
  script again to create a fresh `token.json`, then restart the server.

The token must have these scopes (last week's token has them):
`gmail.modify` and `calendar`.

## Requirements

- [uv](https://docs.astral.sh/uv/) installed
- A valid `token.json` in your private folder

## Install

```powershell
cd C:\Users\user\AI-Course\L06
uv sync
```

## Run

The client starts the server itself over stdio, so you normally do not
run it by hand. To check that it starts (it then waits silently for an
MCP client; press Ctrl+C to stop):

```powershell
$env:GOOGLE_PRIVATE_DIR = "C:\my-private"
uv run server.py
```

To try the tools in the MCP Inspector:

```powershell
$env:GOOGLE_PRIVATE_DIR = "C:\my-private"
uv run mcp dev server.py
```

### Add to Claude Code

```powershell
claude mcp add --scope local --transport stdio gmail-calendar -e GOOGLE_PRIVATE_DIR=C:\my-private -- uv run --directory C:\Users\user\AI-Course\L06 server.py
```

### Add to Claude Desktop

Add this to `claude_desktop_config.json`, then restart Claude Desktop:

```json
{
  "mcpServers": {
    "gmail-calendar": {
      "command": "uv",
      "args": ["--directory", "C:\\Users\\user\\AI-Course\\L06", "run", "server.py"],
      "env": { "GOOGLE_PRIVATE_DIR": "C:\\my-private" }
    }
  }
}
```

## Files

- `server.py` - FastMCP server and the six tool definitions
- `google_auth.py` - loads and refreshes the token from `GOOGLE_PRIVATE_DIR`
- `gmail_tools.py` - Gmail search, read and draft
- `calendar_tools.py` - Calendar list, free slots and create
