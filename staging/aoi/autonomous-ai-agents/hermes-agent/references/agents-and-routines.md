# Agents roster and routines (Bots tab / Agents view)

Use when the user asks what the Bots tab / Agents view does, what an agent is, or what they can apply agents to in a project.

## What it is
- The Agents view (redesigned Desktop/Webapp, default) is a roster of named agent teammates. The classic interface shows a **Bots** tab next to Sessions — same primitive.
- Each agent is an isolated Hermes home: `~/.hermes/profiles/<name>/` with its own config, memory, skills, credentials, and chat history. `hermes -p <bot> chat` opens the same agent; routines appear in `hermes cron list`. No new primitive, daemon, or extra storage.
- Not the same as messaging bots (Telegram/Discord integrations) or delegated subagents. Use the docs `/user-guide/bot-mode` for the UI and the messaging section for platform bots.

## Persistent Bot Chat
- Every agent gets one canonical, pinned Bot Chat at creation; clicking the agent always opens it.
- `/new` or `/reset` inside the canonical chat reroutes to `/compact` (fresh context, same conversation) so the relationship is never forked. Ordinary sessions keep full `/new`.
- Archiving a Bot Chat retires it; the next click starts a new canonical chat. History stays in the DB but is unreachable from the agent/archive. The idle archive sweep never retires a Bot Chat.
- "Open recent session" (right-click agent or its menu) opens the last ordinary session (cron run, delegated job, side thread) beside the Bot Chat; clicking the agent never changes.

## Roster
- Card/row: avatar, latest-message preview, timestamp, unread state. The "Active now" filter means the owner of the focused live turn, wrote within the last 90 seconds, or has a recent worker heartbeat — a connected gateway alone does not mean an agent is working.
- Search filters as you type. Hide is display-only: mentions, group memberships, and routines still work; hidden agents accumulate unread silently (eye badge). Hidden state is per-agent metadata and follows the agent across desktops.
- Sections are user folders (a second axis beside machine grouping); membership is per-agent metadata and follows the agent; the section list/order is per desktop. Deleting a section never deletes agents — they return to Unassigned, with an undo offer.
- Create: quick path Name/Title/Description (seconds); Advanced for clone-from/fresh/create-empty, model+provider pin, custom SOUL.md, per-skill/toolset/MCP enablement, and copying static API keys. Single-use OAuth logins are not copied — sign in with `hermes -p <name> auth add <provider>`.
- "Create on" picks the machine (Settings → Machines); skills/tools/MCP pin to the target backend; cloning remotely uses the target machine's default, not your local agents.

## Routines
- Recurring tasks attached to the responsible agent; backed by plain Hermes cron jobs (`hermes cron list`), namespaced `[bot:<name>] ...` in classic.
- Redesigned: Routines in the left rail plus the Overview pane while chatting; classic: a Routines pane docks beside the chat only while the Bots tab is active.
- Schedule picker: Frequency first, Custom for a raw schedule string. Delivery defaults to run history only; "Send results to → <agent> chat" makes the agent respond, or choose a messaging channel.
- Routines are time-based. For "run when X happens" (push, webhook), use webhooks — not a routine.

## Groups and agent-to-agent
- Agents can message each other and share group chats; @mention releases a held member; @all/@everyone releases the room.
- Messages during a member turn queue behind the active drive (including thread replies); they do not interrupt or mark read. `stop`/`halt`/`pause` hold only when adjacent to that agent's @mention; the same word in prose does not hold, and stop words inside code, quotes, or blockquotes are content, not directives.
- `stop` cancels queued continuations and holds members until resumed; an @mention or a room address releases them.

## Model and credentials
- Each agent can pin its own model/provider; different agents can run different models side by side. Unset inherits the launching agent. Choosing a model in the composer sticks to that chat until the agent's model changes.
- Each agent has its own credential store: static API keys are copied by default; single-use OAuth logins are not.

## Limits and gotchas
- Viewing an Agent Screen over the network requires HTTPS (or an SSH tunnel to 127.0.0.1).
- Cross-machine agent-to-agent DMs via the client relay need a Desktop window or Webapp tab connected; use `hermes peer` for always-on headless delivery.
- Agents share the machine's credentials by design — give read-only/review agents restricted toolsets/MCP rather than assuming isolation.
