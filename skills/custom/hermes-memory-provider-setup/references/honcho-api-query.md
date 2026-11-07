# Honcho API: Querying Memory Data

## Overview

Honcho's v3 REST API stores memory as **conclusions** (directional facts from an observer peer about an observed peer), **session messages**, and **peer cards** (profile metadata). All endpoints are accessible with the Python stdlib (`urllib.request` + `json`) — no pip deps needed.

Server: `http://<honcho-server>:8000`

## Workspace isolation

Each Hermes profile gets its own workspace (`hermes`, `hermes-aegis`, `hermes-forge`, etc.). The workspace name is embedded in the URL path:

```
/v3/workspaces/{workspace}/...
```

Discover workspaces:

```python
import json, urllib.request
req = urllib.request.Request('http://<host>:8000/v3/workspaces/list',
    data=json.dumps({}).encode(), headers={'Content-Type':'application/json'}, method='POST')
workspaces = json.load(urllib.request.urlopen(req, timeout=8))
```

## API patterns

### Helper: POST wrapper

```python
import json, urllib.request, urllib.error

def post(path, body):
    """POST JSON body to the Honcho server, return parsed response."""
    req = urllib.request.Request(f'http://<host>:8000{path}',
        data=json.dumps(body).encode(),
        headers={'Content-Type':'application/json'},
        method='POST')
    try:
        return json.load(urllib.request.urlopen(req, timeout=15))
    except urllib.error.HTTPError as e:
        detail = e.read().decode()[:500]
        raise RuntimeError(f"{e.code}: {detail}")
```

### Peer cards (---card)

```python
def get_card(workspace, peer_name):
    """Fetch a peer's card (profile metadata). Returns None if no card."""
    resp = post(f'/v3/workspaces/{workspace}/peers/list', {"limit": 200})
    for p in (resp if isinstance(resp, list) else resp.get('items', [])):
        if p.get('id') == peer_name or p.get('name') == peer_name:
            return p.get('card')
    return None
```

Peer names are strings like `liam`, `hermes`, `basic-liam`, `hermes-forge`. The `id` field contains the peer name directly. Cards are JSON objects with `profile` and `bio` keys (among others).

### List conclusions (memory facts)

```python
def list_conclusions(workspace, peer_id=None, limit=200):
    """List conclusions. With peer_id, filters to those involving that peer."""
    body = {"limit": limit}
    if peer_id:
        body["peerId"] = peer_id
    return post(f'/v3/workspaces/{workspace}/conclusions/list', body)
```

Returns objects with:

| Field | Type | Example |
|---|---|---|
| `id` | string | `"YM_pKoVO6xAuhnxFws0Ej"` |
| `content` | string | `"hermes noted that official YARA Windows builds require the VC++ redistributable."` |
| `observer_id` | string | `"basic-liam"` (who observed) |
| `observed_id` | string | `"hermes"` (who was observed about) |
| `session_id` | string | `"20261103_201802_49c474"` |
| `level` | string | `"explicit"` or `"derived"` |
| `created_at` | string | `"2026-11-03T20:22:38.533341Z"` |

Note: field names use **snake_case** (`created_at`, `observer_id`, `observed_id`) — NOT `createdAt`.

#### Pagination

The server caps `limit` at **50**. Passing `{"limit": 1000}` returns 50 items with `"size": 50`. Page through all results with the `page` parameter:

```python
def iterate_conclusions(workspace, page_size=50):
    """Generator yielding all conclusions for a workspace."""
    page = 1
    while True:
        d = post(f'/v3/workspaces/{workspace}/conclusions/list',
                 {"limit": page_size, "page": page})
        items = d.get("items", [])
        if not items:
            break
        for item in items:
            yield item
        page += 1
```

Response structure (dict, not plain array):

| Key | Type | Description |
|---|---|---|
| `items` | list | Conclusion objects on this page |
| `total` | int | Total in workspace (not filtered) |
| `page` | int | Current page (1-indexed) |
| `size` | int | Items on this page (capped at 50) |
| `pages` | int | Total pages available |

**Quick total count:** pass `{"limit": 1}` and read `d["total"]`.

**Scale awareness:** the main `hermes` workspace holds ~110k conclusions; 23 workspaces total ~123k. For targeted retrieval, use `conclusions/query` (semantic, indexed) rather than full-list pagination.

**Pitfall — `peerId` filter in list is a no-op.** The `list` endpoint ignores the `peerId` body field — same `total` with or without it. Filter by peer using `conclusions/query` with directional `observer`/`observed` filters.

### Semantic search (--query)

```python
def query_conclusions(workspace, query_text, top_k=20, observer=None, observed=None):
    """Semantic search over conclusions. Directional filters required."""
    filters = {}
    if observer:
        filters["observer"] = observer
    if observed:
        filters["observed"] = observed

    body = {
        "query": query_text,
        "top_k": top_k,
        "filters": filters,
    }
    return post(f'/v3/workspaces/{workspace}/conclusions/query', body)
```

**Key requirement:** The server requires both `observer` and `observed` inside the `filters` object for semantic search. The error on missing them:

> "observer and observed must be specified for semantic search. Pass them inside the 'filters' object, e.g. {\"query\": \"...\", \"filters\": {\"observer\": \"alice\", \"observed\": \"bob\"}}"

Accepts both `observer`/`observed` and `observer_id`/`observed_id`.

**Directionality matters:** Conclusions are directional (A→B). A query with `observer="hermes", observed="liam"` will NOT return the same results as `observer="liam", observed="hermes"`. Search both directions and deduplicate by `id`.

Peer names can be short strings (`hermes`, `basic-liam`, `liam`). They match the `peerName` / `aiPeer` values in the profile's `honcho.json`.

Optional parameters in the query body:

| Field | Type | Default | Notes |
|---|---|---|---|
| `top_k` | integer (1-100) | 10 | Max results |
| `distance` | float (0.0-1.0) or null | null | Max cosine distance threshold (null = no threshold) |
| `filters` | object or null | null | Arbitrary additional filters |

### List sessions (--sessions)

```python
def list_sessions(workspace, limit=200):
    body = {"limit": limit}
    return post(f'/v3/workspaces/{workspace}/sessions/list', body)
```

Each session object has these fields:

| Field | Type | Notes |
|---|---|---|
| `session_id` | string | The session ID |
| `name` | string | Display name (human-readable) — do not look for `title` |
| `metadata` | object | Contains agent profile name, etc. Access via `.get("metadata", {}).get("name", "")` |
| `created_at` | string | Timestamp — **not** `createdAt` |
| `updated_at` | string | Last activity timestamp |

Field name pitfalls: `created_at` not `createdAt`; `name` not `title`; `metadata` not `meta`. Check the OpenAPI spec (`/openapi.json`) for the definitive schema.

## CORS and browser access

The Honcho server does not set CORS headers. A static HTML page (file:// or different origin) cannot call the API directly via fetch. Workarounds:

1. **Python script** (stdlib only) — most reliable, no deps
2. **Reverse proxy** adding CORS headers — if a lightweight wrapper is acceptable
3. **Hermes chat** — ask the orchestrator to query on your behalf

## Full client example

See `/home/liam/Projects/honcho-viewer/honcho-view.py` for a complete working implementation covering `--card`, `--sessions`, `--query`, `--peer` filter, and raw list. The script is pure stdlib, works in any Python 3, written as a thin CLI around the patterns above.

## Schema discovery

Always check the server's own OpenAPI spec before assuming field names:

```bash
curl -s http://<host>:8000/openapi.json | python3 -m json.tool | less
```

Key paths to inspect:

| Endpoint | Purpose |
|---|---|
| `/v3/workspaces/{workspace_id}/conclusions/query` | Semantic search body schema |
| `/v3/workspaces/{workspace_id}/conclusions/list` | List results schema |
| `/v3/workspaces/{workspace_id}/sessions/list` | Session objects schema |
| `/v3/workspaces/{workspace_id}/peers/list` | Peer card schema |
| `/v3/workspaces/list` | Workspace enumeration |
