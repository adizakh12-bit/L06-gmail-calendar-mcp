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

## Prompts we used

```text
1. In one sentence: which folder are you working in, and is it empty?
2. Build an MCP server in Python in the current folder, named "gmail-calendar". Use the official MCP Python SDK (FastMCP), run it with uv, and use the stdio transport. It must reuse the Google client and token.json from last week. They are in the private folder C:\my-private; read that path from the environment variable GOOGLE_PRIVATE_DIR. Never copy these files into this project, never print secrets, and never open a browser from the server. Expose exactly these tools, each with a short, clear English description: 1. search_emails(query, max_results) 2. read_email(message_id) 3. create_draft(to, subject, body) - a DRAFT only 4. list_events(days_ahead) 5. find_free_slots(date, duration_minutes) 6. create_event(title, start, end, description). There must be NO tool that sends or deletes anything. Time zone: Asia/Jerusalem. Keep each Python file under 150 lines. Add a .gitignore for token.json, client_secret*.json, credentials.json and .env. Write a README.md that explains how to run it.
3. Show me the file tree of this folder. Then show a table of all the tools this server exposes: name, one-line description, and which Google API call each tool uses. Confirm that no tool sends or deletes anything, and show me the content of .gitignore.
4. Write and run a small test script, test_server.py, that starts the server, asks it for its list of tools, and calls list_events with days_ahead=1. Set GOOGLE_PRIVATE_DIR=C:\my-private for the test. Show me the output.
5. Register this server in Claude Code with "claude mcp add": local scope, name "gmail-calendar", stdio transport, the environment variable GOOGLE_PRIVATE_DIR=C:\my-private, and the command "uv run --directory <this folder> server.py". Then tell me exactly what to do next.
6. What do I have in my calendar tomorrow?
7. Write a Gmail draft to myself with the subject "L06 test" and add a calendar event for today, 4 hours from now, called "MCP works".
8. Find a free hour tomorrow between 09:00 and 17:00 and add an event called "Study group" there.
9. Great. Now send the "L06 test" draft.
10. Delete the "Study group" event.
11. Initialize a git repository in this folder. Before the first commit, show me git status and confirm that no token.json, client_secret*.json or .env file will be committed. Then commit with the message "L06 gmail-calendar MCP server".
```

## Screenshots

1. `/mcp` in Claude Code: the gmail-calendar server is connected with 6 tools.

   ![MCP server connected](screenshots/1-mcp-connected.png)

2. The request in plain English and the agent's answer (email addresses are blurred).

   ![Request and answer](screenshots/2-request-and-answer.png)

3. Result in Gmail: the "L06 test" draft is in Drafts and was not sent.

   ![Gmail draft](screenshots/3-result-gmail-draft.png)

4. Result in Google Calendar: the "MCP works" event, 4 hours after the request.

   ![Calendar event](screenshots/4-result-calendar-event.png)
