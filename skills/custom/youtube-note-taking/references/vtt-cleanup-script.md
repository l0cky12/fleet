# VTT Transcript Cleanup Script

Python script to clean YouTube ASR auto-captions from VTT format to plain, deduplicated text.

## Usage

```bash
python3 /tmp/clean-vtt.py
```

Reads from `/tmp/yt-video.en.vtt`, writes cleaned text to stdout.

## Script

```python
import re

with open('/tmp/yt-video.en.vtt') as f:
    data = f.read()

lines = data.split('\n')
text_lines = []
seen = set()
for line in lines:
    line = line.strip()
    if not line or line.startswith('WEBVTT') or line.startswith('Kind:') or line.startswith('Language:'):
        continue
    if re.match(r'^\d{2}:\d{2}:\d{2}\.\d+', line):
        continue
    line = re.sub(r'<[^>]+>', '', line)
    line = line.strip()
    if line and line not in seen:
        text_lines.append(line)
        seen.add(line)

print('\n'.join(text_lines))
```

## How it works

YouTube ASR (automatic speech recognition) captions come as WebVTT with these characteristics:

1. **Metadata header**: `WEBVTT`, `Kind: captions`, `Language: en`
2. **Cue timestamps**: `00:01:23.456 --> 00:01:25.789 align:start position:0%`
3. **Rich text tags**: `<c>`, `<00:00:00.080>` inline formatting
4. **Overlapping segments**: The same spoken text appears in 2-3 consecutive cues. For example:
   - Cue 1: "I built a team"
   - Cue 2: "I built a team of AI"
   - Cue 3: "I built a team of AI employees"
5. **Empty cue lines**: Blank lines between cues

The script:
- Strips all headers and timestamps
- Removes `<...>` rich tags
- Skips empty lines
- Deduplicates using a `seen` set — any line that has been seen before is skipped
- This produces clean, sequentially unique text