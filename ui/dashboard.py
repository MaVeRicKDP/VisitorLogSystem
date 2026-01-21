from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from utils.db_backup import backup_db, restore_db


class DashboardPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        self.title_lbl = ttk.Label(top, text="", style="Title.TLabel")
        self.title_lbl.grid(row=0, column=0, sticky="w")

        self.clock_lbl = ttk.Label(top, text="", foreground="gray")
        self.clock_lbl.grid(row=0, column=1, sticky="e")
        self.update_clock()

        body = ttk.Frame(self)
        body.grid(row=1, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)

        box = ttk.Frame(body, padding=20)
        box.grid(row=0, column=0)

        self.btn_add = ttk.Button(box, text="Add Visitor", command=lambda: app.show("AddVisitorPage"))
        self.btn_exit = ttk.Button(box, text="Mark Exit", command=self.open_exit)
        self.btn_report = ttk.Button(box, text="Reports", command=self.open_report)
        self.btn_users = ttk.Button(box, text="Manage Users", command=self.open_users)
        self.btn_logs = ttk.Button(box, text="Audit Logs", command=self.open_logs)
        self.btn_backup = ttk.Button(box, text="Backup Database", command=self.do_backup)
        self.btn_restore = ttk.Button(box, text="Restore Database", command=self.do_restore)

        for i, b in enumerate([self.btn_add, self.btn_exit, self.btn_report, self.btn_users, self.btn_logs, self.btn_backup, self.btn_restore]):
            b.configure(width=28)
            b.grid(row=i, column=0, pady=7, sticky="ew")

        bottom = ttk.Frame(body, padding=10)
        bottom.grid(row=1, column=0, sticky="ew")
        bottom.columnconfigure(0, weight=1)
        ttk.Button(bottom, text="Switch User (Logout)", command=self.logout).grid(row=0, column=0, sticky="ew")

    def update_clock(self):
        self.clock_lbl.config(text=datetime.now().strftime("%A  %I:%M:%S %p"))
        self.after(1000, self.update_clock)

    def refresh(self):
        s = self.app.session or {}
        role = s.get("role", "guard")
        perms = s.get("perms", {})
        self.title_lbl.config(text=f"Welcome, {s.get('username','')} ({role})")

        # Admin/SuperAdmin always full
        if role in ("admin", "superadmin"):
            for b in [self.btn_add, self.btn_exit, self.btn_report, self.btn_users, self.btn_logs, self.btn_backup, self.btn_restore]:
                b.state(["!disabled"])
        else:
            self.btn_add.state(["!disabled"] if perms.get("can_add") else ["disabled"])
            self.btn_exit.state(["!disabled"] if perms.get("can_edit") else ["disabled"])
            self.btn_report.state(["!disabled"] if perms.get("can_reports") else ["disabled"])
            self.btn_users.state(["!disabled"] if perms.get("can_manage_users") else ["disabled"])
            self.btn_logs.state(["disabled"])
            self.btn_backup.state(["disabled"])
            self.btn_restore.state(["disabled"])

    def open_exit(self):
        self.app.frames["MarkExitPage"].refresh()
        self.app.show("MarkExitPage")

    def open_report(self):
        self.app.frames["ReportPage"].refresh()
        self.app.show("ReportPage")

    def open_users(self):
        self.app.frames["ManageUsersPage"].refresh()
        self.app.show("ManageUsersPage")

    def open_logs(self):
        self.app.frames["AuditLogPage"].refresh()
        self.app.show("AuditLogPage")

    def do_backup(self):
        path = backup_db()
        messagebox.showinfo("Backup Done", f"Backup created:\n{path}")

    def do_restore(self):
        path = filedialog.askopenfilename(filetypes=[("SQLite DB", "*.db")])
        if not path:
            return
        if restore_db(path):
            messagebox.showinfo("Restored", "Database restored.\nRestart app recommended.")
        else:
            messagebox.showerror("Error", "Restore failed.")

    def logout(self):
        self.app.session = None
        self.app.show("LoginPage")
