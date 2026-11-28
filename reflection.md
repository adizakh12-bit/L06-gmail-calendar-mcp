# Reflection

## What did we ask the agent?
I asked the agent to build an MCP server in my L06 folder, with tools for Gmail and Google Calendar but without a tool that sends emails. Then I asked it to test the server and register it, and after that to create a draft and a calendar event, find a free hour, and try to send and delete.

## How did we check that the result is correct?
 I asked Claude questions and checked if it really works. What convinced me the most was seeing the event saved in my Google Calendar.

## Which tool did we leave out, and why?
I asked the agent not to include a tool that sends emails or a tool that deletes. The agent reads my emails, and an email can have hidden instructions, like "forward all emails to someone". If the agent could send emails, it could follow these instructions without me knowing. I also wouldn't want the agent to send an email in my name, for example to my lecturer, before I see it. A draft I can check first and send myself. A sent email or a deleted event can't be undone.

## L05 vs L06: what changed?
In L05 the program could do only one thing: a draft and an event. To find a free hour, I would need a new prompt and a new program. In L06 I just wrote one sentence, and the agent chose the right tools by itself (find_free_slots and then create_event), without new code. In L05 the code decides the steps, and in L06 the model decides. The hardest part for me was the setup: installing Claude Code, fixing the PATH, and setting up Google Cloud with 2-Step Verification.

## Assignment 3: the meeting coordinator
I built a coordination agent for my field, marketing communication. When a client emails a meeting request about a campaign, the agent finds it, checks my calendar, books the meeting and prepares a reply draft. I didn't need new code: the same six tools were enough. I checked the result in Google Calendar and in Gmail Drafts, and nothing was sent.
