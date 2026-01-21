from tkinter import ttk, messagebox
from utils.excel_utils import load_audit_logs


class AuditLogPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        ttk.Label(top, text="Audit Logs", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Back", command=lambda: app.show("DashboardPage")).grid(row=0, column=1, sticky="e")

        table = ttk.Frame(self)
        table.grid(row=1, column=0, sticky="nsew")
        table.rowconfigure(0, weight=1)
        table.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table, columns=("ts", "username", "action", "details"), show="headings")
        for col, w in [("ts", 170), ("username", 140), ("action", 160), ("details", 520)]:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=w, anchor="w")

        self.tree.grid(row=0, column=0, sticky="nsew")
        y = ttk.Scrollbar(table, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=y.set)
        y.grid(row=0, column=1, sticky="ns")

        bottom = ttk.Frame(self, padding=10)
        bottom.grid(row=2, column=0, sticky="ew")
        bottom.columnconfigure(0, weight=1)

        ttk.Button(bottom, text="Refresh", command=self.refresh).grid(row=0, column=0, sticky="w")

    def refresh(self):
        perms = (self.app.session or {}).get("perms", {})
        if not perms.get("can_manage_users"):
            messagebox.showerror("Denied", "Only Admin/SuperAdmin can view logs.")
            self.app.show("DashboardPage")
            return

        df = load_audit_logs(300)
        for item in self.tree.get_children():
            self.tree.delete(item)

        for _, r in df.iterrows():
            self.tree.insert("", "end", values=(r["ts"], r["username"], r["action"], r["details"]))
