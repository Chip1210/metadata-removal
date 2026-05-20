"""Tkinter GUI for metadata removal."""
from __future__ import annotations

import threading
from pathlib import Path
from tkinter import BooleanVar, StringVar, Tk, filedialog, messagebox, ttk

from .core import clean_image, collect_images


class App:
    def __init__(self, root: Tk) -> None:
        self.root = root
        root.title("Metadata Removal")
        root.geometry("580x440")
        root.minsize(480, 360)

        self.queue: list[Path] = []
        self.keep_original = BooleanVar(value=False)
        self.status = StringVar(value="Add images or a folder to begin.")

        main = ttk.Frame(root, padding=12)
        main.pack(fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(1, weight=1)

        button_row = ttk.Frame(main)
        button_row.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))
        ttk.Button(button_row, text="Add files…", command=self.add_files).pack(side="left", padx=(0, 6))
        ttk.Button(button_row, text="Add folder…", command=self.add_folder).pack(side="left", padx=(0, 6))
        ttk.Button(button_row, text="Clear", command=self.clear).pack(side="left")

        self.tree = ttk.Treeview(main, columns=("path",), show="headings", height=12)
        self.tree.heading("path", text="Queued files")
        self.tree.column("path", anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(main, orient="vertical", command=self.tree.yview)
        scroll.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scroll.set)

        opts = ttk.Frame(main)
        opts.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Checkbutton(
            opts,
            text="Keep originals (write <name>_clean.<ext> alongside)",
            variable=self.keep_original,
        ).pack(side="left")

        self.run_button = ttk.Button(main, text="Clean metadata", command=self.run)
        self.run_button.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(8, 0))

        ttk.Label(main, textvariable=self.status, anchor="w").grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(8, 0)
        )

    def add_files(self) -> None:
        filetypes = [("Images", "*.png *.jpg *.jpeg *.PNG *.JPG *.JPEG"), ("All files", "*.*")]
        paths = filedialog.askopenfilenames(title="Select images", filetypes=filetypes)
        if paths:
            self._extend(paths)

    def add_folder(self) -> None:
        path = filedialog.askdirectory(title="Select folder")
        if path:
            self._extend([path])

    def _extend(self, paths) -> None:
        new = collect_images(list(paths))
        existing = set(self.queue)
        added = 0
        for p in new:
            if p not in existing:
                self.queue.append(p)
                self.tree.insert("", "end", values=(str(p),))
                added += 1
        self.status.set(f"{len(self.queue)} file(s) queued ({added} added).")

    def clear(self) -> None:
        self.queue.clear()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.status.set("Queue cleared.")

    def run(self) -> None:
        if not self.queue:
            messagebox.showinfo("Nothing to clean", "Add some images first.")
            return
        if not self.keep_original.get():
            confirm = messagebox.askyesno(
                "Confirm overwrite",
                f"This will overwrite {len(self.queue)} file(s) in place. Continue?",
            )
            if not confirm:
                return
        self.run_button.configure(state="disabled")
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self) -> None:
        keep = self.keep_original.get()
        successes = 0
        failures: list[tuple[Path, str]] = []
        total = len(self.queue)
        for i, p in enumerate(self.queue, 1):
            self.root.after(0, self.status.set, f"Cleaning {i}/{total}: {p.name}")
            out = p.with_name(p.stem + "_clean" + p.suffix) if keep else p
            try:
                clean_image(p, out)
                successes += 1
            except Exception as exc:  # noqa: BLE001
                failures.append((p, str(exc)))
        self.root.after(0, self.status.set, f"Done. {successes} cleaned, {len(failures)} failed.")
        self.root.after(0, lambda: self.run_button.configure(state="normal"))
        if failures:
            details = "\n".join(f"{p.name}: {err}" for p, err in failures[:10])
            self.root.after(0, lambda: messagebox.showwarning("Some files failed", details))


def main() -> int:
    root = Tk()
    App(root)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
