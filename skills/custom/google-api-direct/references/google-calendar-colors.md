# Google Calendar Color System — Two Separate Palettes

Google Calendar has **two independent color palettes**: one for **calendars** (how a whole calendar appears in the list) and one for **events** (how individual events appear inside a calendar). Their ID mappings are completely different.

## Palette comparison

| ID | Calendar color (palette) | Event color (palette) | Notes |
|----|------------------------|----------------------|-------|
| 1 | `#ac725e` — brown | `#a4bdfc` — light blue | |
| 2 | `#d06b64` — rose | `#7ae7bf` — mint | |
| 3 | `#f83a22` — **red** | `#dbadff` — purple | Calendar ID 3 is the best true red |
| 4 | `#fa573c` — deep orange | `#ff887c` — **salmon/red** | Event ID 4 is closest to red |
| 5 | `#ff7537` — orange | `#fbd75b` — **yellow** | Event ID 5 is yellow |
| 6 | `#ffad46` — amber | `#ffb878` — peach | |
| 7 | `#42d692` — teal-green | `#46d6db` — cyan | |
| 8 | `#16a765` — green | `#e1e1e1` — **gray** | Event ID 8 is gray |
| 9 | `#7bd148` — **green** | `#5484ed` — bold blue | Calendar ID 9 is good green |
| 10 | `#b3dc6c` — lime | `#51b749` — **green** | Event ID 10 is green |
| 11 | `#fbe983` — cream | `#dc2127` — **bold red** | Event ID 11 is bold red |
| 12 | `#fad165` — **yellow** | — | Calendar ID 12 is the only true yellow |
| 13 | `#92e1c0` — seafoam | — | |
| 14 | `#9fe1e7` — baby blue | — | |
| 15 | `#9fc6e7` — steel blue | — | |
| 16 | `#4986e7` — blue | — | |
| 17 | `#9a9cff` — periwinkle | — | |
| 18 | `#b99aff` — lavender | — | |
| 19 | `#c2c2c2` — **gray** | — | Calendar ID 19 is the best neutral gray |
| 20 | `#cabdbf` — taupe | — | |
| 21 | `#cca6ac` — mauve | — | |
| 22 | `#f691b2` — pink | — | |
| 23 | `#cd74e6` — magenta | — | |
| 24 | `#a47ae2` — violet | — | |

## Pitfall: using the wrong palette

If you use event color IDs when creating/updating a **calendar list entry**, the calendar will show up with a color you didn't expect.

```python
# WRONG — these are EVENT color IDs, not calendar color IDs
svc.calendarList().patch(calendarId=id, body={"colorId": "2"}).execute()
# Event ID 2 = mint (#7ae7bf), NOT green like you wanted
```

```python
# RIGHT — use CALENDAR palette IDs
svc.calendarList().patch(calendarId=id, body={"colorId": "9"}).execute()
# Calendar ID 9 = green (#7bd148) ✓
```

## Recommended quadrant colors (calendar palette)

| Quadrant | Calendar color ID | Hex | Looks like |
|----------|------------------|-----|------------|
| 🔴 Do First | 3 | `#f83a22` | Vibrant red |
| 🟡 Delegate | 12 | `#fad165` | True yellow |
| 🟢 Schedule | 9 | `#7bd148` | Green |
| ⬜ Eliminate | 19 | `#c2c2c2` | Neutral gray |

## Getting the palette programmatically

```python
colors = service.colors().get().execute()
calendar_colors = colors['calendar']   # 24-item dict
event_colors = colors['event']         # 11-item dict
```

## When to use which

- **`calendarList().patch()`** / `calendarList().insert()` / `calendars().insert()` — uses `colorId` from the **calendar palette** (IDs 1-24)
- **`events().insert()`** / `events().patch()` — accepts a `colorId` from the **event palette** (IDs 1-11) if you want to color individual events within a calendar