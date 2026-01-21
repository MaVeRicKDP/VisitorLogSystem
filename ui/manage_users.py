import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd

from utils.excel_utils import load_users, save_users, delete_user


PERM_COLS = [
    "can_view",
    "can_add",
    "can_edit",
    "can_delete",
    "can_reports",
    "can_manage_users"
]


class ManageUsersPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, padding=12)
        self.app = app
        self.df = pd.DataFrame()

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ─── Top Bar ────────────────────────────────────────────────
        top = ttk.Frame(self)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        top.columnconfigure(0, weight=1)

        ttk.Label(top, text="Manage Users", style="Title.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Button(top, text="Back", command=lambda: app.show("DashboardPage")).grid(row=0, column=1, sticky="e")

        # ─── Main Layout ────────────────────────────────────────────
        main = ttk.Frame(self)
        main.grid(row=1, column=0, sticky="nsew")
        main.rowconfigure(0, weight=1)
        main.columnconfigure(0, weight=1)
        main.columnconfigure(1, weight=1)

        # ─── Left: User List ────────────────────────────────────────
        left = ttk.LabelFrame(main, text="Users", padding=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(0, weight=1)
        left.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(left, columns=("username", "role"), show="headings")
        self.tree.heading("username", text="Username")
        self.tree.heading("role", text="Role")
        self.tree.column("username", width=200, anchor="w")
        self.tree.column("role", width=120, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")

        yscroll = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=yscroll.set)
        yscroll.grid(row=0, column=1, sticky="ns")

        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        # ─── Right: Edit Panel ──────────────────────────────────────
        right = ttk.LabelFrame(main, text="Edit User", padding=10)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(1, weight=1)

        ttk.Label(right, text="Username").grid(row=0, column=0, sticky="w", pady=6)
        self.e_user = ttk.Entry(right)
        self.e_user.grid(row=0, column=1, sticky="ew", pady=6)

        ttk.Label(right, text="Password").grid(row=1, column=0, sticky="w", pady=6)
        self.e_pass = ttk.Entry(right)
        self.e_pass.grid(row=1, column=1, sticky="ew", pady=6)

        ttk.Label(right, text="Role").grid(row=2, column=0, sticky="w", pady=6)
        self.role = ttk.Combobox(right, values=["guard", "admin", "superadmin"], state="readonly")
        self.role.grid(row=2, column=1, sticky="ew", pady=6)

        ttk.Label(right, text="Guard Permissions").grid(row=3, column=0, sticky="nw", pady=(10, 6))

        self.perm_vars = {p: tk.IntVar(value=0) for p in PERM_COLS}

        perm_box = ttk.Frame(right)
        perm_box.grid(row=3, column=1, sticky="w", pady=(10, 6))

        for i, p in enumerate(PERM_COLS):
            ttk.Checkbutton(
                perm_box,
                text=p.replace("_", " ").title(),
                variable=self.perm_vars[p]
            ).grid(row=i, column=0, sticky="w", pady=2)

        # ─── Buttons ────────────────────────────────────────────────
        btns = ttk.Frame(right)
        btns.grid(row=4, column=0, columnspan=2, sticky="ew", pady=12)
        btns.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(btns, text="New User", command=self.new_user).grid(row=0, column=0, sticky="ew", padx=4)
        ttk.Button(btns, text="Save", command=self.save).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(btns, text="Delete", command=self.delete).grid(row=0, column=2, sticky="ew", padx=4)

        self.status = ttk.Label(self, text="", foreground="gray")
        self.status.grid(row=2, column=0, sticky="e", pady=(8, 0))

    # ─── Logic ─────────────────────────────────────────────────────
    def refresh(self):
        perms = (self.app.session or {}).get("perms", {})
        if not perms.get("can_manage_users"):
            messagebox.showerror("Denied", "You don't have permission to manage users.")
            self.app.show("DashboardPage")
            return

        self.df = load_users()

        for item in self.tree.get_children():
            self.tree.delete(item)

        for _, r in self.df.iterrows():
            self.tree.insert("", "end", values=(r["username"], r["role"]))

        self.status.config(text=f"{len(self.df)} user(s)")
        self.new_user()

    def on_select(self, _):
        sel = self.tree.selection()
        if not sel:
            return

        username = self.tree.item(sel[0], "values")[0]
        row = self.df[self.df["username"] == username]
        if row.empty:
            return

        r = row.iloc[0]

        self.e_user.delete(0, "end")
        self.e_user.insert(0, r["username"])

        self.e_pass.delete(0, "end")
        self.e_pass.insert(0, r["password"])

        self.role.set(r["role"])

        # Admin & SuperAdmin perms not editable
        editable = r["role"] == "guard"
        for p in PERM_COLS:
            self.perm_vars[p].set(int(r[p]))
            state = "normal" if editable else "disabled"
            self.perm_vars[p].set(int(r[p]))

    def new_user(self):
        self.e_user.delete(0, "end")
        self.e_pass.delete(0, "end")
        self.role.set("guard")
        for p in PERM_COLS:
            self.perm_vars[p].set(0)

    def save(self):
        u = self.e_user.get().strip()
        pw = self.e_pass.get().strip()
        role = self.role.get().strip()

        if not u or not pw:
            messagebox.showwarning("Missing", "Username and Password required.")
            return

        data = {
            "username": u,
            "password": pw,
            "role": role
        }

        if role == "guard":
            for p in PERM_COLS:
                data[p] = int(self.perm_vars[p].get())
        else:
            for p in PERM_COLS:
                data[p] = 1  # admin/superadmin full access

        self.df = self.df[self.df["username"] != u]
        self.df = pd.concat([self.df, pd.DataFrame([data])], ignore_index=True)

        save_users(None, self.df)
        messagebox.showinfo("Saved", "User saved.")
        self.refresh()

    def delete(self):
        u = self.e_user.get().strip()
        if not u:
            return
        if u == "superadmin":
            messagebox.showerror("Denied", "Cannot delete superadmin.")
            return

        if delete_user(u):
            messagebox.showinfo("Deleted", "User deleted.")
        else:
            messagebox.showerror("Error", "Could not delete user.")

        self.refresh()
