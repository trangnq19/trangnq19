# 1. Architecture

## Components

| Layer | Choice | Why |
|---|---|---|
| Front end | React + TypeScript single-page app, built with Vite | One app for three products; each heavy view and each data file is its own lazy-loaded chunk |
| API | Express, deployed as a single serverless function | One codebase for every route; the platform scales it to zero when idle |
| Storage | Postgres for entities (users, projects, insights, surveys, interviews) plus one JSONB key-value table for app state | Entities need queries and constraints; small app state does not need a table per setting |
| Files | Object storage with short-lived signed links | Audio and attachments never pass through the API body limit |
| Batch | Python generators run by an orchestrator every morning | Heavy SQL runs once a day, not once per viewer |
| Assistants | MCP server exposing a few read tools | Teams can ask an LLM about insights and metrics through the same permissions as the app |

## How a request flows

```mermaid
sequenceDiagram
    participant U as Viewer
    participant E as Edge middleware
    participant S as Static host
    participant A as API function
    participant D as Postgres

    U->>S: GET / (app shell, no data)
    U->>A: POST /api/login
    A->>D: check user, role, enabled features
    A-->>U: session cookie (signed token, 7 days)
    U->>E: GET /assets/data-*.js (number chunk)
    E->>E: verify token signature and expiry
    E-->>U: chunk, or 401
    U->>A: GET /api/insights (Bearer token)
    A->>A: role check + feature check
    A->>D: query
    A-->>U: JSON
```

## Protecting the numbers

The dashboard data is shipped as JavaScript chunks, so a static host would serve them to anyone who knows the URL. Two rules close that gap:

1. **Data lives in separate chunks.** Number files are never bundled into the app shell. The shell loads them only after login.
2. **The edge checks the session before serving a data chunk.** It verifies the token's signature and expiry, not just that a cookie is present. A cookie's presence proves nothing; anyone can set one.

A side effect worth planning for: the middleware matches chunks by file-name pattern, so a view whose name happens to start like a data file gets blocked too. Name data chunks with a prefix no component will ever use.

## Roles and features

Access is two-dimensional:

| Dimension | Values | Checked where |
|---|---|---|
| Role | admin · manager · member | Every write route; approval steps (for example, promoting an interview finding to an insight) |
| Feature | one flag per module (dashboard, cube space, research, interviews, …) | Every route of that module, and the navigation |

Features are stored per user, so a stakeholder can see the dashboard without seeing raw interviews.

## Deploy

```mermaid
flowchart LR
    G[Generators] --> F[Data files in the repo] --> C{Quality gate} -- pass --> B[vite build] --> V[Deploy]
    C -- fail --> S[Stop. Live site keeps yesterday's build]
```

Data and code ship together in one build. That makes every deploy reproducible: a given build always shows the same numbers, and rolling back code also rolls back data.
