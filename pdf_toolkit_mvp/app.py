"""PDF Toolkit - local Windows desktop MVP."""
from __future__ import annotations
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from PIL import Image

APP_NAME = "PDF Toolkit"


def merge_pdfs(paths, output):
    if len(paths) < 2:
        raise ValueError("Select at least two PDF files.")
    writer = PdfWriter()
    for path in paths:
        reader = PdfReader(path, strict=False)
        if reader.is_encrypted:
            raise ValueError(f"Password-protected PDF is not supported: {Path(path).name}")
        for page in reader.pages:
            writer.add_page(page)
    with open(output, "wb") as f:
        writer.write(f)


def split_pdf(source, output, page_text):
    reader = PdfReader(source, strict=False)
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")
    pages = parse_pages(page_text, len(reader.pages))
    writer = PdfWriter()
    for index in pages:
        writer.add_page(reader.pages[index])
    with open(output, "wb") as f:
        writer.write(f)


def parse_pages(text, total):
    """Parse 1-based page selections such as 1,3-5."""
    selected = []
    try:
        for part in text.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                a, b = (int(x.strip()) for x in part.split("-", 1))
                if a > b:
                    raise ValueError
                values = range(a, b + 1)
            else:
                values = [int(part)]
            for value in values:
                if value < 1 or value > total:
                    raise ValueError
                if value - 1 not in selected:
                    selected.append(value - 1)
    except Exception:
        raise ValueError(f"Invalid page selection. Enter pages from 1 to {total}, e.g. 1,3-5.")
    if not selected:
        raise ValueError("Enter at least one page number.")
    return selected


def compress_pdf(source, output):
    """Compress content streams; scanned images may not become smaller."""
    reader = PdfReader(source, strict=False)
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")
    writer = PdfWriter()
    for page in reader.pages:
        page.compress_content_streams()
        writer.add_page(page)
    with open(output, "wb") as f:
        writer.write(f)


def images_to_pdf(paths, output):
    if not paths:
        raise ValueError("Select at least one image.")
    converted = []
    try:
        for path in paths:
            with Image.open(path) as image:
                converted.append(image.convert("RGB"))
        converted[0].save(output, save_all=True, append_images=converted[1:], resolution=150.0)
    finally:
        for image in converted:
            image.close()


class PDFToolkit(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PDF Toolkit")
        self.geometry("760x560")
        self.minsize(680, 500)
        self.configure(bg="#f4f6fa")
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style(self)
        try:
            style.theme_use("vista")
        except tk.TclError:
            style.theme_use("clam")
        style.configure("TButton", padding=(12, 8), font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), background="#f4f6fa", foreground="#17243a")
        style.configure("Sub.TLabel", font=("Segoe UI", 10), background="#f4f6fa", foreground="#526174")
        style.configure("Card.TLabelframe", padding=14)
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 11, "bold"))

        header = ttk.Frame(self, padding=(24, 20, 24, 8))
        header.pack(fill="x")
        ttk.Label(header, text="PDF Toolkit", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Simple PDF tools. Your files stay on this computer.", style="Sub.TLabel").pack(anchor="w", pady=(4, 0))

        body = ttk.Frame(self, padding=(24, 12, 24, 16))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        body.rowconfigure(1, weight=1)

        self._card(body, 0, 0, "Merge PDF", "Combine two or more PDF files into one.", self.merge_action)
        self._card(body, 0, 1, "Split / Extract Pages", "Save selected pages into a new PDF.", self.split_action)
        self._card(body, 1, 0, "Compress PDF", "Optimise PDF page content streams.", self.compress_action)
        self._card(body, 1, 1, "Images to PDF", "Turn JPG and PNG images into a PDF.", self.images_action)

        footer = ttk.Frame(self, padding=(24, 0, 24, 18))
        footer.pack(fill="x")
        self.status = tk.StringVar(value="Ready")
        ttk.Label(footer, textvariable=self.status, style="Sub.TLabel").pack(side="left")
        ttk.Label(footer, text="MVP 0.1  •  Offline processing", style="Sub.TLabel").pack(side="right")

    def _card(self, parent, row, col, title, description, command):
        card = ttk.LabelFrame(parent, text=title, style="Card.TLabelframe")
        card.grid(row=row, column=col, sticky="nsew", padx=8, pady=8)
        card.columnconfigure(0, weight=1)
        ttk.Label(card, text=description, wraplength=270).grid(row=0, column=0, sticky="w", pady=(2, 18))
        ttk.Button(card, text="Choose files", command=command).grid(row=1, column=0, sticky="w")

    def _run(self, label, operation):
        self.status.set(f"Working: {label}…")
        def worker():
            try:
                operation()
                self.after(0, lambda: self._finish(label, None))
            except Exception as exc:
                self.after(0, lambda e=str(exc): self._finish(label, e))
        threading.Thread(target=worker, daemon=True).start()

    def _finish(self, label, error):
        if error:
            self.status.set("Operation failed")
            messagebox.showerror("PDF Toolkit", error)
        else:
            self.status.set(f"Completed: {label}")
            messagebox.showinfo("PDF Toolkit", f"{label} completed successfully.")

    def merge_action(self):
        paths = filedialog.askopenfilenames(title="Select PDF files to merge", filetypes=[("PDF files", "*.pdf")])
        if not paths:
            return
        output = filedialog.asksaveasfilename(title="Save merged PDF", defaultextension=".pdf", initialfile="merged.pdf", filetypes=[("PDF files", "*.pdf")])
        if output:
            self._run("Merge PDF", lambda: merge_pdfs(paths, output))

    def split_action(self):
        source = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
        if not source:
            return
        try:
            total = len(PdfReader(source, strict=False).pages)
        except Exception as exc:
            messagebox.showerror("PDF Toolkit", f"Could not read PDF: {exc}")
            return
        dialog = tk.Toplevel(self)
        dialog.title("Extract pages")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        ttk.Label(dialog, text=f"This PDF has {total} pages. Enter pages to extract:").pack(padx=18, pady=(18, 6), anchor="w")
        ttk.Label(dialog, text="Examples: 1,3,5 or 2-6 or 1,4-7").pack(padx=18, anchor="w")
        entry = ttk.Entry(dialog, width=38)
        entry.pack(padx=18, pady=10)
        entry.focus_set()
        def continue_save():
            text = entry.get()
            try:
                parse_pages(text, total)
            except ValueError as exc:
                messagebox.showerror("Invalid pages", str(exc), parent=dialog)
                return
            dialog.destroy()
            output = filedialog.asksaveasfilename(title="Save extracted PDF", defaultextension=".pdf", initialfile="extracted.pdf", filetypes=[("PDF files", "*.pdf")])
            if output:
                self._run("Extract pages", lambda: split_pdf(source, output, text))
        ttk.Button(dialog, text="Continue", command=continue_save).pack(pady=(0, 18))
        dialog.bind("<Return>", lambda _event: continue_save())

    def compress_action(self):
        source = filedialog.askopenfilename(title="Select PDF to compress", filetypes=[("PDF files", "*.pdf")])
        if not source:
            return
        output = filedialog.asksaveasfilename(title="Save optimised PDF", defaultextension=".pdf", initialfile=f"{Path(source).stem}_optimised.pdf", filetypes=[("PDF files", "*.pdf")])
        if output:
            self._run("Compress PDF", lambda: compress_pdf(source, output))

    def images_action(self):
        paths = filedialog.askopenfilenames(title="Select images", filetypes=[("Image files", "*.jpg *.jpeg *.png"), ("All files", "*.*")])
        if not paths:
            return
        output = filedialog.asksaveasfilename(title="Save PDF", defaultextension=".pdf", initialfile="images.pdf", filetypes=[("PDF files", "*.pdf")])
        if output:
            self._run("Images to PDF", lambda: images_to_pdf(paths, output))


if __name__ == "__main__":
    PDFToolkit().mainloop()
