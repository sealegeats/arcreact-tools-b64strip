# ArcReact Tools — B64Strip

A free utility by [ArcReact](https://www.arcreact.com) that strips embedded base64 images out of HTML files and replaces them with a plain `[BASE64_IMAGE_REMOVED]` placeholder — making large marketing and email HTML documents actually editable.

---

## The Problem

HTML files exported from email builders, design tools, or documentation platforms often embed images as inline base64 blobs. A single image can add hundreds of kilobytes to the file, making it nearly impossible to open, diff, or hand-edit in a text editor.

B64Strip removes all of them in one click.

---

## Features

- **Drag-and-drop** `.html` / `.htm` files onto the window
- **Strip** — preview the replacement count before writing anything to disk
- **Save** — overwrite the original in place
- **Save As…** — write to a new file/location
- **Strip All** — process every queued file at once
- Handles both `<img src="data:image/...;base64,...">` and CSS `url("data:image/...;base64,...")` patterns
- ArcReact brand colors, fully self-contained `.exe` — no Python required to run

---

## Download

Grab the latest `B64Strip.exe` from the [Releases](../../releases) page — no installation required, just run it.

---

## Build From Source

Requires Python 3.8+ ([python.org](https://www.python.org)).

```bat
git clone https://github.com/sealegeats/arcreact-tools-b64strip.git
cd arcreact-tools-b64strip
build.bat
```

`build.bat` will:
1. Install `pyinstaller` via `python -m pip`
2. Install `tkinterdnd2` for native drag-and-drop support
3. Compile `b64strip.py` into `dist\B64Strip.exe`

---

## What Gets Replaced

| Before | After |
|--------|-------|
| `<img src="data:image/png;base64,AAAA...">` | `<img src="[BASE64_IMAGE_REMOVED]">` |
| `url("data:image/png;base64,AAAA...")` | `url("[BASE64_IMAGE_REMOVED]")` |

---

## License

MIT — free to use, modify, and distribute.

---

Built by [ArcReact](https://www.arcreact.com) · AI-powered B2B sales intelligence
