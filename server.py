"""gmail-calendar MCP server (stdio).

Tools can search and read Gmail, save drafts, and read or add calendar
events. By design there is NO tool that sends or deletes anything.
Nothing is printed to stdout, because stdout carries the MCP protocol.
"""

from mcp.server.fastmcp import FastMCP

import calendar_tools
import gmail_tools

mcp = FastMCP("gmail-calendar")


@mcp.tool(description="Search Gmail with Gmail search syntax (for example "
          "'from:alice is:unread'). Returns up to max_results (1-50) "
          "emails with id, sender, subject, date and snippet.")
def search_emails(query: str, max_results: int = 10) -> list[dict]:
    return gmail_tools.search_emails(query, max_results)


@mcp.tool(description="Read one Gmail message by its id and return its "
          "headers and plain-text body.")
def read_email(message_id: str) -> dict:
    return gmail_tools.read_email(message_id)


@mcp.tool(description="Save a new email as a DRAFT in Gmail. It never "
          "sends the email; the user must review and send it themselves.")
def create_draft(to: str, subject: str, body: str) -> dict:
    return gmail_tools.create_draft(to, subject, body)


@mcp.tool(description="List events on the primary Google Calendar from "
          "now until days_ahead days from now (1-90), in Asia/Jerusalem "
          "time.")
def list_events(days_ahead: int = 7) -> list[dict]:
    return calendar_tools.list_events(days_ahead)


@mcp.tool(description="Find free time slots of at least duration_minutes "
          "on a date (YYYY-MM-DD), between 09:00 and 18:00 Asia/Jerusalem "
          "time.")
def find_free_slots(date: str, duration_minutes: int = 30) -> dict:
    return calendar_tools.find_free_slots(date, duration_minutes)


@mcp.tool(description="Create an event on the primary Google Calendar. "
          "start and end are ISO 8601 (for example 2026-12-01T10:00); "
          "times without an offset are Asia/Jerusalem time.")
def create_event(title: str, start: str, end: str,
                 description: str = "") -> dict:
    return calendar_tools.create_event(title, start, end, description)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
