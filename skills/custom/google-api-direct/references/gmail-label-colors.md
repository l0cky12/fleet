# Gmail Label Color Palette

The Gmail API uses a **strict allowed set** of 20 hex values for label
background colors. Arbitrary hex values are rejected with
`"Label color #xxxxxx is not on the allowed color palette"`.

## Valid Background Colors

| Hex | Visual | Notes |
|-----|--------|-------|
| `#000000` | ⬛ Black | |
| `#434343` | ⬛ Dark grey | |
| `#666666` | ⬛ Mid grey | |
| `#999999` | ⬛ Light grey | |
| `#cccccc` | ⬛ Lighter grey | |
| `#efefef` | ⬛ Near-white | |
| `#f3f3f3` | ⬛ Off-white | |
| `#ffffff` | ⬜ White | |
| `#fb4c2f` | 🔴 Bright red | |
| `#ac2b16` | 🔴 Dark red | Best for **Action** labels |
| `#ff7537` | 🟠 Orange | |
| `#ffad47` | 🟠 Light orange | |
| `#fad165` | 🟡 Yellow | Best for **Alerts** labels |
| `#fbe983` | 🟡 Pale yellow | |
| `#16a765` | 🟢 Green | Best for **Vendor** labels |
| `#4986e7` | 🔵 Blue | Best for **Admin** labels |
| `#b99aff` | 🟣 Purple/Lilac | |
| `#cca6ac` | 🩷 Rose | |
| `#c2c2c2` | ⬜ Cool grey | |
| `#f691b2` | 🩷 Pink | |

## textColor Options

Use `#ffffff` (white text) for dark backgrounds and `#000000` (black text)
for light backgrounds. `#000000` is only needed on very light backgrounds
like `#fad165`, `#fbe983`, `#f3f3f3`, `#efefef`, and `#ffffff`.

## Discovery Method

If the palette changes, brute-force test candidates with a create-and-delete
loop — create a label, if it succeeds the hex is valid, then delete it:

```python
body = {
    'name': '_testcolor',
    'color': {'backgroundColor': hex_candidate, 'textColor': '#ffffff'},
    'labelListVisibility': 'labelHide',
    'messageListVisibility': 'hide',
}
try:
    result = service.users().labels().create(userId='me', body=body).execute()
    service.users().labels().delete(userId='me', id=result['id']).execute()
    # valid color
except HttpError:
    # invalid color
```