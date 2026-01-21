from tkinter import ttk, messagebox
from datetime import datetime

from utils.excel_utils import validate_login, reset_password, load_users, verify_pin


class LoginPage(ttk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        card = ttk.Frame(self, padding=28)
        card.grid(row=0, column=0)

        ttk.Label(card, text="Visitor Log System", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 6))

        self.clock_lbl = ttk.Label(card, text="", foreground="gray")
        self.clock_lbl.grid(row=1, column=0, columnspan=2, pady=(0, 18))
        self.update_clock()

        ttk.Label(card, text="Username").grid(row=2, column=0, sticky="w", pady=6)
        self.user = ttk.Entry(card, width=30)
        self.user.grid(row=2, column=1, pady=6, padx=10)

        ttk.Label(card, text="Password").grid(row=3, column=0, sticky="w", pady=6)
        self.pw = ttk.Entry(card, width=30, show="*")
        self.pw.grid(row=3, column=1, pady=6, padx=10)

        self.btn_login = ttk.Button(card, text="Login", command=self.do_login)
        self.btn_login.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(14, 6))

        self.pb = ttk.Progressbar(card, mode="indeterminate")
        self.pb.grid(row=5, column=0, columnspan=2, sticky="ew")
        self.pb.grid_remove()

        ttk.Button(card, text="Forgot Password?", command=self.forgot_password).grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )

    def update_clock(self):
        self.clock_lbl.config(text=datetime.now().strftime("%A, %Y-%m-%d   %I:%M:%S %p"))
        self.after(1000, self.update_clock)

    def do_login(self):
        u = self.user.get().strip()
        p = self.pw.get().strip()
        if not u or not p:
            messagebox.showwarning("Missing", "Enter username and password.")
            return

        self.btn_login.state(["disabled"])
        self.pb.grid()
        self.pb.start(10)
        self.after(250, lambda: self.finish_login(u, p))

    def finish_login(self, u, p):
        self.pb.stop()
        self.pb.grid_remove()
        self.btn_login.state(["!disabled"])

        session = validate_login(self.app.users_path, u, p)
        if not session:
            messagebox.showerror("Login Failed", "Invalid username or password.")
            return

        self.app.session = session
        self.user.delete(0, "end")
        self.pw.delete(0, "end")

        self.app.frames["DashboardPage"].refresh()
        self.app.show("DashboardPage")

    def forgot_password(self):
        u = self.user.get().strip()
        if not u:
            messagebox.showinfo("Forgot Password", "Enter username first.")
            return

        df = load_users()
        row = df[df["username"] == u]
        if row.empty:
            messagebox.showerror("Not Found", "Username not found.")
            return

        role = str(row.iloc[0]["role"]).lower().strip()

        # RULES
        if role == "superadmin":
            messagebox.showerror("Not Allowed", "SuperAdmin cannot use Forgot Password.")
            return

        if role == "guard":
            messagebox.showinfo("Not Allowed", "Guard password can only be reset by Admin/SuperAdmin.")
            return

        # Admin reset with PIN
        pin = simple_input(self, "Recovery PIN", "Enter Recovery PIN:")
        if pin is None:
            return
        if not verify_pin(pin):
            messagebox.showerror("Wrong PIN", "Recovery PIN incorrect.")
            return

        new_pw = simple_input(self, "New Password", "Enter new password:")
        if not new_pw or not new_pw.strip():
            return

        ok = reset_password(self.app.users_path, u, new_pw.strip(), actor=u)
        if ok:
            messagebox.showinfo("Done", "Password updated. Login now.")
        else:
            messagebox.showerror("Error", "Could not update password.")


def simple_input(parent, title, prompt):
    win = ttk.Toplevel(parent)
    win.title(title)
    win.resizable(False, False)
    win.transient(parent.winfo_toplevel())
    win.grab_set()

    frm = ttk.Frame(win, padding=14)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text=prompt).grid(row=0, column=0, sticky="w", pady=(0, 8))
    ent = ttk.Entry(frm, width=32)
    ent.grid(row=1, column=0, sticky="ew")
    ent.focus_set()

    out = {"val": None}

    def ok():
        out["val"] = ent.get()
        win.destroy()

    def cancel():
        out["val"] = None
        win.destroy()

    btns = ttk.Frame(frm)
    btns.grid(row=2, column=0, pady=(10, 0), sticky="e")
    ttk.Button(btns, text="Cancel", command=cancel).pack(side="right", padx=(8, 0))
    ttk.Button(btns, text="OK", command=ok).pack(side="right")

    win.wait_window()
    return out["val"]
