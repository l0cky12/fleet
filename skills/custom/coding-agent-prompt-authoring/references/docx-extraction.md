# .docx Extraction Technique

Extract clean text from a .docx file without installing `python-docx` or any other library. The .docx format is a ZIP archive containing XML files — the document text lives in `word/document.xml`.

## The technique

```bash
cd /tmp && mkdir -p extract-dir && cd extract-dir
unzip -o -q /path/to/file.docx

python3 -c "
import re, html

xml = open('word/document.xml', encoding='utf8').read()

# Preserve paragraph breaks (each </w:p> becomes a newline)
xml = re.sub(r'</w:p>', '\n', xml)

# Preserve tab characters
xml = re.sub(r'<w:tab[^>]*/>', '\t', xml)

# Strip all remaining XML/HTML tags
text = re.sub(r'<[^>]+>', '', xml)

# Decode XML entities (&amp; &lt; &gt; &quot; &#39;)
text = html.unescape(text)

print(text)
" > spec.txt
```

## Why not python-docx?

`python-docx` is not in the standard library and may not be installed. On PEP 668 systems (Debian 13, Arch, many container images), `pip install python-docx` requires a virtual environment. The unzip technique works with Python's stdlib alone and is faster.

## When to use

- The document is a .docx format.
- `python-docx` is not installed and you want a zero-dependency extraction.
- You need section-by-section reading of a large spec or requirements document.

## Limitations

- Does not handle footnotes, headers/footers, images, embedded objects, or complex tables with merged cells. Table content is extracted but loses column structure — each cell runs together unless it ends with a paragraph marker. For structured tables, `python-docx` is better.
- Paragraph order is document order, not always reading order — multi-column layouts may interleave. For straightforward documents (specs, reports, contracts) this is not usually an issue.
- Unicode: .docx files use UTF-8, so `html.unescape()` handles XML entities correctly. Non-BMP characters (emojis) survive if the terminal supports them; the plain-text output preserves the UTF-8 byte sequences.

## Variation: python-docx extraction

If `python-docx` IS available, prefer it:

```bash
python3 -c "
from docx import Document
d = Document('/path/to/file.docx')
for p in d.paragraphs:
    print(p.text)
"
```

## Variation: Bulk extraction

For extracting multiple .docx files in a directory:

```bash
for f in *.docx; do
    mkdir -p /tmp/docx-extract
    cd /tmp/docx-extract
    unzip -o -q "$f"
    python3 -c "
import re, html
xml = open('word/document.xml', encoding='utf8').read()
xml = re.sub(r'</w:p>', '\n', xml)
text = re.sub(r'<[^>]+>', '', xml)
print(html.unescape(text))
" > \"/tmp/${f%.docx}.txt\"
done
```
