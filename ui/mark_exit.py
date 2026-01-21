from tkinter import ttk, messagebox
from utils.excel_utils import active_visitors, mark_exit


class MarkExitPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        ttk.Label(top, text="Mark Visitor Exit", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Back", command=lambda: app.show("DashboardPage")).grid(row=0, column=1, sticky="e")

        table_frame = ttk.Frame(self)
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_frame,
            columns=("id", "name", "contact", "purpose", "entry_time"),
            show="headings"
        )
        for col, w in [("id", 60), ("name", 220), ("contact", 140), ("purpose", 300), ("entry_time", 180)]:
            self.tree.heading(col, text=col.replace("_", " ").title())
            self.tree.column(col, width=w, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")

        yscroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        yscroll.grid(row=0, column=1, sticky="ns")

        bottom = ttk.Frame(self, padding=10)
        bottom.grid(row=2, column=0, sticky="ew")
        bottom.columnconfigure(0, weight=1)

        ttk.Button(bottom, text="Refresh", command=self.refresh).grid(row=0, column=0, sticky="w")
        ttk.Button(bottom, text="Mark Exit Selected", command=self.do_exit).grid(row=0, column=1, sticky="e")

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        df = active_visitors(self.app.visitors_path)
        for _, r in df.iterrows():
            self.tree.insert("", "end", values=(
                int(r["id"]), r["name"], r["contact"], r["purpose"], r["entry_time"]
            ))

    def do_exit(self):
        perms = (self.app.session or {}).get("perms", {})
        if not perms.get("can_edit"):
            messagebox.showerror("Denied", "You don't have permission to mark exit.")
            return

        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a visitor row first.")
            return

        visitor_id = int(self.tree.item(sel[0], "values")[0])

        if mark_exit(self.app.visitors_path, visitor_id):
            messagebox.showinfo("Done", "Exit time saved.")
            self.refresh()
        else:
            messagebox.showerror("Error", "Could not mark exit.")
