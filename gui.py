"""
Simple Tkinter GUI for Smart File Intelligence.

Run: python gui.py
"""

from __future__ import annotations

import logging
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk

from smart_file_intelligence.config import SOURCE_FOLDER
from smart_file_intelligence.logger import LOGGER_NAME, setup_logging
from smart_file_intelligence.organizer import RunStats, organize


def format_summary(stats: RunStats) -> str:
    """Build summary text matching CLI-style output."""
    lines = [
        "",
        "=" * 50,
        "  Smart File Intelligence — Run Summary",
        "=" * 50,
        f"  Mode:        {'DRY RUN (no files moved)' if stats.dry_run else 'LIVE'}",
        f"  Files found: {stats.scanned}",
        f"  Processed:   {stats.moved}",
        f"  Skipped:     {stats.skipped}",
        f"  Errors:      {stats.errors}",
        "=" * 50,
        "",
    ]
    return "\n".join(lines)


class TextWidgetLogHandler(logging.Handler):
    """Append log records to a Tkinter text widget (thread-safe via root.after)."""

    def __init__(self, text: tk.Text, root: tk.Tk) -> None:
        super().__init__(level=logging.INFO)
        self._text = text
        self._root = root
        self.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)-8s | %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
        )

    def emit(self, record: logging.LogRecord) -> None:
        try:
            msg = self.format(record) + "\n"
        except Exception:
            self.handleError(record)
            return

        def append() -> None:
            self._text.configure(state=tk.NORMAL)
            self._text.insert(tk.END, msg)
            self._text.see(tk.END)
            self._text.configure(state=tk.DISABLED)

        # Schedule on the Tk main thread (safe when logging from worker thread)
        self._root.after(0, append)


class SmartFileIntelApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Smart File Intelligence")
        self.root.minsize(520, 420)
        self.root.geometry("640x480")

        self.folder = tk.StringVar(value=str(SOURCE_FOLDER.resolve()))
        self.dry_run = tk.BooleanVar(value=False)
        self._worker: threading.Thread | None = None
        self._busy = False

        setup_logging()
        self._build_ui()
        self._attach_log_handler()

    def _build_ui(self) -> None:
        pad = {"padx": 8, "pady": 4}

        frm_top = ttk.Frame(self.root)
        frm_top.pack(fill=tk.X, **pad)

        ttk.Label(frm_top, text="Folder to organize:").pack(anchor=tk.W)
        row = ttk.Frame(frm_top)
        row.pack(fill=tk.X, pady=(4, 0))
        self.entry_folder = ttk.Entry(row, textvariable=self.folder)
        self.entry_folder.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ttk.Button(row, text="Select folder…", command=self._pick_folder).pack(
            side=tk.LEFT
        )

        opts = ttk.Frame(self.root)
        opts.pack(fill=tk.X, **pad)
        ttk.Checkbutton(
            opts,
            text="Dry run (preview only — no files moved)",
            variable=self.dry_run,
        ).pack(anchor=tk.W)

        self.btn_run = ttk.Button(
            self.root,
            text="Start organizing",
            command=self._start_organize,
        )
        self.btn_run.pack(fill=tk.X, padx=8, pady=(0, 4))

        ttk.Label(self.root, text="Log output:").pack(anchor=tk.W, padx=8)
        self.log_text = scrolledtext.ScrolledText(
            self.root,
            height=18,
            wrap=tk.WORD,
            state=tk.DISABLED,
            font=("Consolas", 9),
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=(0, 8))

        status_frm = ttk.Frame(self.root)
        status_frm.pack(fill=tk.X, padx=8, pady=(0, 8))
        self.status = ttk.Label(status_frm, text="Ready.")
        self.status.pack(anchor=tk.W)

    def _attach_log_handler(self) -> None:
        log = logging.getLogger(LOGGER_NAME)
        handler = TextWidgetLogHandler(self.log_text, self.root)
        log.addHandler(handler)

    def _pick_folder(self) -> None:
        path = filedialog.askdirectory(
            initialdir=self.folder.get() or str(SOURCE_FOLDER),
            title="Select folder to organize",
        )
        if path:
            self.folder.set(path)

    def _append_plain(self, text: str) -> None:
        self.log_text.configure(state=tk.NORMAL)
        self.log_text.insert(tk.END, text)
        self.log_text.see(tk.END)
        self.log_text.configure(state=tk.DISABLED)

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        self.btn_run.configure(state=tk.DISABLED if busy else tk.NORMAL)
        self.status.configure(text="Working…" if busy else "Ready.")

    def _start_organize(self) -> None:
        if self._busy:
            return
        raw = self.folder.get().strip()
        if not raw:
            messagebox.showwarning("Folder", "Please select a folder.")
            return
        source = Path(raw)
        dry = self.dry_run.get()

        self._set_busy(True)
        self._append_plain(f"\n--- Starting ({'DRY RUN' if dry else 'LIVE'}) — {source} ---\n")

        def work() -> None:
            stats = organize(source=source, dry_run=dry)

            def done() -> None:
                self._append_plain(format_summary(stats))
                self._set_busy(False)
                if stats.errors > 0:
                    self.status.configure(
                        text=f"Finished with {stats.errors} error(s). See log above."
                    )
                    messagebox.showwarning(
                        "Completed with errors",
                        f"Organizing finished with {stats.errors} error(s). Check the log.",
                    )
                else:
                    self.status.configure(text="Finished successfully.")

            self.root.after(0, done)

        self._worker = threading.Thread(target=work, daemon=True)
        self._worker.start()

    def run(self) -> None:
        self.root.mainloop()


def main() -> None:
    app = SmartFileIntelApp()
    app.run()


if __name__ == "__main__":
    main()
