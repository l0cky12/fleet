# Gmail Label Colors — The Valid Palette

Creating or updating Gmail labels with the API requires colors from a **predefined palette of exactly 20 hex values**. Any other hex value — even a valid CSS color — is rejected with `"Label color #xxxxxx is not on the allowed color palette"`.

## The 20 Valid Background Colors

Tested against the Gmail API directly (July 2026). All use `textColor: '#ffffff'` unless noted.

| Hex | Name | Good for | Text contrast |
|-----|------|----------|---------------|
| `#ac2b16` | Dark red | **Action / urgent** | white |
| `#fb4c2f` | Bright red | High priority | white |
| `#ff7537` | Orange | Alerts / medium | white |
| `#ffad47` | Light orange | Warm category | white |
| `#fad165` | Yellow | **Alerts / attention** | black — use `#000000` for readable text on this |
| `#fbe983` | Cream | Low-priority | black |
| `#16a765` | Green | **Vendor / procurement** | white |
| `#4986e7` | Blue | **Admin / reference** | white |
| `#b99aff` | Lavender | Misc / soft | white |
| `#cca6ac` | Mauve | Soft category | white |
| `#f691b2` | Pink | Personal / social | white |
| `#c2c2c2` | Gray | **Archive / junk / neutral** | white |
| `#666666` | Dark gray | Muted / low-priority | white |
| `#999999` | Medium gray | Neutral category | white |
| `#434343` | Charcoal | Dark neutral | white |
| `#000000` | Black | Custom high-contrast | white |
| `#cccccc` | Light gray | Subtle | white |
| `#efefef` | Off-white | Very subtle | white (borderline) |
| `#f3f3f3` | Near-white | Invisible on white bg | white |
| `#ffffff` | White | Effectively invisible | white |

## Best Picks for Common Use Cases

| Use case | Hex | Reason |
|----------|-----|--------|
| **Action / do now** | `#ac2b16` | Distinctive dark red, visible at a glance |
| **High priority** | `#fb4c2f` | Brighter red, harder to ignore |
| **Alerts / watch** | `#fad165` | Yellow = attention, pair with black text |
| **Vendor / procurement** | `#16a765` | Green = money / approved |
| **Admin / reference** | `#4986e7` | Blue = informational, no action needed |
| **Junk / auto-skip** | `#c2c2c2` | Gray = ignore, fades into background |

## How to Create a Colored Label

```python
from googleapiclient.discovery import build

service = build('gmail', 'v1', credentials=creds)

body = {
    'name': 'Action',
    'labelListVisibility': 'labelShow',      # show in label list
    'messageListVisibility': 'show',          # show in message list
    'color': {
        'backgroundColor': '#ac2b16',
        'textColor': '#ffffff'                # use #000000 for yellow/pale backgrounds
    }
}
result = service.users().labels().create(userId='me', body=body).execute()
```

## How to Update an Existing Label's Color

```python
service.users().labels().patch(
    userId='me',
    id=label_id,
    body={'color': {'backgroundColor': '#ac2b16', 'textColor': '#ffffff'}}
).execute()
```

## Key Pitfall

**Do NOT guess hex values.** Only the 20 values listed above are accepted. Common hexes that LOOK valid but are rejected:
- `#e90909`, `#d93025` (rejected — closest valid red is `#ac2b16` or `#fb4c2f`)
- `#f9d800`, `#fbbc04`, `#f6c026` (rejected — closest valid yellow is `#fad165`)
- `#00f90d`, `#0b8043`, `#34a853`, `#1e8354`, `#7bd148` (rejected — closest valid green is `#16a765`)
- `#3b78e7`, `#1967d2`, `#1a73e8`, `#4285f4`, `#1569e0` (rejected — closest valid blue is `#4986e7`)