from tkinter import ttk, filedialog, messagebox
import tkinter as tk
from datetime import datetime
import pandas as pd

from tkcalendar import Calendar

from utils.excel_utils import load_visitors
from utils.report_utils import export_excel, export_pdf, open_for_print


class ReportPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        self._df = pd.DataFrame()

        # responsive
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Title bar
        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        ttk.Label(top, text="Reports", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Back", command=lambda: app.show("DashboardPage")).grid(row=0, column=1, sticky="e")

        # Filters
        filters = ttk.LabelFrame(self, text="Filters", padding=10)
        filters.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        filters.columnconfigure(7, weight=1)

        ttk.Label(filters, text="Start Date").grid(row=0, column=0, sticky="w")
        self.start_var = tk.StringVar()
        self.start_entry = ttk.Entry(filters, textvariable=self.start_var, width=14, state="readonly")
        self.start_entry.grid(row=0, column=1, padx=(6, 6), sticky="w")
        ttk.Button(filters, text="📅", width=3, command=lambda: self.pick_date(self.start_var)).grid(row=0, column=2)

        ttk.Label(filters, text="End Date").grid(row=0, column=3, sticky="w", padx=(12, 0))
        self.end_var = tk.StringVar()
        self.end_entry = ttk.Entry(filters, textvariable=self.end_var, width=14, state="readonly")
        self.end_entry.grid(row=0, column=4, padx=(6, 6), sticky="w")
        ttk.Button(filters, text="📅", width=3, command=lambda: self.pick_date(self.end_var)).grid(row=0, column=5)

        ttk.Label(filters, text="Search").grid(row=0, column=6, sticky="w", padx=(12, 0))
        self.search = ttk.Entry(filters)
        self.search.grid(row=0, column=7, padx=(6, 14), sticky="ew")

        ttk.Button(filters, text="Apply", command=self.apply).grid(row=0, column=8, padx=(0, 8))
        ttk.Button(filters, text="Reset", command=self.refresh).grid(row=0, column=9)

        # Table frame
        table_frame = ttk.Frame(self)
        table_frame.grid(row=2, column=0, sticky="nsew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        # UI label "Checked By" maps to stored "added_by"
        columns = ("name", "contact", "purpose", "checked_by", "entry_time", "exit_time")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")

        self.tree.heading("name", text="Name")
        self.tree.heading("contact", text="Contact")
        self.tree.heading("purpose", text="Purpose")
        self.tree.heading("checked_by", text="Checked By")
        self.tree.heading("entry_time", text="Entry Time")
        self.tree.heading("exit_time", text="Exit Time")

        self.tree.column("name", width=180, anchor="w")
        self.tree.column("contact", width=120, anchor="w")
        self.tree.column("purpose", width=260, anchor="w")
        self.tree.column("checked_by", width=130, anchor="w")
        self.tree.column("entry_time", width=170, anchor="w")
        self.tree.column("exit_time", width=170, anchor="w")

        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        xscroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")

        # zebra rows
        self.tree.tag_configure("odd", background="#f6f6f6")
        self.tree.tag_configure("even", background="#ffffff")

        # Bottom actions
        actions = ttk.Frame(self)
        actions.grid(row=3, column=0, sticky="ew", pady=(10, 0))
        actions.columnconfigure(1, weight=1)

        ttk.Button(actions, text="Export Excel", command=self.do_excel).grid(row=0, column=0, sticky="w")
        ttk.Button(actions, text="Export PDF", command=self.do_pdf).grid(row=0, column=0, sticky="w", padx=(115, 0))
        ttk.Button(actions, text="Print PDF", command=self.do_print).grid(row=0, column=0, sticky="w", padx=(220, 0))

        self.status = ttk.Label(actions, text="", foreground="gray")
        self.status.grid(row=0, column=1, sticky="e")

        self.refresh()

    # ---------- Date Picker Popup ----------
    def pick_date(self, target_var: tk.StringVar):
        # create popup
        win = tk.Toplevel(self)
        win.title("Select Date")
        win.resizable(False, False)
        win.transient(self.winfo_toplevel())
        win.grab_set()  # keeps it from disappearing

        # set initial date
        init_str = target_var.get().strip()
        try:
            init_dt = datetime.strptime(init_str, "%Y-%m-%d")
        except:
            init_dt = datetime.now()

        cal = Calendar(
            win,
            selectmode="day",
            year=init_dt.year,
            month=init_dt.month,
            day=init_dt.day,
            date_pattern="yyyy-mm-dd"
        )
        cal.pack(padx=12, pady=12)

        btns = ttk.Frame(win, padding=10)
        btns.pack(fill="x")

        def apply_date():
            target_var.set(cal.get_date())
            win.destroy()

        ttk.Button(btns, text="Cancel", command=win.destroy).pack(side="right")
        ttk.Button(btns, text="OK", command=apply_date).pack(side="right", padx=(0, 8))

        win.wait_window()

    # ---------- Filters ----------
    def refresh(self):
        today = datetime.now().strftime("%Y-%m-%d")
        self.start_var.set(today)
        self.end_var.set(today)
        self.search.delete(0, "end")
        self.apply()

    def apply(self):
        df = load_visitors(self.app.visitors_path)

        # ensure column exists
        if "added_by" not in df.columns:
            df["added_by"] = ""

        q = self.search.get().strip().lower()

        # parse selected dates
        start = pd.to_datetime(self.start_var.get().strip(), errors="coerce")
        end = pd.to_datetime(self.end_var.get().strip(), errors="coerce")

        df["entry_dt"] = pd.to_datetime(df["entry_time"], errors="coerce")

        if pd.notna(start):
            df = df[df["entry_dt"] >= start]
        if pd.notna(end):
            df = df[df["entry_dt"] <= (end + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))]

        if q:
            mask = (
                df["name"].astype(str).str.lower().str.contains(q) |
                df["contact"].astype(str).str.lower().str.contains(q) |
                df["purpose"].astype(str).str.lower().str.contains(q) |
                df["added_by"].astype(str).str.lower().str.contains(q)
            )
            df = df[mask]

        df = df.drop(columns=["entry_dt"], errors="ignore")
        self._df = df

        for item in self.tree.get_children():
            self.tree.delete(item)

        for i, (_, r) in enumerate(df.iterrows()):
            tag = "even" if i % 2 == 0 else "odd"
            self.tree.insert("", "end", values=(
                r.get("name", ""),
                r.get("contact", ""),
                r.get("purpose", ""),
                r.get("added_by", ""),   # Checked By label
                r.get("entry_time", ""),
                r.get("exit_time", "")
            ), tags=(tag,))

        self.status.config(text=f"{len(df)} record(s)")

    # ---------- Export ----------
    def do_excel(self):
        if self._df.empty:
            messagebox.showwarning("Empty", "No data to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        export_excel(self._df, path)
        messagebox.showinfo("Done", f"Exported:\n{path}")

    def do_pdf(self):
        if self._df.empty:
            messagebox.showwarning("Empty", "No data to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        export_pdf(self._df, path, title="Visitor Report")
        messagebox.showinfo("Done", f"Exported:\n{path}")

    def do_print(self):
        if self._df.empty:
            messagebox.showwarning("Empty", "No data to print.")
            return
        temp = "db/temp_report.pdf"
        export_pdf(self._df, temp, title="Visitor Report")
        open_for_print(temp)
        messagebox.showinfo("Print", "PDF opened. Use Ctrl+P in the viewer.")
