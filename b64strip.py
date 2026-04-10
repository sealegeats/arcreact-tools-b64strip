"""
B64Strip — Base64 Image Stripper for HTML Files
Drag-and-drop HTML files, strip embedded base64 images, save cleaned output.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import re
import os
import sys
from pathlib import Path

# ── Try to enable native drag-and-drop on Windows via tkinterdnd2 ──────────
try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

# ─────────────────────────────────────────────────────────────────────────────
#  Core stripping logic
# ─────────────────────────────────────────────────────────────────────────────

# Matches:  src="data:image/png;base64,AAAA..."  (any image/* MIME, any quote style)
B64_SRC_RE = re.compile(
    r'(src\s*=\s*["\'])data:image/[^;]+;base64,[A-Za-z0-9+/=\r\n\s]+(["\'])',
    re.IGNORECASE,
)

# Matches:  url("data:image/png;base64,AAAA...")  in CSS / style attrs
B64_URL_RE = re.compile(
    r'(url\(["\']?)data:image/[^;]+;base64,[A-Za-z0-9+/=\r\n\s]+(["\']?\))',
    re.IGNORECASE,
)

PLACEHOLDER_SRC = r'\g<1>[BASE64_IMAGE_REMOVED]\g<2>'
PLACEHOLDER_URL = r'\g<1>[BASE64_IMAGE_REMOVED]\g<2>'


def strip_base64(html: str) -> tuple[str, int]:
    """Return (cleaned_html, count_of_replacements)."""
    result, n1 = B64_SRC_RE.subn(PLACEHOLDER_SRC, html)
    result, n2 = B64_URL_RE.subn(PLACEHOLDER_URL, result)
    return result, n1 + n2


# ─────────────────────────────────────────────────────────────────────────────
#  GUI
# ─────────────────────────────────────────────────────────────────────────────

NAVY   = "#0D1B3E"
BLUE   = "#2A7FD4"
BLUE_D = "#1A5FA0"
ORANGE = "#FF6B1A"
TEAL   = "#0E8A6E"
GRAY   = "#5A6A7A"
BG     = "#F0F4FA"
WHITE  = "#FFFFFF"
RED    = "#C0392B"

ARCREACT_URL = "https://www.arcreact.com"

FONT_BODY  = ("Segoe UI", 10)
FONT_SMALL = ("Segoe UI", 9)
FONT_MONO  = ("Consolas", 9)
FONT_H1    = ("Segoe UI Semibold", 13)
FONT_H2    = ("Segoe UI Semibold", 10)


class FileRow(tk.Frame):
    """One row per queued file with status and action buttons."""

    def __init__(self, parent, filepath: str, on_remove, **kw):
        super().__init__(parent, bg=WHITE, **kw)
        self.filepath = filepath
        self.on_remove = on_remove
        self._result_html: str | None = None
        self._count = 0
        self._build()

    def _build(self):
        self.columnconfigure(1, weight=1)

        # ── icon ──
        self._icon = tk.Label(self, text="📄", bg=WHITE, font=("Segoe UI", 14))
        self._icon.grid(row=0, column=0, padx=(8, 4), pady=6, sticky="w")

        # ── filename + path ──
        inner = tk.Frame(self, bg=WHITE)
        inner.grid(row=0, column=1, sticky="ew", padx=4)
        inner.columnconfigure(0, weight=1)

        name = Path(self.filepath).name
        tk.Label(inner, text=name, bg=WHITE, fg=NAVY,
                 font=FONT_H2, anchor="w").grid(row=0, column=0, sticky="ew")
        tk.Label(inner, text=self.filepath, bg=WHITE, fg=GRAY,
                 font=FONT_SMALL, anchor="w").grid(row=1, column=0, sticky="ew")

        # ── status badge ──
        self._badge = tk.Label(self, text="pending", bg=BG, fg=GRAY,
                               font=FONT_SMALL, padx=6, pady=2)
        self._badge.grid(row=0, column=2, padx=6)

        # ── buttons ──
        btn_frame = tk.Frame(self, bg=WHITE)
        btn_frame.grid(row=0, column=3, padx=(0, 8))

        self._strip_btn = tk.Button(
            btn_frame, text="Strip", bg=BLUE, fg=WHITE,
            font=FONT_BODY, relief="flat", padx=10, pady=3,
            cursor="hand2", command=self._do_strip,
        )
        self._strip_btn.pack(side="left", padx=(0, 4))

        self._save_btn = tk.Button(
            btn_frame, text="Save", bg=TEAL, fg=WHITE,
            font=FONT_BODY, relief="flat", padx=10, pady=3,
            cursor="hand2", command=self._save, state="disabled",
        )
        self._save_btn.pack(side="left", padx=(0, 4))

        self._saveas_btn = tk.Button(
            btn_frame, text="Save As…", bg=GRAY, fg=WHITE,
            font=FONT_BODY, relief="flat", padx=10, pady=3,
            cursor="hand2", command=self._save_as, state="disabled",
        )
        self._saveas_btn.pack(side="left", padx=(0, 4))

        rm_btn = tk.Button(
            btn_frame, text="✕", bg=WHITE, fg=GRAY,
            font=FONT_BODY, relief="flat", padx=6, pady=3,
            cursor="hand2", command=lambda: self.on_remove(self),
        )
        rm_btn.pack(side="left")

        # ── separator ──
        sep = tk.Frame(self, bg="#E4EAF2", height=1)
        sep.grid(row=1, column=0, columnspan=4, sticky="ew")

    # ── actions ──────────────────────────────────────────────────────────────

    def _do_strip(self):
        try:
            with open(self.filepath, "r", encoding="utf-8", errors="replace") as f:
                raw = f.read()
        except Exception as e:
            self._set_badge(f"Error: {e}", RED)
            return

        cleaned, count = strip_base64(raw)
        self._result_html = cleaned
        self._count = count

        if count == 0:
            self._set_badge("0 found", GRAY)
        else:
            self._set_badge(f"{count} stripped ✓", TEAL)
            self._save_btn.config(state="normal")
            self._saveas_btn.config(state="normal")

        self._strip_btn.config(state="disabled", bg="#B0BEC5")

    def _save(self):
        if self._result_html is None:
            return
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                f.write(self._result_html)
            self._set_badge(f"{self._count} stripped — saved ✓", TEAL)
            self._save_btn.config(state="disabled")
            self._saveas_btn.config(state="disabled")
        except Exception as e:
            messagebox.showerror("Save failed", str(e))

    def _save_as(self):
        if self._result_html is None:
            return
        src = Path(self.filepath)
        default = src.stem + "_stripped" + src.suffix
        dest = filedialog.asksaveasfilename(
            initialdir=str(src.parent),
            initialfile=default,
            defaultextension=".html",
            filetypes=[("HTML files", "*.html *.htm"), ("All files", "*.*")],
            title="Save stripped file as…",
        )
        if not dest:
            return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(self._result_html)
            self._set_badge(f"{self._count} stripped — saved ✓", TEAL)
            self._save_btn.config(state="disabled")
            self._saveas_btn.config(state="disabled")
        except Exception as e:
            messagebox.showerror("Save failed", str(e))

    def _set_badge(self, text, color):
        self._badge.config(text=text, fg=color, bg=BG)


# ─────────────────────────────────────────────────────────────────────────────

class App(TkinterDnD.Tk if HAS_DND else tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("ArcReact Tools — B64Strip")
        self.geometry("740x560")
        self.minsize(600, 380)
        self.configure(bg=BG)
        self._rows: list[FileRow] = []
        self._build_ui()
        if HAS_DND:
            self.drop_target_register(DND_FILES)
            self.dnd_bind("<<Drop>>", self._on_drop)

    # ── UI skeleton ──────────────────────────────────────────────────────────

    def _build_ui(self):
        # ── header bar ───────────────────────────────────────────────────────
        header = tk.Frame(self, bg=NAVY, height=64)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Left: ArcReact Tools wordmark + tool name
        left = tk.Frame(header, bg=NAVY)
        left.pack(side="left", padx=16, pady=8)
        tk.Label(left, text="ArcReact Tools", bg=NAVY, fg=WHITE,
                 font=("Segoe UI Semibold", 15)).pack(anchor="w")
        tk.Label(left, text="B64Strip — Base64 Image Stripper for HTML files",
                 bg=NAVY, fg="#8AACCC", font=FONT_SMALL).pack(anchor="w")

        # Right: website link
        link = tk.Label(header, text="www.arcreact.com", bg=NAVY, fg=BLUE,
                        font=FONT_SMALL, cursor="hand2")
        link.pack(side="right", padx=16)
        link.bind("<Button-1>", lambda e: __import__("webbrowser").open(ARCREACT_URL))

        # orange accent rule under header
        tk.Frame(self, bg=ORANGE, height=3).pack(fill="x")

        # ── toolbar ──────────────────────────────────────────────────────────
        toolbar = tk.Frame(self, bg=BG, pady=8)
        toolbar.pack(fill="x", padx=12)

        tk.Button(
            toolbar, text="+ Add Files…", bg=BLUE, fg=WHITE,
            font=FONT_BODY, relief="flat", padx=12, pady=4,
            cursor="hand2", command=self._browse,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            toolbar, text="Strip All", bg=NAVY, fg=WHITE,
            font=FONT_BODY, relief="flat", padx=12, pady=4,
            cursor="hand2", command=self._strip_all,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            toolbar, text="Clear List", bg=WHITE, fg=GRAY,
            font=FONT_BODY, relief="flat", padx=12, pady=4,
            cursor="hand2", command=self._clear_all,
        ).pack(side="left")

        # ── drop zone / file list ─────────────────────────────────────────────
        outer = tk.Frame(self, bg=BG)
        outer.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        # Drop hint (shown when list is empty)
        self._drop_hint = tk.Frame(outer, bg=WHITE, bd=0, highlightthickness=2,
                                   highlightbackground="#C8D8EC", highlightcolor=BLUE)
        self._drop_hint.pack(fill="both", expand=True)

        inner = tk.Frame(self._drop_hint, bg=WHITE)
        inner.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(inner, text="⬇", bg=WHITE, fg="#C8D8EC",
                 font=("Segoe UI", 48)).pack()
        tk.Label(inner, text="Drag & drop .html files here",
                 bg=WHITE, fg=NAVY, font=FONT_H1).pack(pady=(0, 4))
        tk.Label(inner, text="or use  + Add Files…  above",
                 bg=WHITE, fg=GRAY, font=FONT_SMALL).pack()

        if not HAS_DND:
            tk.Label(inner,
                     text="(install tkinterdnd2 to enable native drag-and-drop)",
                     bg=WHITE, fg=GRAY, font=FONT_SMALL).pack(pady=(8, 0))

        # Scrollable list (hidden until first file added)
        self._list_frame_outer = tk.Frame(outer, bg=BG)

        canvas = tk.Canvas(self._list_frame_outer, bg=WHITE,
                           highlightthickness=1, highlightbackground="#C8D8EC")
        scrollbar = ttk.Scrollbar(self._list_frame_outer,
                                  orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self._list_inner = tk.Frame(canvas, bg=WHITE)
        self._canvas_window = canvas.create_window(
            (0, 0), window=self._list_inner, anchor="nw"
        )

        def _on_configure(e):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_canvas_resize(e):
            canvas.itemconfig(self._canvas_window, width=e.width)

        self._list_inner.bind("<Configure>", _on_configure)
        canvas.bind("<Configure>", _on_canvas_resize)

        # Mousewheel scroll
        def _on_wheel(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_wheel)

        # ── status bar ───────────────────────────────────────────────────────
        footer = tk.Frame(self, bg=NAVY)
        footer.pack(fill="x")

        self._status = tk.StringVar(value="Ready.")
        tk.Label(footer, textvariable=self._status, bg=NAVY, fg="#8AACCC",
                 font=FONT_SMALL, anchor="w", padx=10, pady=4).pack(side="left")
        tk.Label(footer, text="ArcReact Tools  ·  arcreact.com",
                 bg=NAVY, fg="#4A6A8A", font=FONT_SMALL,
                 padx=10, pady=4).pack(side="right")

    # ── file management ──────────────────────────────────────────────────────

    def _browse(self):
        paths = filedialog.askopenfilenames(
            title="Select HTML files",
            filetypes=[("HTML files", "*.html *.htm"), ("All files", "*.*")],
        )
        for p in paths:
            self._add_file(p)

    def _on_drop(self, event):
        # tkinterdnd2 gives a space-separated (or brace-quoted) list
        raw = event.data
        # Parse brace-quoted paths (Windows paths with spaces)
        paths = re.findall(r'\{([^}]+)\}|(\S+)', raw)
        for match in paths:
            p = match[0] or match[1]
            if p.lower().endswith((".html", ".htm")):
                self._add_file(p)
            else:
                self._status.set(f"Skipped non-HTML file: {Path(p).name}")

    def _add_file(self, path: str):
        # Deduplicate
        if any(r.filepath == path for r in self._rows):
            self._status.set(f"Already queued: {Path(path).name}")
            return

        row = FileRow(self._list_inner, path, on_remove=self._remove_row)
        row.pack(fill="x")
        self._rows.append(row)
        self._refresh_view()
        self._status.set(f"{len(self._rows)} file(s) queued.")

    def _remove_row(self, row: FileRow):
        row.destroy()
        self._rows.remove(row)
        self._refresh_view()
        self._status.set(f"{len(self._rows)} file(s) queued.")

    def _clear_all(self):
        for row in list(self._rows):
            row.destroy()
        self._rows.clear()
        self._refresh_view()
        self._status.set("Ready.")

    def _strip_all(self):
        pending = [r for r in self._rows if r._result_html is None]
        if not pending:
            self._status.set("Nothing to strip.")
            return
        for row in pending:
            row._do_strip()
        total = sum(r._count for r in self._rows)
        self._status.set(
            f"Done. {total} base64 image(s) stripped across {len(self._rows)} file(s)."
        )

    def _refresh_view(self):
        if self._rows:
            self._drop_hint.pack_forget()
            self._list_frame_outer.pack(fill="both", expand=True)
        else:
            self._list_frame_outer.pack_forget()
            self._drop_hint.pack(fill="both", expand=True)


# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
