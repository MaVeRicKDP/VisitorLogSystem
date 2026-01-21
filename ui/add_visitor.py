from tkinter import ttk, messagebox
from utils.excel_utils import add_visitor


class AddVisitorPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        ttk.Label(top, text="Add Visitor Entry", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Back", command=lambda: app.show("DashboardPage")).grid(row=0, column=1, sticky="e")

        form = ttk.Frame(self, padding=22)
        form.grid(row=1, column=0, sticky="n")
        form.columnconfigure(1, weight=1)

        ttk.Label(form, text="Name").grid(row=0, column=0, sticky="w", pady=10)
        ttk.Label(form, text="Contact").grid(row=1, column=0, sticky="w", pady=10)
        ttk.Label(form, text="Purpose").grid(row=2, column=0, sticky="w", pady=10)

        self.name = ttk.Entry(form, width=45)
        self.contact = ttk.Entry(form, width=45)
        self.purpose = ttk.Entry(form, width=45)

        self.name.grid(row=0, column=1, padx=12, pady=10, sticky="ew")
        self.contact.grid(row=1, column=1, padx=12, pady=10, sticky="ew")
        self.purpose.grid(row=2, column=1, padx=12, pady=10, sticky="ew")

        ttk.Button(form, text="Save Entry", command=self.submit).grid(row=3, column=0, columnspan=2, sticky="ew", pady=18)

    def submit(self):
        perms = (self.app.session or {}).get("perms", {})
        if not perms.get("can_add"):
            messagebox.showerror("Denied", "You don't have permission to add entries.")
            return

        n = self.name.get().strip()
        c = self.contact.get().strip()
        p = self.purpose.get().strip()

        if not n or not c or not p:
            messagebox.showwarning("Missing", "Fill Name, Contact, and Purpose.")
            return

        added_by = (self.app.session or {}).get("username", "unknown")
        add_visitor(self.app.visitors_path, n, c, p, added_by)

        self.name.delete(0, "end")
        self.contact.delete(0, "end")
        self.purpose.delete(0, "end")
        messagebox.showinfo("Saved", "Visitor entry saved.")
