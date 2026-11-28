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
12. Act as my meeting coordinator for my marketing communication work. Find the latest meeting request from a client in my email. Check my calendar for that time. If I am free, create the event and prepare a reply draft confirming it. If I am busy, do not create an event; prepare a reply draft that suggests two free times. Never send anything. Show me what you did, step by step.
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

## Assignment 3: meeting coordinator for marketing communication

My field is marketing communication. The automation: a client emails a meeting request about a campaign, and the agent coordinates it, using only this server's tools.

**Scenario:** a test email from a client ("Dana, Marketing Manager"): *"Can we meet next Tuesday at 10:00 for 45 minutes to plan the social media launch of our winter campaign?"*

**Prompt:** prompt 12 in the list above.

**What the agent did:**

1. Searched my email and found the latest client meeting request.
2. Worked out the date: next Tuesday, 1 Dec 2026, 10:00-10:45 (Asia/Jerusalem).
3. Checked my calendar and found that time free.
4. Created the event "Winter campaign - social media launch planning (Dana)" (`create_event`).
5. Prepared a reply draft confirming the meeting (`create_draft`). Nothing was sent: I check the draft and send it myself.

**Tool left out:** sending email (and deleting). The agent only prepares drafts, so a hidden instruction in a client email cannot make it send anything.

**Screenshots:**

- The request in Claude Code: the coordinator prompt, and the agent choosing the server's `search_emails` tool.

   ![Coordinator request](screenshots/5a-coordinator-request.png)

- The agent's step-by-step report (email addresses and the event link are blurred).

   ![Coordinator steps](screenshots/5-coordinator-steps.png)

- Result in Google Calendar: the meeting on Tuesday, 1 Dec, 10:00-10:45.

   ![Coordinator calendar event](screenshots/6-coordinator-calendar-event.png)

- Result in Gmail: the reply draft to the client, not sent.

   ![Coordinator reply draft](screenshots/7-coordinator-reply-draft.png)

## AI Use Declaration

- The code and this README were written by Claude Code (Anthropic) from my prompts (listed above).
- I used Claude (chat) to guide me step by step, to help write reflection.md, and to prepare the screenshots.
- I ran and checked every step myself and approved every action of the agent.
