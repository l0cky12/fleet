# CCNA study pages delivered

Pages in /home/liam/Projects/ccna-study/:

| File | Topic | Date |
|------|-------|------|
| nat-explorer.html | Static/Dynamic/PAT overview | 2026-10-28 |
| static-nat.html | Static NAT deep-dive (deleted on request) | 2026-10-30 |

## Quiz template

```javascript
const Q=[
 {q:'Question text?',
  a:['Option A','Option B','Option C','Option D'],
  c:0, // correct index
  e:'Explanation shown on answer.'},
];
```

Rendering loop: each question gets `.quiz` div with buttons. Click handler resets all
button classes, marks correct green / wrong red, shows feedback.
`String.fromCharCode(65+j)` for A/B/C/D prefix.